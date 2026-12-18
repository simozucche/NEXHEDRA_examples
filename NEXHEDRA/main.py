# -*- coding: utf-8 -*-
# ==== #
# MAIN #
# ==== #

import os
import sys
import types
import pickle
import time
import contextlib
import io
import re
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor, as_completed, wait, FIRST_COMPLETED
from NEXHEDRA.stk_topogen import generate_stk_template
from NEXHEDRA.user_data import load_building_block_safe
from NEXHEDRA.user_data import user_inputs
from NEXHEDRA.optimizer import filter_inputs
from NEXHEDRA.optimizer import generate_mol2
from NEXHEDRA.optimizer import topology_optimizer
from NEXHEDRA.optimizer import optimized_mol2_file
from NEXHEDRA.dummy_placer import SharedAtomAstatineFactory

######################################################################################################################################################
# ---- Logging context manager ---- #

# ANSI escape sequence pattern for stripping color codes from log files
ANSI_ESCAPE_PATTERN = re.compile(r'\x1b\[[0-9;]*m')

class AnsiStrippingWriter:
    """A file-like wrapper that strips ANSI escape sequences before writing."""
    def __init__(self, file_obj):
        self.file_obj = file_obj
    
    def write(self, data):
        # Strip ANSI escape sequences
        clean_data = ANSI_ESCAPE_PATTERN.sub('', data)
        self.file_obj.write(clean_data)
    
    def flush(self):
        self.file_obj.flush()
    
    def __getattr__(self, name):
        # Delegate any other attributes to the underlying file object
        return getattr(self.file_obj, name)


@contextlib.contextmanager
def redirect_to_log(log_path):
    """Redirect stdout and stderr to a per-job log file, stripping ANSI color codes."""
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, 'w', buffering=1) as log_file:
        # Wrap the log file with ANSI-stripping writer
        clean_writer = AnsiStrippingWriter(log_file)
        
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        try:
            sys.stdout = clean_writer
            sys.stderr = clean_writer
            yield log_file
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr


######################################################################################################################################################
# ---- Parallelization helpers ---- #

custom_meshes = {"Lanternshape_square", "Lanternshape_triangular",
                   "Lanternshape_pentagonal", "Lanternshape_hexagonal"}


def make_picklable(user_data):
    """
    Return a copy of user_data with unpicklable objects (lambdas, live stk
    BuildingBlocks, etc.) stripped out or replaced with their file paths, so
    the dict can cross a process boundary. Rebuilt on the worker side by
    restore_stk_objects.
    """
    clean = {}
    for key, val in user_data.items():
        if isinstance(val, types.FunctionType):
            clean[key] = None
            continue

        if val is None:
            clean[key] = None
        elif isinstance(val, list):
            new_list = []
            for item in val:
                if isinstance(item, tuple) and len(item) == 3:
                    _, pdb_path, fragment_dir = item
                    mol_path = pdb_path.replace('.mol2', '.mol')
                    new_list.append((mol_path, pdb_path, fragment_dir))
                else:
                    new_list.append(item)
            clean[key] = new_list
        elif isinstance(val, dict):
            new_dict = {}
            for k, v in val.items():
                if isinstance(v, types.FunctionType):
                    new_dict[k] = None
                    continue
                if isinstance(v, list):
                    new_items = []
                    for item in v:
                        if isinstance(item, tuple) and len(item) == 2:
                            frag, indices = item
                            if isinstance(frag, tuple) and len(frag) == 3:
                                _, pdb_path, fragment_dir = frag
                                mol_path = pdb_path.replace('.mol2', '.mol')
                                new_items.append(((mol_path, pdb_path, fragment_dir), indices))
                            else:
                                new_items.append(item)
                        else:
                            new_items.append(item)
                    new_dict[k] = new_items
                else:
                    new_dict[k] = v
            clean[key] = new_dict
        else:
            clean[key] = val
    return clean

######################################################################################################################################################

def restore_stk_objects(user_data):
    """Rebuild stk BuildingBlocks inside a worker process from stored .mol paths."""
    import stk

    def rebuild_frag(item):
        if isinstance(item, tuple) and len(item) == 3:
            mol_path, pdb_path, fragment_dir = item
            if isinstance(mol_path, str) and mol_path.endswith('.mol'):
                bb = load_building_block_safe(
                    mol_path, functional_groups=[SharedAtomAstatineFactory()]
                )
                return (bb, pdb_path, fragment_dir)
        return item

    for key in ['c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9', 'c10', 'c11', 'c12', 'l2', 'l3', 'l4', 'l5', 'l6', 'l7', 'l8', 'l9', 'l10', 'l11', 'l12']:
        if user_data.get(key):
            user_data[key] = [rebuild_frag(item) for item in user_data[key]]

    for map_name in ['vertex_fragment_index_map', 'linker_fragment_index_map']:
        if map_name in user_data:
            for tag, entries in user_data[map_name].items():
                if isinstance(entries, list):
                    user_data[map_name][tag] = [
                        (rebuild_frag(frag), indices) for frag, indices in entries
                    ]
    return user_data

######################################################################################################################################################

def run_single_topology(user_data, filter_params=None, log_path=None):
    """
    Runs the full pipeline (stk template -> mol2 -> optimizer -> final mol2)
    for a single topology/conformer. Safe to call inside a worker process.
    Returns (label, last_successful_iteration, success, log_path)
    """
    os.makedirs(user_data['output_dir'], exist_ok=True)

    if user_data['t'] in custom_meshes:
        import NEXHEDRA.user_data as _ud_mod
        script_dir = os.path.dirname(os.path.abspath(_ud_mod.__file__))
        package_py = os.path.join(script_dir, 'custom_meshes',
                                   f"{user_data['t']}.py")
        user_data['module_file_path'] = package_py

    label = f"{user_data['t']} ({user_data['topology_type']})"

    def _run(log_target):
        orig_cwd = os.getcwd()
        try:
            user_data_local = restore_stk_objects(user_data)
            filtered_inputs, filtered_inputs1, filtered_inputs2, filtered_inputs3 = filter_inputs(user_data_local)
            generate_stk_template(**filtered_inputs)
            generate_mol2(**filtered_inputs1)
            if filter_params:
                filtered_inputs2.update(filter_params)
            kept_files, last_successful_iteration, success = topology_optimizer(**filtered_inputs2)
            filtered_inputs3.update({'last_successful_iteration': last_successful_iteration})
            optimized_mol2_file(**filtered_inputs3)
            return last_successful_iteration, success
        finally:
            os.chdir(orig_cwd)

    try:
        if log_path is None:
            print(f"[PID {os.getpid()}] Starting: {label}", flush=True)
            last_successful_iteration, success = _run(None)
            print(f"[PID {os.getpid()}] Finished: {label}", flush=True)
            return label, last_successful_iteration, success, log_path

        with redirect_to_log(log_path):
            print(f"[PID {os.getpid()}] Job started at {datetime.now().isoformat()}\n", flush=True)
            print(f"Topology: {label}", flush=True)
            last_successful_iteration, success = _run(log_path)
            print(f"\n[PID {os.getpid()}] Job completed at {datetime.now().isoformat()}", flush=True)

        return label, last_successful_iteration, success, log_path

    except Exception:
        # Never let an exception object cross the process boundary --
        # only plain strings/ints/bools are guaranteed picklable.
        import traceback
        tb_str = traceback.format_exc()
        try:
            if log_path:
                os.makedirs(os.path.dirname(log_path), exist_ok=True)
                with open(log_path, 'a') as fh:
                    fh.write(f"\n[PID {os.getpid()}] FAILED WITH EXCEPTION:\n{tb_str}\n")
            else:
                print(f"[PID {os.getpid()}] FAILED: {label}\n{tb_str}", flush=True)
        except Exception:
            pass
        return label, None, False, log_path

######################################################################################################################################################

def assign_conformer_output_dirs(all_user_inputs_data):
    """
    When multiple jobs share the same topology 't' (conformers), give each a
    unique output_dir / module_file_path so parallel workers never collide
    on the same files.
    """
    topo_counts = {}
    for ud in all_user_inputs_data:
        topo_counts[ud['t']] = topo_counts.get(ud['t'], 0) + 1

    topo_idx = {}
    for ud in all_user_inputs_data:
        t = ud['t']
        if topo_counts[t] > 1:
            idx = topo_idx.get(t, 0)
            topo_idx[t] = idx + 1

            base_out = ud['output_dir']
            new_out = f"{base_out}_conformer_{idx:03d}"
            ud['output_dir'] = new_out

            if t not in custom_meshes:
                norm_topo = ud['topology_type'].replace('-', '').lower()
                ud['module_file_path'] = os.path.join(
                    new_out, f"{t}_{norm_topo}.py")

    return all_user_inputs_data

######################################################################################################################################################

def print_summary_table(results):
    """Print a clean summary table of all completed jobs."""
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BOLD = '\033[1m'
    RESET = '\033[0m'
    
    print(f"\n{BOLD}{"|" + "="*15 + "|"}{RESET}")
    print(f"{BOLD}   JOB SUMMARY{RESET}  ")
    print(f"{BOLD}{"|" + "="*15 + "|" + "\n"}{RESET}")
    print(f"{'Status':<10} {'Job Label':<40}")
    print(f"{'-'*9}  {'-'*11}")
    
    total_success = 0
    total_failed = 0
    
    for result in results:
        if result['status'] == 'SUCCESS':
            status_color = GREEN
            total_success += 1
        else:
            status_color = RED
            total_failed += 1
        
        print(f"{status_color}{result['status']:<10}{RESET} "
              f"{result['label']:<40} ")
    
    print(f"\n{BOLD}{"|" + "="*34 + "|"}{RESET}")
    print(f"{BOLD}   Total: {RESET}{total_success} {GREEN}succeeded{RESET}, {total_failed} {RED}failed{RESET}")
    print(f"{BOLD}{"|" + "="*34 + "|"}{RESET}")


######################################################################################################################################################
# ---- Public entry point ---- #

def poly_forge(filter_params=None, max_workers=None, parallel=True, use_progress_bar=True):
    """
    Main workflow for all matched topologies.

    Args:
        filter_params (dict, optional): Parameters for topology_optimizer
            (target_distance, scaling_factor, etc.)
        max_workers (int, optional): Max number of worker processes to use
            when running in parallel. Defaults to os.cpu_count().
        parallel (bool): If True (default), run jobs across a process pool
            when there is more than one job. If False, always run
            sequentially in-process (original behavior).
        use_progress_bar (bool): If True and tqdm is available, show a 
            progress bar during parallel execution.
    """
    all_user_inputs_data = user_inputs()
    YELLOW = '\033[38;2;255;255;0m'
    RESET = '\033[0m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'

    print(f"\n{BOLD}{"|" + "="*14 + "|"}{RESET}")
    print(f"{BOLD}   JOB SET-UP{RESET}  ")
    print(f"{BOLD}{"|" + "="*14 + "|"}{RESET}" + "\n")
    print(f"Total jobs to run: {len(all_user_inputs_data)}", flush=True)

    if len(all_user_inputs_data) == 0:
        print("No topologies to run.")
        return

    # Single job or parallel disabled: run sequentially, in-process
    if len(all_user_inputs_data) == 1 or not parallel:
        results = []
        for user_data in all_user_inputs_data:
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f"{YELLOW}[{timestamp}] Starting: {user_data['t']} "
                  f"({user_data['topology_type']} topology){RESET}")
            
            log_path = os.path.join(user_data['output_dir'], 
                                   f"{user_data['t']}_{user_data['topology_type']}.log")
            label, iterations, success, _ = run_single_topology(user_data, filter_params, log_path)
            
            timestamp = datetime.now().strftime('%H:%M:%S')
            status = 'SUCCESS' if success else 'FAILED'
            print(f"{YELLOW}[{timestamp}] Completed: {label} "
                  f"(full log: {log_path}){RESET}")
            
            results.append({
                'status': status,
                'label': label,
                'iterations': iterations if success else 'N/A',
                'log_path': log_path
            })
        
        print_summary_table(results)
        return

    print(f"Running {len(all_user_inputs_data)} jobs across up to "
          f"{max_workers or os.cpu_count()} cores{RESET}", flush=True)

    all_user_inputs_data = assign_conformer_output_dirs(all_user_inputs_data)
    picklable_data = [make_picklable(ud) for ud in all_user_inputs_data]

    # Set up log paths for each job
    job_logs = []
    for i, ud in enumerate(all_user_inputs_data):
        log_path = os.path.join(ud['output_dir'], 
                               f"{ud['t']}_{ud['topology_type']}_job_{i:03d}.log")
        job_logs.append(log_path)

    # Fail fast with a clear message if anything still can't cross the
    # process boundary
    all_ok = True
    for i, ud in enumerate(picklable_data):
        for k, v in ud.items():
            try:
                pickle.dumps(v)
            except Exception as e:
                print(f"Still unpicklable -- Entry {i} | key='{k}' | {e}")
                all_ok = False
    if not all_ok:
        print("Fix pickle errors above before continuing.")
        return
    
    print("All entries picklable, launching workers...")

    results = []
    JOB_TIMEOUT = None      # e.g. 1800 for a hard 30-min-per-job ceiling, or None to disable
    POLL_INTERVAL = 30      # seconds between "still waiting on..." status prints

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(run_single_topology, ud, filter_params, log_path): (ud, log_path)
            for ud, log_path in zip(picklable_data, job_logs)
        }
        start_times = {f: time.time() for f in futures}
        pending = set(futures.keys())

        while pending:
            done, pending = wait(pending, timeout=POLL_INTERVAL, return_when=FIRST_COMPLETED)

            if not done:
                # Nothing finished this interval -- report what's still running
                stuck = [
                    f"{futures[f][0]['t']} ({futures[f][0]['topology_type']}, "
                    f"{int(time.time() - start_times[f])}s)"
                    for f in pending
                ]
                print(f"{YELLOW}Still running: {', '.join(stuck)}{RESET}", flush=True)
                continue

            for future in done:
                ud, log_path = futures[future]
                try:
                    label, iterations, success, _ = future.result(
                        timeout=0  # already done, just retrieve
                    )
                    status = 'SUCCESS' if success else 'FAILED'
                    results.append({
                        'status': status, 'label': label,
                        'iterations': iterations if success else 'N/A',
                        'log_path': log_path,
                    })
                except Exception:
                    import traceback
                    print(f"{BOLD}Job failed: {ud['t']} ({ud['topology_type']}){RESET}")
                    traceback.print_exc()
                    results.append({
                        'status': 'FAILED',
                        'label': f"{ud['t']} ({ud['topology_type']})",
                        'iterations': 'N/A', 'log_path': log_path,
                    })

            if JOB_TIMEOUT is not None:
                now = time.time()
                timed_out = [f for f in pending if now - start_times[f] > JOB_TIMEOUT]
                for f in timed_out:
                    ud, log_path = futures[f]
                    print(f"{RED}Job exceeded {JOB_TIMEOUT}s timeout: "
                          f"{ud['t']} ({ud['topology_type']}) -- abandoning.{RESET}")
                    results.append({
                        'status': 'FAILED (timeout)',
                        'label': f"{ud['t']} ({ud['topology_type']})",
                        'iterations': 'N/A', 'log_path': log_path,
                    })
                    pending.discard(f)
                    # Note: this does NOT kill the underlying worker process --
                    # ProcessPoolExecutor can't cancel a running task. If you
                    # need a hard kill, see the note below.

    print_summary_table(results)
    return
