# -*- coding: utf-8 -*-
# ========= #
# OPTIMIZER #
# ========= #

import re
import os
import importlib
import shutil
import inspect
import subprocess
import numpy as np
import stk
from NEXHEDRA.stk_topogen import generate_stk_template
from NEXHEDRA.stk_topogen import build_cage_factory
from NEXHEDRA.user_data import show_stk_mol
from NEXHEDRA.user_data import user_inputs
from NEXHEDRA.user_data import load_building_block_safe
from NEXHEDRA.essentials import count_atoms_in_mol2
from NEXHEDRA.essentials import extract_atom_types_from_mol2
from NEXHEDRA.essentials import parse_mol2_connectivity_with_sorted_atoms
from NEXHEDRA.essentials import format_mol2_atom_line
from NEXHEDRA.essentials import rename_residues_by_input_sequences
from NEXHEDRA.essentials import rename_residues
from NEXHEDRA.essentials import tag_mol2_residues_from_categories
from NEXHEDRA.essentials import category_residue_prefixes
from NEXHEDRA.essentials import get_all_residues_with_atoms
from NEXHEDRA.essentials import extract_residue_connections
from NEXHEDRA.essentials import compute_residue_distances
from NEXHEDRA.essentials import compute_min_interatomic_clash
from NEXHEDRA.UFF_obabel import optimize_mol_with_uff
from NEXHEDRA.UFF_obabel import energy_mol_with_uff
from NEXHEDRA.dummy_placer import DUMMY_PLACER_ELEMENT, DUMMY_ORIENTATION_ELEMENT
from NEXHEDRA.dummy_placer import strip_dummy_atoms_from_mol2 

######################################################################################################################################################

GREEN  = '\033[38;2;0;255;0m'
ORANGE = '\033[38;2;255;128;0m'
YELLOW = '\033[38;2;255;255;0m'
RED    = '\033[38;2;255;0;0m'
RESET  = '\033[0m'

# -----------------------------------------------------------------------------
# Clash thresholds
# -----------------------------------------------------------------------------
_CLASH_FLOOR_FRAC  = 0.12
_CLASH_SOFT_FRAC   = 0.17
_CLASH_ACCEPT_FRAC = 0.23

_COVALENT_RADII = {
    "H": 0.31, "C": 0.77, "N": 0.75, "O": 0.73, "S": 1.02,
    "P": 1.06, "F": 0.64, "Cl": 0.99, "Br": 1.14, "I": 1.33,
    "Zn": 1.22, "Fe": 1.25, "Co": 1.26, "Ni": 1.24, "Cu": 1.28,
    "Pd": 1.31, "Pt": 1.28, "Au": 1.44, "Ag": 1.34,
}
_DEFAULT_RADIUS = 0.80


# ---------------------------------------------------------------------------
# Â Coordinate-corruption sentinel exception
# ---------------------------------------------------------------------------
class CoordinateCorruptionError(Exception):
    """
    Raised when a PDB file produced by STK/obabel contains unparseable or
    overflowed coordinate fields.  Carries *last_good_iter* so the caller
    can immediately terminate the optimisation loop and move the last valid
    geometry to the FAILED folder without any further iterations.
    """
    def __init__(self, message="", last_good_iter=None):
        super().__init__(message)
        self.last_good_iter = last_good_iter


def estimate_fragment_vdw_diameter(all_positions, res_a, res_b):
    def _avg_radius(residue):
        atoms = all_positions.get(residue, {})
        if not atoms:
            return _DEFAULT_RADIUS
        radii = [_COVALENT_RADII.get(sym[:1].upper(), _DEFAULT_RADIUS) for sym in atoms]
        return sum(radii) / len(radii)
    return _avg_radius(res_a) + _avg_radius(res_b)


######################################################################################################################################################
# SPHERICAL PUSH  Â  core projection
######################################################################################################################################################

def apply_spherical_push(
    mol2_path: str,
    iteration=None,
    relaxation_factor=1.0,
    exclude_atom_types=None,
) -> dict:
    """
    Project every inter-residue linking atom onto the best-fit sphere and
    move its entire residue rigidly by the mean correction.
    Works on the mol2 files.
    Returns serial_translations {atom_id (int): np.ndarray([dx,dy,dz])}.
    """

    def _fit_sphere(points: np.ndarray):
        A = np.hstack((2.0 * points, np.ones((len(points), 1))))
        b = np.sum(points ** 2, axis=1)
        sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
        center = sol[:3]
        radius = float(np.sqrt(np.dot(center, center) + sol[3]))
        return center, radius

    # ------------------------------------------------------------------
    # 1. Parse mol2
    # ------------------------------------------------------------------
    lines = open(mol2_path).readlines()

    all_residues_positions = get_all_residues_with_atoms(mol2_path, exclude_atom_types=exclude_atom_types)
    fmt_conn, _, _         = parse_mol2_connectivity_with_sorted_atoms(mol2_path, exclude_atom_types=exclude_atom_types)
    residue_connections    = extract_residue_connections(fmt_conn)

    # ------------------------------------------------------------------
    # 2. Identify ATOM-section line indices
    # ------------------------------------------------------------------
    in_atom          = False
    atom_line_indices = set()
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped == '@<TRIPOS>ATOM':
            in_atom = True;  continue
        if stripped.startswith('@<TRIPOS>') and in_atom:
            in_atom = False; continue
        if in_atom and stripped:
            atom_line_indices.add(i)

    # ------------------------------------------------------------------
    # 3. Collect unique linking-atom positions per residue
    # ------------------------------------------------------------------
    linking_atoms_per_residue: dict = {}
    for residue_str, (linked_atoms, _) in residue_connections.items():
        residue_name = residue_str.split(": ")[-1]
        seen, unique_atoms = set(), []
        for a in linked_atoms:
            if a not in seen:
                seen.add(a); unique_atoms.append(a)
        linking_atoms_per_residue[residue_name] = unique_atoms

    linking_positions = []
    linking_ids       = []

    for res, atoms in linking_atoms_per_residue.items():
        if res not in all_residues_positions:
            continue
        for atom in atoms:
            if atom in all_residues_positions[res]:
                linking_positions.append(np.array(all_residues_positions[res][atom]))
                linking_ids.append((res, atom))

    if len(linking_positions) < 4:
        return {}

    linking_positions = np.array(linking_positions)

    # ------------------------------------------------------------------
    # 4. Fit sphere
    # ------------------------------------------------------------------
    center, radius = _fit_sphere(linking_positions)

    # ------------------------------------------------------------------
    # 5. Project linking atoms onto sphere; accumulate per-residue corrections
    # ------------------------------------------------------------------
    residue_corrections: dict = {}
    projected_radii    = []

    for pos, (res, _) in zip(linking_positions, linking_ids):
        vec = pos - center
        r   = np.linalg.norm(vec)
        if r < 1e-10:
            continue
        projected  = center + radius * (vec / r)
        projected_radii.append(float(np.linalg.norm(projected - center)))
        correction = (projected - pos) * relaxation_factor
        residue_corrections.setdefault(res, []).append(correction)

    # ------------------------------------------------------------------
    # 6. Mean correction → rigid translation per residue
    # ------------------------------------------------------------------
    translations: dict = {
        res: np.mean(corrections, axis=0)
        for res, corrections in residue_corrections.items()
    }

    # ------------------------------------------------------------------
    # 7. Apply translations to mol2 ATOM lines
    # ------------------------------------------------------------------
    modified = list(lines)
    for i in atom_line_indices:
        parts = lines[i].strip().split()
        if len(parts) < 8:
            continue
        res = parts[7]
        if res not in translations:
            continue
        try:
            x = float(parts[2])
            y = float(parts[3])
            z = float(parts[4])
        except ValueError:
            continue
        dx, dy, dz = translations[res]
        parts[2] = f"{x + dx:.4f}"
        parts[3] = f"{y + dy:.4f}"
        parts[4] = f"{z + dz:.4f}"
        modified[i] = format_mol2_atom_line(parts) + '\n'

    # ------------------------------------------------------------------
    # 8. Build atom_serial → translation map for raw-mol2 propagation
    # ------------------------------------------------------------------
    serial_translations: dict = {}
    for i in atom_line_indices:
        parts = lines[i].strip().split()
        if len(parts) < 8:
            continue
        res = parts[7]
        if res not in translations:
            continue
        try:
            serial = int(parts[0])
        except ValueError:
            continue
        serial_translations[serial] = translations[res]

    # ------------------------------------------------------------------
    # 9. Diagnostic log
    # ------------------------------------------------------------------
    r_min = min(projected_radii) if projected_radii else float('nan')
    r_max = max(projected_radii) if projected_radii else float('nan')
    print(
        f"{YELLOW}"
        f"[iter {iteration}] [spherical-push] "
        f"center={center.round(3)} "
        f"radius={radius:.3f} "
        f"proj-r={r_min:.3f}-{r_max:.3f} "
        f"residues={len(translations)}"
        f"{RESET}"
    )

    # ------------------------------------------------------------------
    # 10. Write modified mol2 in-place
    # ------------------------------------------------------------------
    with open(mol2_path, 'w') as fh:
        fh.writelines(modified)

    return serial_translations

######################################################################################################################################################

def propagate_push_to_raw_mol2(raw_mol2_path: str, serial_translations: dict) -> None:
    """
    Apply push translations (keyed by mol2 atom_id) to the raw obabel-generated
    mol2 file in-place.
    """
    if not serial_translations or not os.path.exists(raw_mol2_path):
        return

    lines    = open(raw_mol2_path).readlines()
    modified = list(lines)
    in_atom  = False

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped == '@<TRIPOS>ATOM':
            in_atom = True;  continue
        if stripped.startswith('@<TRIPOS>') and in_atom:
            in_atom = False; continue
        if not in_atom or not stripped:
            continue
        parts = stripped.split()
        if len(parts) < 5:
            continue
        try:
            serial = int(parts[0])
        except ValueError:
            continue
        if serial not in serial_translations:
            continue
        try:
            x = float(parts[2])
            y = float(parts[3])
            z = float(parts[4])
        except ValueError:
            continue
        t = serial_translations[serial]
        parts[2] = f"{x + t[0]:.4f}"
        parts[3] = f"{y + t[1]:.4f}"
        parts[4] = f"{z + t[2]:.4f}"
        modified[i] = format_mol2_atom_line(parts) + '\n'

    with open(raw_mol2_path, 'w') as fh:
        fh.writelines(modified)

#####################################################################################################################

def propagate_push_to_raw_mol(raw_mol_path: str, serial_translations: dict) -> None:
    """
    Apply push translations directly to the STK-written V2000 mol file in-place.

    This preserves every bond order, atom type, stereo flag, and formal charge
    that STK encoded — only the x/y/z coordinates change.  Avoids the obabel
    mol2→mol roundtrip that Kekuléizes aromatic rings and routinely corrupts
    bond orders for large cage molecules.
    """
    if not serial_translations or not os.path.exists(raw_mol_path):
        return

    lines = open(raw_mol_path).readlines()

    # ── locate atom block ──────────────────────────────────────────────
    # Counts line is always line index 3; first 3 chars = atom count.
    try:
        n_atoms = int(lines[3][:3])
    except (IndexError, ValueError):
        print(f"{ORANGE}[mol-push] Could not parse atom count from {raw_mol_path}; skipping.{RESET}")
        return

    atom_start = 4          
    modified   = list(lines)

    for atom_idx in range(n_atoms):
        line_idx = atom_start + atom_idx
        serial   = atom_idx + 1            

        if serial not in serial_translations:
            continue

        line = lines[line_idx]
        if len(line) < 30:
            continue

        try:
            x = float(line[0:10])
            y = float(line[10:20])
            z = float(line[20:30])
        except ValueError:
            continue

        t = serial_translations[serial]
        modified[line_idx] = (
            f"{x + t[0]:10.4f}"
            f"{y + t[1]:10.4f}"
            f"{z + t[2]:10.4f}"
            + line[30:]
        )

    with open(raw_mol_path, 'w') as fh:
        fh.writelines(modified)

#####################################################################################################################

def validate_mol2_coordinates(mol2_path: str) -> bool:
    """
    Check that every @<TRIPOS>ATOM line has parseable x y z fields.
    Returns True if valid, False on any error.
    """
    if not os.path.exists(mol2_path):
        return False
    try:
        in_atom = False
        with open(mol2_path, 'r') as fh:
            for line in fh:
                stripped = line.strip()
                if stripped == '@<TRIPOS>ATOM':
                    in_atom = True;  continue
                if stripped.startswith('@<TRIPOS>') and in_atom:
                    in_atom = False; continue
                if in_atom and stripped:
                    parts = stripped.split()
                    if len(parts) >= 5:
                        try:
                            float(parts[2]); float(parts[3]); float(parts[4])
                        except ValueError:
                            return False
        return True
    except Exception:
        return False

######################################################################################################################################################

def filter_inputs(user_inputs_data):
    """
    Filter the user input data,
    and it drives them spefically to the main core functions.
    """    
    functions = {
        "generate_stk_template":    generate_stk_template,
        "generate_mol2":       generate_mol2,
        "topology_optimizer":  topology_optimizer,
        "optimized_mol2_file": optimized_mol2_file,   
    }

    user_inputs_data = user_inputs_data.copy()
    user_inputs_data.update({
        "target_distance": user_inputs_data.get("target_distance", 1.5),
        "scaling_factor":  user_inputs_data.get("scaling_factor",  1),
        "scaling_step":    user_inputs_data.get("scaling_step",    0.01),
        "tolerance":       user_inputs_data.get("tolerance",       0.12),
        "max_iterations":  user_inputs_data.get("distance_iterations", 200),
        "max_ratio":       user_inputs_data.get("max_ratio", 1.5),
    })

    if "fragment_map" not in user_inputs_data:
        if "vertex_indices_map" in user_inputs_data and "linker_indices_map" in user_inputs_data:
            user_inputs_data["fragment_map"] = {
                "vertex_indices_map": user_inputs_data["vertex_indices_map"],
                "linker_indices_map": user_inputs_data["linker_indices_map"],
            }
        else:
            raise ValueError("Missing 'fragment_map' in user_inputs_data")

    building_blocks = {}
    for tag in ["c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12"]:
        frags = user_inputs_data.get("vertex_fragment_index_map", {}).get(tag, [])
        if frags:
            building_blocks[tag] = [(item[0][0], item[1]) for item in frags]
    for tag in ["l2", "l3", "l4", "l5", "l6", "l7", "l8", "l9", "l10", "l11", "l12"]:
        frags = user_inputs_data.get("linker_fragment_index_map", {}).get(tag, [])
        if frags:
            building_blocks[tag] = [(item[0][0], item[1]) for item in frags]

    filtered_data = {}
    for name, func in functions.items():
        func_params = inspect.signature(func).parameters
        filtered_data[name] = {
            key: user_inputs_data[key]
            for key in func_params
            if key in user_inputs_data
        }

    for fn in ["generate_mol2", "update_scaling_factor_in_file",
               "regenerate_mol2", "topology_optimizer"]:
        if fn in filtered_data:
            filtered_data[fn].update(building_blocks)

    generate_stk_template(**filtered_data["generate_stk_template"])

    return (
        filtered_data["generate_stk_template"],
        filtered_data["generate_mol2"],
        filtered_data["topology_optimizer"],
        filtered_data["optimized_mol2_file"],    
    )

######################################################################################################################################################

def generate_mol2(output_dir, module_file_path, t, topology_type, **building_blocks):
    import copy
    cage_name   = f"{t}_test"
    topology_wn = re.sub(r'^\d', '', t)

    if module_file_path is None and t in ['Lanternshape']:
        script_dir       = os.path.dirname(os.path.abspath(__file__))
        poly_folder      = os.path.join(script_dir, "custom_meshes")
        module_file_path = os.path.join(poly_folder, f"{topology_wn}.py")
        if not os.path.isfile(module_file_path):
            raise FileNotFoundError(f"Expected Polyhedron file '{module_file_path}' not found.")

    base_name   = os.path.basename(module_file_path)
    module_name = os.path.splitext(base_name)[0]
    spec        = importlib.util.spec_from_file_location(module_name, module_file_path)
    module      = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    function_name = f"{topology_wn}"
    if not hasattr(module, function_name):
        raise ValueError(f"Function '{function_name}' not found in module '{module_name}'.")
    build_cage = getattr(module, function_name)

    expanded_blocks = {}
    for tag, block_list in building_blocks.items():
        if isinstance(block_list, list):
            for i, item in enumerate(block_list):
                if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], list):
                    expanded_blocks[f"{tag}_{i}"] = (item[0], tuple(item[1]))
                elif isinstance(item, tuple):
                    expanded_blocks[f"{tag}_{i}"] = item[0]
                else:
                    expanded_blocks[f"{tag}_{i}"] = item
        else:
            expanded_blocks[tag] = block_list

    os.chdir(output_dir)
    cage = build_cage(cage_name, output_dir, **expanded_blocks)

    mol_path  = os.path.join(output_dir, f"{t}.mol")
    mol2_path = os.path.join(output_dir, f"{t}.mol2")
    stk.MolWriter().write(cage, mol_path)
    subprocess.run(f"obabel {mol_path} -O {mol2_path}", shell=True, stderr=subprocess.DEVNULL)
    load_building_block_safe(path=mol_path)

######################################################################################################################################################

def update_scaling_factor_in_file(module_file_path, scaling_factor, iteration, output_dir, t, topology_type, **building_blocks):
    if t in ['Lanternshape']:
        script_dir       = os.path.dirname(os.path.abspath(__file__))
        module_file_path = os.path.join(script_dir, "custom_meshes", f"{t}.py")
        if not os.path.isfile(module_file_path):
            raise FileNotFoundError(f"Expected Polyhedron file '{module_file_path}' not found.")

    position_regex = r"position=\[([^\]]*)\]"
    with open(module_file_path, 'r') as file:
        content = file.read()

    def scale_positions(match):
        values        = [float(v.strip()) for v in match.group(1).split(',')]
        scaled_values = [v * scaling_factor for v in values]
        return f"position=[{', '.join(f'{v:.3f}' for v in scaled_values)}]"

    updated_content      = re.sub(position_regex, scale_positions, content)
    base_name            = os.path.basename(module_file_path)
    module_name, ext     = os.path.splitext(base_name)
    new_module_file_path = os.path.join(output_dir, f"{module_name}_{iteration}{ext}")
    with open(new_module_file_path, 'w') as file:
        file.write(updated_content)

    regenerate_mol2(output_dir, new_module_file_path, iteration, t, topology_type, **building_blocks)

######################################################################################################################################################

def regenerate_mol2(output_dir, module_file_path, iteration, t, topology_type, **building_blocks):
    topology_wn = re.sub(r'^\d', '', t)

    if module_file_path is None and t in ['Lanternshape']:
        script_dir       = os.path.dirname(os.path.abspath(__file__))
        module_file_path = os.path.join(script_dir, "custom_meshes", f"{topology_wn}.py")
        if not os.path.isfile(module_file_path):
            raise FileNotFoundError(f"Expected Polyhedron file '{module_file_path}' not found.")

    base_name   = os.path.basename(module_file_path)
    module_name = os.path.splitext(base_name)[0]
    spec        = importlib.util.spec_from_file_location(module_name, module_file_path)
    module      = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    function_name = f"{topology_wn}"
    if not hasattr(module, function_name):
        raise ValueError(f"Function '{function_name}' not found in module '{module_name}'.")
    build_cage = getattr(module, function_name)

    expanded_blocks = {}
    for tag, block_list in building_blocks.items():
        if isinstance(block_list, list):
            for i, item in enumerate(block_list):
                if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], list):
                    expanded_blocks[f"{tag}_{i}"] = (item[0], tuple(item[1]))
                elif isinstance(item, tuple):
                    expanded_blocks[f"{tag}_{i}"] = item[0]
                else:
                    expanded_blocks[f"{tag}_{i}"] = item
        else:
            expanded_blocks[tag] = block_list

    os.chdir(output_dir)
    cage     = build_cage(f"{t}_test", output_dir, **expanded_blocks)
    mol_path = os.path.join(output_dir, f'{t}_{iteration}.mol')
    stk.MolWriter().write(cage, mol_path)
    subprocess.run(
        f"obabel {mol_path} -O {t}_{iteration}.mol2",
        shell=True, stderr=subprocess.DEVNULL
    )

#########################################################################################################################################################

def topology_optimizer(
    module_file_path, output_dir, ligand_mol2_vertexes, ligand_mol2_faces_edges,
    target_distance, scaling_factor, scaling_step, tolerance, max_iterations,
    t, topology_type, exclude_faces=None, included_face_sizes=None, max_ratio=1.5, **building_blocks
):
    kept_files                = []
    last_successful_iteration = None
    _last_min_dist = None
    _last_max_dist = None

    direct_connection = (topology_type == "Direct-connection")
    junction_label     = "Z*<->Z*" if direct_connection else "L*<->Z*"
    DUMMY_EXCLUDE = {DUMMY_PLACER_ELEMENT, DUMMY_ORIENTATION_ELEMENT}

    custom_types = (
        "Lanternshape_square", "Lanternshape_triangular",
        "Lanternshape_pentagonal", "Lanternshape_hexagonal",
    )
    is_custom_polyhedron = t in custom_types

    cage_factory = None
    if not is_custom_polyhedron:
        cage_factory = build_cage_factory(
            t, topology_type,
            exclude_faces=exclude_faces,
            included_face_sizes=included_face_sizes,
        )

    if is_custom_polyhedron:
        script_dir       = os.path.dirname(os.path.abspath(__file__))
        module_file_path = os.path.join(script_dir, "custom_meshes", f"{t}.py")
        if not os.path.isfile(module_file_path):
            raise FileNotFoundError(f"Expected Polyhedron file '{module_file_path}' not found.")

    if isinstance(ligand_mol2_vertexes, str):
        ligand_mol2_vertexes = [ligand_mol2_vertexes]

    vertex_infos = [
        {
            'tag':        f"V{i}",
            'sequence':   extract_atom_types_from_mol2(mol2),
            'atom_count': count_atoms_in_mol2(mol2),
        }
        for i, mol2 in enumerate(ligand_mol2_vertexes)
    ]

    if isinstance(ligand_mol2_faces_edges, str):
        ligand_mol2_faces_edges = [ligand_mol2_faces_edges]

    li   = []
    li_n = 0
    for mol2 in ligand_mol2_faces_edges:
        li.extend(extract_atom_types_from_mol2(mol2))
        li_n += count_atoms_in_mol2(mol2)

    if isinstance(ligand_mol2_faces_edges, str):
        ligand_mol2_faces_edges = [ligand_mol2_faces_edges]

    li   = []
    li_n = 0
    for mol2 in ligand_mol2_faces_edges:
        li.extend(extract_atom_types_from_mol2(mol2))
        li_n += count_atoms_in_mol2(mol2)

    class ClashAcceptable(Exception):
        def __init__(self, iteration, intermediate_mol2):
            self.iteration         = iteration
            self.intermediate_mol2 = intermediate_mol2

    INTERATOMIC_CLASH_ACCEPT = 1.0

    _best_clash_free = {"iteration": None, "junction_dist": float('inf')}
    _iteration_cache = {}

    def _find_last_good_iter():
        for prev_iter in sorted(_iteration_cache.keys(), reverse=True):
            if _iteration_cache[prev_iter].get('min_dist') is not None:
                return prev_iter
        return None

    def emergency_finalize_to_failed(last_good_iter, reason="coordinate corruption"):
        print(f"{RED}[STOP] {reason}{RESET}")
        if last_good_iter is not None:
            print(f"{RED}Preserving last valid iteration {last_good_iter} in FAILED folder.{RESET}")
            try:
                finalize_without_uff(last_good_iter)
            except Exception as ex:
                print(f"{RED}Warning during emergency finalise: {ex}{RESET}")
        else:
            print(f"{RED}No valid iteration found. Moving folder to FAILED as-is.{RESET}")
            os.makedirs(os.path.join(output_dir, "output"), exist_ok=True)

        failed_root = os.path.join(os.path.dirname(output_dir), "FAILED")
        os.makedirs(failed_root, exist_ok=True)
        dest = os.path.join(failed_root, os.path.basename(output_dir))
        if os.path.exists(dest):
            shutil.rmtree(dest)
        if os.path.exists(output_dir):
            shutil.move(output_dir, dest)
        print(f"{RED}Topology folder moved to: {dest}{RESET}")

    def _register_clash_free(iteration, junction_dist):
        if junction_dist is None:
            return
        current_best = _best_clash_free["junction_dist"]
        if abs(junction_dist - target_distance) < abs(current_best - target_distance):
            _best_clash_free["iteration"]     = iteration
            _best_clash_free["junction_dist"] = junction_dist

    # -------------------------------------------------------------------
    # Core iteration
    # -------------------------------------------------------------------
    def run_iteration(sf, iteration):
        if is_custom_polyhedron:
            update_scaling_factor_in_file(
                module_file_path, sf, iteration, output_dir, t, topology_type, **building_blocks
            )
            input_mol2_path = os.path.join(output_dir, f"{t}_{iteration}.mol2")

            # Legacy custom path: no direct stk.ConstructedMolecule
            # object is returned to us here, so it relies on the
            # atom-name-sequence matcher.
            
            renamed_content = rename_residues_by_input_sequences(
                input_mol2_path,
                [vi['sequence'] for vi in vertex_infos],
                [vi['tag']      for vi in vertex_infos],
                "SE2",
            )
            renamed_mol2_path = os.path.join(output_dir, f"renamed_by_sequences_{iteration}.mol2")
            with open(renamed_mol2_path, "w") as fh:
                fh.write(renamed_content)

            intermediate_mol2 = os.path.join(output_dir, f"renamed_by_residues_{iteration}.mol2")
            rename_residues(renamed_mol2_path, vertex_infos, li_n, output_path=intermediate_mol2)

        else:
            cage, atom_categories = cage_factory.build(sf, **building_blocks)
            mol_path  = os.path.join(output_dir, f"{t}_{iteration}.mol")
            mol2_path = os.path.join(output_dir, f"{t}_{iteration}.mol2")
            stk.MolWriter().write(cage, mol_path)
            subprocess.run(f"obabel {mol_path} -O {mol2_path}", shell=True, stderr=subprocess.DEVNULL)

            input_mol2_path    = mol2_path
            intermediate_mol2  = os.path.join(output_dir, f"renamed_by_residues_{iteration}.mol2")
            tag_mol2_residues_from_categories(
                input_mol2_path, atom_categories, category_residue_prefixes,
                output_path=intermediate_mol2,
            )
            renamed_mol2_path = intermediate_mol2 

        # PRE-PUSH
        all_positions_pre  = get_all_residues_with_atoms(intermediate_mol2, exclude_atom_types=DUMMY_EXCLUDE)
        fmt_conn_pre, _, _ = parse_mol2_connectivity_with_sorted_atoms(intermediate_mol2, exclude_atom_types=DUMMY_EXCLUDE)
        res_conn_pre       = extract_residue_connections(fmt_conn_pre)
        _, _, min_dist_pre, max_dist_pre, skipped_pre, total_pre = compute_residue_distances(
            res_conn_pre, all_positions_pre, iteration=iteration, verbose=False)

        clash_dist_pre, clash_a1_pre, clash_a2_pre = compute_min_interatomic_clash(
            all_positions_pre, direct_connection=direct_connection
        )

        def _res_from_atom(atom_label):
            parts = str(atom_label).split("_")
            return parts[0] if parts else atom_label

        pre_clash_flag = False
        if clash_dist_pre is not None:
            res_a_pre    = _res_from_atom(clash_a1_pre)
            res_b_pre    = _res_from_atom(clash_a2_pre)
            vdw_diam_pre = estimate_fragment_vdw_diameter(all_positions_pre, res_a_pre, res_b_pre)
            floor_thr_pre = _CLASH_FLOOR_FRAC * vdw_diam_pre
            if clash_dist_pre < floor_thr_pre:
                raise RuntimeError(
                    f"hard steric clash (pre-push): {clash_dist_pre:.3f} A < floor {floor_thr_pre:.3f} A"
                )
            pre_clash_flag = clash_dist_pre < INTERATOMIC_CLASH_ACCEPT

        with open(intermediate_mol2, 'r') as fh:
            pre_push_mol2_content = fh.read()

        # SPHERICAL PUSH
        serial_translations = apply_spherical_push(
            intermediate_mol2, iteration=iteration, exclude_atom_types=DUMMY_EXCLUDE
        )

        # POST-PUSH
        all_positions_post  = get_all_residues_with_atoms(intermediate_mol2, exclude_atom_types=DUMMY_EXCLUDE)
        fmt_conn_post, _, _ = parse_mol2_connectivity_with_sorted_atoms(intermediate_mol2, exclude_atom_types=DUMMY_EXCLUDE)
        res_conn_post       = extract_residue_connections(fmt_conn_post)
        _, _, min_dist_post, max_dist_post, skipped_post, total_post = compute_residue_distances(
            res_conn_post, all_positions_post, iteration=iteration, verbose=False)

        clash_dist_post, clash_a1_post, clash_a2_post = compute_min_interatomic_clash(
            all_positions_post, direct_connection=direct_connection
        )

        post_clash_flag = False
        if clash_dist_post is not None:
            res_a_post     = _res_from_atom(clash_a1_post)
            res_b_post     = _res_from_atom(clash_a2_post)
            vdw_diam_post  = estimate_fragment_vdw_diameter(all_positions_post, res_a_post, res_b_post)
            floor_thr_post = _CLASH_FLOOR_FRAC * vdw_diam_post

            if clash_dist_post < floor_thr_post:
                # ── hard clash from push → revert to pre-push ──────────────
                print(
                    f"{ORANGE}[iter {iteration}] Push caused hard clash "
                    f"({clash_dist_post:.3f} A < {floor_thr_post:.3f} A). "
                    f"Reverting to pre-push geometry.{RESET}"
                )
                with open(intermediate_mol2, 'w') as fh:
                    fh.write(pre_push_mol2_content)
                # raw mol  → already at STK pre-push coords
                # raw mol2 → already at STK/obabel pre-push coords
                all_positions = all_positions_pre
                min_dist      = min_dist_pre;   max_dist    = max_dist_pre
                clash_dist    = clash_dist_pre; clash_flag  = pre_clash_flag
                skipped_pairs = skipped_pre;    total_pairs = total_pre
                clash_a1      = clash_a1_pre;   clash_a2    = clash_a2_pre

            else:
                post_clash_flag = clash_dist_post < INTERATOMIC_CLASH_ACCEPT

                use_pre = False
                if min_dist_pre is not None and min_dist_post is not None:
                    pre_score  = abs(min_dist_pre  - target_distance)
                    post_score = abs(min_dist_post - target_distance)
                    if pre_clash_flag:  pre_score  += 10.0
                    if post_clash_flag: post_score += 10.0
                    ratio_pre  = max_dist_pre  / min_dist_pre  if min_dist_pre  > 0 else float('inf')
                    ratio_post = max_dist_post / min_dist_post if min_dist_post > 0 else float('inf')
                    RATIO_PENALTY_WEIGHT = 1.0
                    pre_score  += RATIO_PENALTY_WEIGHT * abs(ratio_pre  - 1.0)
                    post_score += RATIO_PENALTY_WEIGHT * abs(ratio_post - 1.0)
                    if pre_score < post_score:
                        use_pre = True
                        print(
                            f"{YELLOW}[iter {iteration}] Pre-push is better "
                            f"(pre: {min_dist_pre:.3f} Å, ratio={ratio_pre:.3f}; "
                            f"post: {min_dist_post:.3f} Å, ratio={ratio_post:.3f}). "
                            f"Reverting.{RESET}"
                        )

                if use_pre:
                    # ── revert to pre-push ──────────────────────────────────
                    with open(intermediate_mol2, 'w') as fh:
                        fh.write(pre_push_mol2_content)
                    # raw mol  → already at STK pre-push coords
                    # raw mol2 → already at STK/obabel pre-push coords
                    all_positions = all_positions_pre
                    min_dist      = min_dist_pre;   max_dist    = max_dist_pre
                    clash_dist    = clash_dist_pre; clash_flag  = pre_clash_flag
                    skipped_pairs = skipped_pre;    total_pairs = total_pre
                    clash_a1      = clash_a1_pre;   clash_a2    = clash_a2_pre
                else:
                    # ── keep post-push → propagate coords to raw files ──────
                    if serial_translations:
                        mol_path = os.path.join(output_dir, f"{t}_{iteration}.mol")
                        propagate_push_to_raw_mol(mol_path, serial_translations)
                        raw_mol2_path = os.path.join(output_dir, f"{t}_{iteration}.mol2")
                        propagate_push_to_raw_mol2(raw_mol2_path, serial_translations)
                    all_positions = all_positions_post
                    min_dist      = min_dist_post;   max_dist    = max_dist_post
                    clash_dist    = clash_dist_post; clash_flag  = post_clash_flag
                    skipped_pairs = skipped_post;    total_pairs = total_post
                    clash_a1      = clash_a1_post;   clash_a2    = clash_a2_post
        else:
            # ── no post-push clash computed → keep post-push ────────────────
            if serial_translations:
                mol_path = os.path.join(output_dir, f"{t}_{iteration}.mol")
                propagate_push_to_raw_mol(mol_path, serial_translations)
                raw_mol2_path = os.path.join(output_dir, f"{t}_{iteration}.mol2")
                propagate_push_to_raw_mol2(raw_mol2_path, serial_translations)
            all_positions = all_positions_post
            min_dist      = min_dist_post;   max_dist    = max_dist_post
            clash_dist    = clash_dist_post; clash_flag  = post_clash_flag
            skipped_pairs = skipped_post;    total_pairs = total_post
            clash_a1      = clash_a1_post;   clash_a2    = clash_a2_post

        if min_dist_pre is not None and min_dist_post is not None:
            ratio_pre  = max_dist_pre  / min_dist_pre  if min_dist_pre  > 0 else float('inf')
            ratio_post = max_dist_post / min_dist_post if min_dist_post > 0 else float('inf')
            print(
                f"{YELLOW}[iter {iteration}] Pre-push:  "
                f"min={min_dist_pre:.3f} max={max_dist_pre:.3f} ratio={ratio_pre:.3f}\n"
                f"[iter {iteration}] Post-push: "
                f"min={min_dist_post:.3f} max={max_dist_post:.3f} ratio={ratio_post:.3f}{RESET}"
            )

        _, _, _, _, _, _ = compute_residue_distances(
            res_conn_post if min_dist == min_dist_post else res_conn_pre,
            all_positions, iteration=iteration, verbose=True)

        nonlocal _last_min_dist, _last_max_dist
        _last_min_dist = min_dist
        _last_max_dist = max_dist

        if clash_dist is not None:
            res_a    = _res_from_atom(clash_a1)
            res_b    = _res_from_atom(clash_a2)
            vdw_diam = estimate_fragment_vdw_diameter(all_positions, res_a, res_b)
            floor_thr = _CLASH_FLOOR_FRAC * vdw_diam
            if clash_dist < floor_thr:
                raise RuntimeError(
                    f"hard steric clash: {clash_dist:.3f} A < floor {floor_thr:.3f} A "
                    f"(vdW={vdw_diam:.2f} A, pair {clash_a1} vs {clash_a2})"
                )

        if not clash_flag:
            _register_clash_free(iteration, min_dist)

        _iteration_cache[iteration] = {
            'sf':            sf,
            'min_dist':      min_dist,
            'max_dist':      max_dist,
            'clash_dist':    clash_dist,
            'clash_ok':      not clash_flag,
            'int_mol2':      intermediate_mol2,
            'ren_mol2':      renamed_mol2_path,
            'skipped_pairs': skipped_pairs,
            'total_pairs':   total_pairs,
        }

        return intermediate_mol2, renamed_mol2_path, min_dist, clash_dist, clash_a1, clash_a2, all_positions, clash_flag

    def safe_run_iteration(sf, iteration):
        try:
            result    = run_iteration(sf, iteration)
            int_mol2  = result[0]
            if int_mol2 and os.path.exists(int_mol2):
                if not validate_mol2_coordinates(int_mol2):
                    raise CoordinateCorruptionError(
                        f"Corrupted mol2 coordinates in {int_mol2}",
                        last_good_iter=_find_last_good_iter(),
                    )
            return result
        except (ClashAcceptable, CoordinateCorruptionError):
            raise
        except (ValueError, ZeroDivisionError, RuntimeError) as e:
            error_str = str(e).lower()
            _is_coord = (
                "could not convert string to float" in error_str
                or "parse" in error_str
                or "coordinates" in error_str
                or "unparseable" in error_str
            )
            if _is_coord:
                print(f"{RED}[iter {iteration}] Coordinate corruption detected: {e}{RESET}")
                raise CoordinateCorruptionError(str(e), last_good_iter=_find_last_good_iter())
            _iteration_cache[iteration] = {
                'sf': sf, 'min_dist': None, 'max_dist': None,
                'clash_dist': None, 'clash_ok': False,
                'int_mol2': None, 'ren_mol2': None,
            }
            return None, None, None, None, None, None, None, True

    # -------------------------------------------------------------------
    # Finalise helpers
    # -------------------------------------------------------------------
    def finalize(last_iter):
            last_iteration_dir = os.path.join(output_dir, "output")
            os.makedirs(last_iteration_dir, exist_ok=True)
    
            for file_name in [
                f"{t}_{last_iter}.mol2",
                f"{t}_{last_iter}.mol",
                f"{t}_edgeconnection_{last_iter}.py",
                f"{t}_faceconnection_{last_iter}.py",
                f"{t}_directconnection_{last_iter}.py",
                f"{t}_hybrid_{last_iter}.py",
                f"{t}_{last_iter}.py",
                f"renamed_by_sequences_{last_iter}.mol2",
                f"renamed_by_residues_{last_iter}.mol2",
            ]:
                src = os.path.join(output_dir, file_name)
                if os.path.exists(src):
                    shutil.move(src, os.path.join(last_iteration_dir, file_name))
    
            # ── sweep every remaining per-iteration file, regardless of index ──
            # Some phases (geometric_bracket's MAX_ITERS=25, the Direct-connection
            # coarse scan) can push iteration_counter past max_iterations, so a
            # fixed range(1, max_iterations+1) misses those files. Glob instead,
            # and explicitly protect anything already moved into last_iteration_dir.
            keep_prefixes = (f"{t}_{last_iter}.", f"{t}_{last_iter}_")
            for pattern in [
                f"{t}.mol2", f"{t}.mol",
                f"{t}_*.mol2", f"{t}_*.mol",
                f"{t}_edgeconnection.py", f"{t}_faceconnection.py",
                f"{t}_directconnection.py", f"{t}_hybrid.py",
                f"{t}_edgeconnection_*.py", f"{t}_faceconnection_*.py",
                f"{t}_directconnection_*.py", f"{t}_hybrid_*.py",
                f"{t}_*.py",
                f"renamed_by_sequences_*.mol2",
                f"renamed_by_residues_*.mol2",
            ]:
                for file_path in glob.glob(os.path.join(output_dir, pattern)):
                    base = os.path.basename(file_path)
                    if base.startswith(keep_prefixes):
                        continue
                    if os.path.exists(file_path):
                        os.remove(file_path)
    
            final_mol_path     = os.path.join(output_dir, "output", f"{t}_{last_iter}.mol")
            final_mol2_path    = os.path.join(output_dir, "output", f"{t}_{last_iter}.mol2")
            optimized_mol_path = os.path.join(output_dir, "output", f"{t}_{last_iter}_UFF_optimized.mol")
    
            # ---- strip placement-only dummy atoms before any further processing ----
            n_removed = strip_dummy_atoms_from_mol2(final_mol2_path, dummy_elements=(DUMMY_PLACER_ELEMENT, DUMMY_ORIENTATION_ELEMENT))
            if n_removed:
                print(f"{YELLOW}Removed {n_removed} dummy placer atom(s) "
                      f"('{DUMMY_PLACER_ELEMENT}') from {final_mol2_path} before UFF.{RESET}")
    
            # ── Two-step mol2 → pdb → mol conversion ─────────────────────────────
            # Direct mol2 → mol trusts Tripos types which may be non-aromatic (C.2
            # instead of C.ar) because the source V3000 mol had Kekulé bonds.
            # Going via PDB forces obabel to re-perceive bond orders purely from 3D
            # geometry and gives correct
            # UFF atom types for aromatic rings and metal complexes.
            # The t_N.mol2 raw file uses standard obabel subst_names (no Z*/L*
            # renamed residues), so the intermediate PDB has no column-overflow risk.
    
            if os.path.exists(final_mol2_path):
                temp_pdb_path = os.path.join(
                    output_dir, "output", f"{t}_{last_iter}.pdb"
                )
                subprocess.run(
                    f"obabel {final_mol2_path} -O {temp_pdb_path}",
                    shell=True, stderr=subprocess.DEVNULL
                )
                subprocess.run(
                    f"obabel {temp_pdb_path} -O {final_mol_path}",
                    shell=True, stderr=subprocess.DEVNULL
                )
    
            optimize_mol_with_uff(final_mol_path, optimized_mol_path)
    
            gg15 = load_building_block_safe(path=final_mol_path)
            print(f"{YELLOW}Structure at iteration {last_iter}:")
            show_stk_mol(gg15)
            
    def finalize_without_uff(last_iter):
        last_iteration_dir = os.path.join(output_dir, "output")
        os.makedirs(last_iteration_dir, exist_ok=True)
    
        for file_name in [
            f"{t}_{last_iter}.mol2",
            f"{t}_{last_iter}.mol",
            f"{t}_edgeconnection_{last_iter}.py",
            f"{t}_faceconnection_{last_iter}.py",
            f"{t}_directconnection_{last_iter}.py",
            f"{t}_hybrid_{last_iter}.py",
            f"{t}_{last_iter}.py",
            f"renamed_by_sequences_{last_iter}.mol2",
            f"renamed_by_residues_{last_iter}.mol2",
        ]:
            src = os.path.join(output_dir, file_name)
            if os.path.exists(src):
                shutil.move(src, os.path.join(last_iteration_dir, file_name))
    
        # ── sweep every remaining per-iteration file, regardless of index ──
        keep_prefixes = (f"{t}_{last_iter}.", f"{t}_{last_iter}_")
        for pattern in [
            f"{t}.mol2", f"{t}.mol",
            f"{t}_*.mol2", f"{t}_*.mol",
            f"{t}_edgeconnection.py", f"{t}_faceconnection.py",
            f"{t}_directconnection.py", f"{t}_hybrid.py",
            f"{t}_edgeconnection_*.py", f"{t}_faceconnection_*.py",
            f"{t}_directconnection_*.py", f"{t}_hybrid_*.py",
            f"{t}_*.py",
            f"renamed_by_sequences_*.mol2",
            f"renamed_by_residues_*.mol2",
        ]:
            for file_path in glob.glob(os.path.join(output_dir, pattern)):
                base = os.path.basename(file_path)
                if base.startswith(keep_prefixes):
                    continue
                if os.path.exists(file_path):
                    os.remove(file_path)
    
        final_mol_path = os.path.join(output_dir, "output", f"{t}_{last_iter}.mol")
    
        gg15 = load_building_block_safe(path=final_mol_path)
        print(f"{YELLOW}Structure at iteration {last_iter} (FAILED - no UFF optimization):")

    def _check_and_move_failed(last_iter, topology_dir=None):
        if last_iter not in _iteration_cache:
            print(f"{RED}Warning: No cached metrics for iteration {last_iter}{RESET}")
            return None, None, True

        cached   = _iteration_cache[last_iter]
        min_dist = cached['min_dist']
        max_dist = cached['max_dist']
        clash_ok = cached['clash_ok']

        if min_dist is None or max_dist is None:
            return min_dist, max_dist, True
        if min_dist <= 0:
            return min_dist, max_dist, True

        ratio = max_dist / min_dist

        dist_failed     = abs(min_dist - target_distance) > tolerance * 3.0
        clash_failed    = not clash_ok
        skip_frac       = cached.get('skipped_pairs', 0) / max(cached.get('total_pairs', 1), 1)
        coverage_failed = skip_frac > 0.05
        ratio_failed    = ratio > max_ratio
        failed = dist_failed or clash_failed or coverage_failed or ratio_failed

        print(
            f"{YELLOW}Structure quality check -- "
            f"min {junction_label} dist: {min_dist:.3f} Å, "
            f"max {junction_label} dist: {max_dist:.3f} Å, "
            f"ratio: {ratio:.3f}{RESET}"
        )

        if failed:
            reasons = []
            if dist_failed:     reasons.append(f"min_dist {min_dist:.3f} far from target {target_distance:.3f}")
            if clash_failed:    reasons.append(f"{junction_label} clash present")
            if coverage_failed: reasons.append(f"skipped {skip_frac:.0%} of junction pairs")
            if ratio_failed:    reasons.append(f"ratio {ratio:.2f} exceeds threshold {max_ratio:.2f}")
            print(f"{RED}FAILED: {', '.join(reasons)}{RESET}")

        return min_dist, max_dist, failed

    # ---------------------------------------
    # Observation registry + plateau tracker
    # ---------------------------------------
    class _ObsRegistry:
        def __init__(self):
            self._records = []
        def add(self, sf, dist):
            self._records.append((sf, dist))
        def monotonicity_sign(self, window=3):
            # Use only the most recent `window` observations rather than the
            # full history. A global regression over the whole run can be
            # flipped by a single outlier from an earlier, unrelated part of
            # the search (e.g. the initial coarse probe), causing the sign to
            # misclassify even when recent behavior is locally monotonic.
            recent = self._records[-window:] if window else self._records
            if len(recent) < 2:
                return 0
            sfs = [r[0] for r in recent]; dists = [r[1] for r in recent]
            mean_sf = sum(sfs)/len(sfs); mean_dist = sum(dists)/len(dists)
            cov = sum((s-mean_sf)*(d-mean_dist) for s,d in zip(sfs,dists))
            return 1 if cov >= 0 else -1
        def predict_sf(self, target_dist, current_sf, prev_sf, prev_dist, current_dist):
            if prev_sf is None or prev_dist is None or current_dist == prev_dist: return None
            slope = (current_sf - prev_sf) / (current_dist - prev_dist)
            step  = slope * (target_dist - current_dist)
            max_step = 0.5 * abs(current_sf)
            step = max(-max_step, min(max_step, step))
            return current_sf + step
        def sf_spread_ratio(self):
            if len(self._records) < 2: return 1.0
            sfs = [r[0] for r in self._records]; lo = min(sfs)
            return (max(sfs)/lo) if lo > 0 else 1.0
        def dist_spread(self):
            if len(self._records) < 2: return 0.0
            dists = [r[1] for r in self._records]
            return max(dists) - min(dists)

    obs = _ObsRegistry()

    PLATEAU_WINDOW = 5
    PLATEAU_TOL    = tolerance * 0.08
    prev_distances = []

    def _update_plateau(dist_value):
        prev_distances.append(dist_value)
        if len(prev_distances) > PLATEAU_WINDOW:
            prev_distances.pop(0)
        if len(prev_distances) == PLATEAU_WINDOW:
            finite = [d for d in prev_distances if d != float('inf')]
            if not finite: return True, float('inf')
            return True, max(finite) - min(finite)
        return False, None

    # ------------------------------
    # Phase 1: Geometric bracketing 
    # ------------------------------
    def geometric_bracket(initial_sf, initial_dist, iteration_counter):
        lo_sf, hi_sf               = None, None
        best_sf, best_dist         = initial_sf, initial_dist
        last_int_mol2, last_ren_mol2 = None, None
        mono                       = obs.monotonicity_sign()

        def _classify(sf, dist):
            nonlocal lo_sf, hi_sf
            if mono >= 0:
                if dist > target_distance: hi_sf = sf
                else:                      lo_sf = sf
            else:
                if dist > target_distance: lo_sf = sf
                else:                      hi_sf = sf

        _classify(initial_sf, initial_dist)

        ratio       = initial_dist / target_distance
        direction   = "down" if ratio > 1.0 else "up"
        BASE_COARSE = min(max(ratio ** 0.5, 1.3), 4.0)
        BASE_FINE   = 1.26
        SF_MIN = 1e-3; SF_MAX = 1e4
        MAX_ITERS = 25; SAT_WINDOW = 4; SAT_TOL = tolerance * 0.4; MAX_COLLAPSES = 3

        current_sf     = initial_sf
        base           = BASE_COARSE
        collapse_count = 0
        recent_dists   = [initial_dist]
        best_diff      = abs(initial_dist - target_distance)

        for k in range(1, MAX_ITERS + 1):
            candidate_sf = (current_sf * base) if direction == "up" else (current_sf / base)
            candidate_sf = max(min(candidate_sf, SF_MAX), SF_MIN)
            iteration_counter += 1

            result     = safe_run_iteration(candidate_sf, iteration_counter)
            int_mol2   = result[0]; ren_mol2 = result[1]
            dist       = result[2]; clash_flag = result[7] if len(result) > 7 else False

            _update_plateau(dist if dist is not None else float('inf'))

            if dist is None or clash_flag:
                if clash_flag and dist is not None:
                    current_mono = obs.monotonicity_sign()
                    if current_mono >= 0: lo_sf = candidate_sf
                    else:                 hi_sf = candidate_sf
                collapse_count += 1
                if collapse_count >= MAX_COLLAPSES:
                    if direction == "down":
                        base = BASE_FINE; collapse_count = 0
                    else:
                        direction = "down"; current_sf = initial_sf
                        base = BASE_COARSE; collapse_count = 0
                        recent_dists = [initial_dist]; lo_sf = None
                        hi_sf = initial_sf if obs.monotonicity_sign() >= 0 else None
                else:
                    base = BASE_FINE
                continue

            collapse_count = 0
            if int_mol2:
                kept_files.extend([int_mol2, ren_mol2])
                last_int_mol2, last_ren_mol2 = int_mol2, ren_mol2

            obs.add(candidate_sf, dist)
            current_sf = candidate_sf
            recent_dists.append(dist)
            mono = obs.monotonicity_sign()

            # Only replace best_sf/best_dist when this candidate is genuinely
            # closer to target_distance than anything seen so far in this
            # bracket call. 
            
            candidate_diff = abs(dist - target_distance)
            if candidate_diff < best_diff:
                best_sf, best_dist, best_diff = candidate_sf, dist, candidate_diff
                print(f"{GREEN}[bracket k={k}] New best: sf={best_sf:.6g} "
                      f"dist={best_dist:.3f} Å (diff={best_diff:.4f}){RESET}")

            if abs(dist - target_distance) < tolerance:
                return (lo_sf, hi_sf, candidate_sf, dist, iteration_counter,
                        last_int_mol2, last_ren_mol2, True)

            _classify(candidate_sf, dist)

            if lo_sf is not None and hi_sf is not None:
                if lo_sf > hi_sf: lo_sf, hi_sf = hi_sf, lo_sf
                return (lo_sf, hi_sf, best_sf, best_dist, iteration_counter,
                        last_int_mol2, last_ren_mol2, False)

            if len(recent_dists) >= SAT_WINDOW + 1:
                window = recent_dists[-SAT_WINDOW:]
                if max(window) - min(window) < SAT_TOL:
                    direction    = "up" if direction == "down" else "down"
                    current_sf   = initial_sf; base = BASE_COARSE
                    recent_dists = [initial_dist]
                    lo_sf = (initial_sf if direction == "up"   else None)
                    hi_sf = (initial_sf if direction == "down" else None)
                    continue

            if (len(recent_dists) >= 2 and
                    abs(dist - target_distance) > abs(recent_dists[-2] - target_distance) * 1.5):
                direction    = "up" if direction == "down" else "down"
                current_sf   = initial_sf; base = BASE_COARSE
                recent_dists = [initial_dist]
                lo_sf = (initial_sf if direction == "up"   else None)
                hi_sf = (initial_sf if direction == "down" else None)
                continue

        return (lo_sf, hi_sf, best_sf, best_dist, iteration_counter,
                last_int_mol2, last_ren_mol2, False)

    # -------------------------------------------------------------------
    # Phase -1: Coarse log-spaced scan (Direct-connection only)
    # -------------------------------------------------------------------
    # Direct vertex-to-vertex topologies have no linker fragment absorbing
    # half of the geometric gap between two bonded vertices, so the
    # relationship between scaling_factor and the real junction distance
    # can be NON-monotonic. The secant/bisection refinement below assumes
    # local monotonicity, so seed it from a wide, coarse, log-spaced scan
    # instead of trusting a single first probe.
    # -------------------------------------------------------------------
    iteration_counter = 0

    if direct_connection:
        print(f"{YELLOW}Direct-connection topology detected — running a coarse "
              f"scaling-factor scan before local refinement.{RESET}")
        scan_candidates = sorted(set(
            round(float(scaling_factor) * float(mult), 6)
            for mult in np.logspace(-3.0, 1.0, 14)
        ))
        best_scan_sf, best_scan_dist = scaling_factor, float('inf')

        for cand_sf in scan_candidates:
            iteration_counter += 1
            try:
                result = safe_run_iteration(cand_sf, iteration_counter)
            except ClashAcceptable as ca:
                finalize(ca.iteration)
                _, _, ca_failed = _check_and_move_failed(ca.iteration)
                return kept_files, ca.iteration, not ca_failed
            except CoordinateCorruptionError as e:
                emergency_finalize_to_failed(e.last_good_iter, reason=str(e))
                return kept_files, e.last_good_iter, False

            int_mol2, ren_mol2, dist = result[0], result[1], result[2]
            clash_flag = result[7] if len(result) > 7 else False

            if int_mol2:
                kept_files.extend([int_mol2, ren_mol2])

            if dist is not None and not clash_flag:
                obs.add(cand_sf, dist)
                if abs(dist - target_distance) < abs(best_scan_dist - target_distance):
                    best_scan_sf, best_scan_dist = cand_sf, dist
                if abs(dist - target_distance) < tolerance:
                    break

        if best_scan_dist != float('inf'):
            print(f"{GREEN}Coarse scan best: sf={best_scan_sf:.6g} "
                  f"{junction_label} junction={best_scan_dist:.3f} Å{RESET}")
            scaling_factor = best_scan_sf
        else:
            print(f"{ORANGE}Coarse scan found no usable geometry — "
                  f"falling back to the originally requested scaling factor.{RESET}")

    # -----------------------
    # Phase 0: Initial probe
    # -----------------------
    initial_sf         = scaling_factor
    prev_sf, prev_dist = None, None
    lo_sf = hi_sf      = None
    already_converged  = False
    inverted           = False

    iteration_counter += 1
    probe_iteration     = iteration_counter

    try:
        result                      = safe_run_iteration(scaling_factor, probe_iteration)
        int_mol2_0, ren_mol2_0, first_dist = result[0], result[1], result[2]
    
    except ClashAcceptable as ca:
        finalize(ca.iteration)
        _, _, ca_failed = _check_and_move_failed(ca.iteration)
        return kept_files, ca.iteration, not ca_failed
    except CoordinateCorruptionError as e:
        emergency_finalize_to_failed(e.last_good_iter, reason=str(e))
        return kept_files, e.last_good_iter, False

    if int_mol2_0:
        kept_files.extend([int_mol2_0, ren_mol2_0])
        obs.add(scaling_factor, first_dist)

    _update_plateau(first_dist if first_dist is not None else float('inf'))

    if first_dist is not None and first_dist > 0:
        if abs(first_dist - target_distance) < tolerance:
            last_successful_iteration = probe_iteration
            already_converged         = True
        else:
            try:
                (lo_sf, hi_sf, best_sf, best_dist,
                 iteration_counter, _, _,
                 already_converged) = geometric_bracket(
                    scaling_factor, first_dist, iteration_counter
                )
                
            except ClashAcceptable as ca:
                finalize(ca.iteration)
                _, _, ca_failed = _check_and_move_failed(ca.iteration)
                return kept_files, ca.iteration, not ca_failed
            except CoordinateCorruptionError as e:
                emergency_finalize_to_failed(e.last_good_iter, reason=str(e))
                return kept_files, e.last_good_iter, False

            if already_converged:
                last_successful_iteration = iteration_counter
            else:
                prev_sf, prev_dist = scaling_factor, first_dist
                scaling_factor     = best_sf
                inverted           = (obs.monotonicity_sign() == -1)

    # --------------------------
    # Phase 2: Fine convergence 
    # --------------------------
    MAX_OVERSHOTS          = 3
    overshot_count         = 0
    gss_mode               = False
    UNRESPONSIVE_SF_RATIO  = 100.0
    UNRESPONSIVE_DIST_SPAN = tolerance

    if not already_converged:
        for iteration in range(iteration_counter + 1, max_iterations + 1):
            try:
                result = safe_run_iteration(scaling_factor, iteration)
                int_mol2, ren_mol2, min_dist = result[0], result[1], result[2]

            except ClashAcceptable as ca:
                        finalize(ca.iteration)
                        _, _, ca_failed = _check_and_move_failed(ca.iteration)
                        return kept_files, ca.iteration, not ca_failed
            except CoordinateCorruptionError as e:
                        emergency_finalize_to_failed(e.last_good_iter, reason=str(e))
                        return kept_files, e.last_good_iter, False

            clash_dist = result[3]
            clash_flag = result[7] if len(result) > 7 else False
            clash_ok   = (clash_dist is None or clash_dist >= INTERATOMIC_CLASH_ACCEPT)

            dist_for_plateau            = min_dist if min_dist is not None else float('inf')
            plateau_full, window_spread = _update_plateau(dist_for_plateau)

            if plateau_full and window_spread < PLATEAU_TOL and not clash_ok:
                if _best_clash_free["iteration"] is not None:
                    fallback_iter = _best_clash_free["iteration"]
                    fallback_dist = _best_clash_free["junction_dist"]
                    print(
                        f"{ORANGE}Frozen-overlap state: falling back to best clash-free "
                        f"iteration {fallback_iter} (junction={fallback_dist:.3f} Å).{RESET}"
                    )
                    last_successful_iteration = fallback_iter
                else:
                    best_iter = iteration if min_dist is not None else max(iteration - 1, 1)
                    print(f"{RED}Frozen-overlap state: no clash-free iteration found. "
                          f"Accepting iteration {best_iter}.{RESET}")
                    last_successful_iteration = best_iter
                break

            if min_dist is None or clash_flag:
                sign = obs.monotonicity_sign()
                if clash_flag and min_dist is not None:
                    if sign >= 0:
                        lo_sf = scaling_factor
                        scaling_factor = (scaling_factor + hi_sf)/2.0 if hi_sf else scaling_factor*1.3
                    else:
                        hi_sf = scaling_factor
                        scaling_factor = (scaling_factor + lo_sf)/2.0 if lo_sf else scaling_factor/1.3
                else:
                    scaling_factor = (scaling_factor + hi_sf)/2.0 if hi_sf else scaling_factor*1.5
                continue

            if int_mol2:
                kept_files.extend([int_mol2, ren_mol2])

            obs.add(scaling_factor, min_dist)
            diff = abs(min_dist - target_distance)

            if diff < tolerance and clash_ok:
                print(f"{GREEN}Converged at iteration {iteration}. "
                      f"sf={scaling_factor:.6f} junction={min_dist:.3f} Å "
                      f"clash={clash_dist:.3f} Å{RESET}")
                last_successful_iteration = iteration
                break

            if diff < tolerance and not clash_ok:
                print(f"{ORANGE}Junction OK ({min_dist:.3f} Å) but {junction_label} clash at "
                      f"{clash_dist:.3f} Å -- continuing...{RESET}")

            if plateau_full and window_spread < PLATEAU_TOL:
                print(f"{ORANGE}Plateau at iteration {iteration}. "
                      f"sf={scaling_factor:.6f} dist={min_dist:.3f} Å{RESET}")
                last_successful_iteration = iteration
                break

            if (obs.sf_spread_ratio() > UNRESPONSIVE_SF_RATIO and
                    obs.dist_spread() < UNRESPONSIVE_DIST_SPAN):
                print(f"{ORANGE}Unresponsive scaling. Accepting iteration {iteration}.{RESET}")
                last_successful_iteration = iteration
                break

            sign     = obs.monotonicity_sign()
            inverted = (sign == -1)

            # Only tighten a bound from this observation -- never let a
            # single (possibly noisy/locally-inverted) monotonicity read
            # overwrite an already-established bound with a value that
            # collapses or crosses the existing bracket.
            if not inverted:
                if min_dist < target_distance:
                    lo_sf = scaling_factor
                else:
                    if hi_sf is None or scaling_factor < hi_sf:
                        hi_sf = scaling_factor
            else:
                if min_dist < target_distance:
                    if hi_sf is None or scaling_factor < hi_sf:
                        hi_sf = scaling_factor
                else:
                    lo_sf = scaling_factor

            if lo_sf is not None and hi_sf is not None and lo_sf > hi_sf:
                lo_sf, hi_sf = hi_sf, lo_sf

            if lo_sf is not None and hi_sf is not None and abs(hi_sf - lo_sf) < 1e-9:
                print(f"{RED}[DEBUG phase2 iter={iteration}] WARNING: bracket spread "
                      f"collapsed to ~0 (lo_sf={lo_sf:.6g}, hi_sf={hi_sf:.6g}). "
                      f"sign={sign} inverted={inverted} min_dist={min_dist:.3f} "
                      f"target={target_distance}.{RESET}")

            next_sf = None
            if lo_sf is not None and hi_sf is not None:
                if gss_mode:
                    phi     = (5**0.5 - 1)/2
                    next_sf = lo_sf + (1 - phi)*(hi_sf - lo_sf)
                else:
                    secant = obs.predict_sf(target_distance, scaling_factor, prev_sf, prev_dist, min_dist)
                    if secant is not None and lo_sf < secant < hi_sf:
                        next_sf = secant
                        bisect  = (lo_sf + hi_sf)/2.0
                        if abs(secant - bisect) > 0.8*(hi_sf - lo_sf):
                            overshot_count += 1
                            if overshot_count >= MAX_OVERSHOTS:
                                gss_mode = True
                                print(f"  [optimizer] switching to golden-section search at iter {iteration}")                               
                    if next_sf is None:
                        next_sf = (lo_sf + hi_sf) / 2.0; overshot_count = 0
            elif lo_sf is not None:
                factor  = (target_distance / min_dist) if not inverted else (min_dist / target_distance)
                next_sf = scaling_factor * max(min(factor, 3.0), 0.5)
            else:
                factor  = (target_distance / min_dist) if not inverted else (min_dist / target_distance)
                next_sf = scaling_factor * max(min(factor, 3.0), 0.2)

            next_sf = max(next_sf, 1e-3)
            if abs(next_sf - scaling_factor) < 1e-6:
                last_successful_iteration = iteration
                break

            prev_sf, prev_dist = scaling_factor, min_dist
            scaling_factor     = next_sf

        else:
            last_successful_iteration = max_iterations
            print(f"{ORANGE}Max iterations reached. Best: {last_successful_iteration}{RESET}")

    if last_successful_iteration is None:
        last_successful_iteration = iteration_counter

    # Final clash audit
    if last_successful_iteration in _iteration_cache:
        cached           = _iteration_cache[last_successful_iteration]
        final_clash_dist = cached['clash_dist']
        final_clash_ok   = cached['clash_ok']
        if not final_clash_ok:
            if _best_clash_free["iteration"] is not None:
                fallback = _best_clash_free["iteration"]
                print(f"{ORANGE}Switching to best clash-free iteration {fallback} "
                      f"(junction={_best_clash_free['junction_dist']:.3f} Å).{RESET}")
                last_successful_iteration = fallback
            else:
                print(f"{RED}No clash-free iteration. UFF may not resolve this.{RESET}")
    else:
        print(f"{RED}Warning: No cached metrics for final audit of iteration {last_successful_iteration}{RESET}")

    min_d, max_d, failed = _check_and_move_failed(last_successful_iteration)

    if not failed and last_successful_iteration in _iteration_cache:
        cached   = _iteration_cache[last_successful_iteration]
        int_mol2 = cached.get('int_mol2')
        if int_mol2 and os.path.exists(int_mol2):
            if not validate_mol2_coordinates(int_mol2):
                print(f"{RED}Final mol2 has corrupted coordinates. Moving to FAILED.{RESET}")
                failed = True

    if not failed:
        finalize(last_successful_iteration)
    else:
        finalize_without_uff(last_successful_iteration)
        failed_root = os.path.join(os.path.dirname(output_dir), "FAILED")
        os.makedirs(failed_root, exist_ok=True)
        dest = os.path.join(failed_root, os.path.basename(output_dir))
        if os.path.exists(dest):
            shutil.rmtree(dest)
        shutil.move(output_dir, dest)
        print(f"{RED}Topology folder moved to: {dest}{RESET}")

    return kept_files, last_successful_iteration, not failed

#########################################################################################################################################################

def optimized_mol2_file(output_dir, last_successful_iteration, t):
    """
    Finalizes the optimized structure as .mol + .mol2 files.
    If the output folder was moved to FAILED, returns early without raising.
    """
    out_folder = os.path.join(output_dir, "output")

    # ── directory guards ────────────────────────────────────────────────
    if not os.path.exists(output_dir):
        failed_dir = os.path.join(os.path.dirname(output_dir), "FAILED",
                                  os.path.basename(output_dir))
        if os.path.exists(failed_dir):
            print(f"{ORANGE}Topology was moved to FAILED - "
                  f"skipping UFF optimization and finalization.{RESET}")
            return None, None, None, None
        else:
            raise FileNotFoundError(f"Output directory not found: {output_dir}")

    if not os.path.exists(out_folder):
        failed_dir = os.path.join(os.path.dirname(output_dir), "FAILED",
                                  os.path.basename(output_dir))
        if os.path.exists(failed_dir):
            print(f"{ORANGE}Topology was moved to FAILED - "
                  f"skipping UFF optimization and finalization.{RESET}")
            return None, None, None, None
        else:
            os.makedirs(out_folder, exist_ok=True)

    # ── find a non-colliding filename suffix ────────────────────────────
    base_name     = f"{t}_{last_successful_iteration}"
    uff_base_name = f"{t}_{last_successful_iteration}_UFF_optimized"
    counter = 0
    while True:
        suffix = "" if counter == 0 else f"_{counter}"
        candidates = [
            os.path.join(out_folder, f"{base_name}{suffix}.mol"),
            os.path.join(out_folder, f"{base_name}{suffix}.mol2"),        
            os.path.join(out_folder, f"{uff_base_name}{suffix}.mol"),
            os.path.join(out_folder, f"{uff_base_name}{suffix}.mol2"),    
        ]
        if not any(os.path.exists(f) for f in candidates):
            break
        counter += 1

    final_mol      = os.path.join(out_folder, f"{base_name}{suffix}.mol")
    final_mol2     = os.path.join(out_folder, f"{base_name}{suffix}.mol2")        
    final_uff_mol  = os.path.join(out_folder, f"{uff_base_name}{suffix}.mol")
    final_uff_mol2 = os.path.join(out_folder, f"{uff_base_name}{suffix}.mol2")    
    final_uff_pdb = os.path.join(out_folder, f"{uff_base_name}{suffix}.pdb")

    # ── copy base mol + mol2 from output folder ─────────────────────────
    orig_mol  = os.path.join(out_folder, f"{t}_{last_successful_iteration}.mol")
    orig_mol2 = os.path.join(out_folder, f"{t}_{last_successful_iteration}.mol2")  
    if os.path.exists(orig_mol):
        shutil.copy(orig_mol, final_mol)
    if os.path.exists(orig_mol2):
        shutil.copy(orig_mol2, final_mol2)

    # ── locate UFF-optimized mol ─────────────────────────────────────────
    src_uff_mol = os.path.join(out_folder,
                               f"{t}_{last_successful_iteration}_UFF_optimized.mol")
    if not os.path.exists(src_uff_mol):
        failed_dir = os.path.join(os.path.dirname(output_dir), "FAILED",
                                  os.path.basename(output_dir))
        if os.path.exists(failed_dir):
            print(f"{ORANGE}Topology failed quality check and was moved to FAILED - "
                  f"no UFF optimization performed.{RESET}")
            return None, None, None, None
        else:
            raise FileNotFoundError(
                f"UFF-optimized .mol file not found: {src_uff_mol}")

    shutil.copy(src_uff_mol, final_uff_mol)

    # ── convert UFF mol → mol2 ──────
    subprocess.run(
        f"obabel {final_uff_mol} -O {final_uff_mol2}",
        shell=True, check=True, stderr=subprocess.DEVNULL
    )

    # ── convert UFF mol → pdb ──────
    subprocess.run(
        f"obabel {final_uff_mol} -O {final_uff_pdb}",
        shell=True, check=True, stderr=subprocess.DEVNULL
    )

    # ── energy logging ────────────────────────────────────────────────────
    energy_kj = energy_mol_with_uff(src_uff_mol)
    log_path  = os.path.join(out_folder, "energies_log.txt")
    if energy_kj is not None:
        energy_kcal = energy_kj / 4.184
        with open(log_path, "a") as log:
            log.write(f"{os.path.basename(final_uff_mol2)} : "  
                      f"{energy_kcal:.2f} kcal/mol\n")
        print(f"{YELLOW}UFF Energy: {energy_kcal:.2f} kcal/mol")
    else:
        energy_kcal = None
        with open(log_path, "a") as log:
            log.write(f"{os.path.basename(final_uff_mol2)} : "  
                      f"N/A (obenergy failed)\n")
        print(f"{YELLOW}UFF Energy: N/A (obenergy could not compute for this structure size)")

    # ── clean up intermediate copies still in output/ ────────────────────
    for fname in [
        f"{t}_{last_successful_iteration}.mol",
        f"{t}_{last_successful_iteration}.mol2",              
        f"{t}_{last_successful_iteration}_UFF_optimized.mol",
        f"{t}_edgeconnection_{last_successful_iteration}.py",
        f"{t}_faceconnection_{last_successful_iteration}.py",
        f"{t}_hybrid_{last_successful_iteration}.py",
        f"{t}_trigonal_{last_successful_iteration}.py",
        f"{t}_square_{last_successful_iteration}.py",
        f"{t}_pentagonal_{last_successful_iteration}.py",
        f"{t}_hexagonal_{last_successful_iteration}.py",
        f"renamed_by_residues_{last_successful_iteration}.mol2",    
        f"renamed_by_sequences_{last_successful_iteration}.mol2",   
    ]:
        path = os.path.join(out_folder, fname)
        if os.path.exists(path):
            os.remove(path)

    # ── final display ─────────────────────────────────────────────────────
    if energy_kcal is None or energy_kcal == "N/A":
        print(f"{YELLOW}UFF optimization failed - structure too large for UFF optimisation")
        print(f"{RESET}Saved last iteration MOL/MOL2: {final_mol}, {final_mol2}")
        return final_mol, final_mol2, None, None
    else:
        print(f"{YELLOW}\n=== FINAL STRUCTURE (UFF Optimized) ===")
        gg16 = load_building_block_safe(path=final_uff_mol)
        show_stk_mol(gg16)
        print(f"{YELLOW}UFF Energy: {energy_kcal:.2f} kcal/mol")
        print(f"{RESET}Saved last iteration MOL/MOL2:    {final_mol}, {final_mol2}")
        print(f"Saved UFF-optimized MOL/MOL2: {final_uff_mol}, {final_uff_mol2}")
        print(f"Energy logged to: {log_path}")
        return final_mol, final_mol2, final_uff_mol, final_uff_mol2
