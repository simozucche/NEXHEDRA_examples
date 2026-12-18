# -*- coding: utf-8 -*-# -*- coding: utf-8 -*-
# ========= #
# USER DATA #
# ========= #

import os
import re
import sys
import shutil
import itertools
from pathlib import Path
import numpy as np
from rdkit import Chem 
from rdkit.Chem import AllChem as rdkit
from collections import defaultdict
from rdkit.Chem import rdFMCS
from rdkit.Chem import rdDistGeom
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.*')
RDLogger.DisableLog('rdApp.info')
import ipywidgets as widgets
from ipywidgets import Dropdown, VBox, Output
import subprocess
import stk
import requests
import multiprocessing
import json
import networkx as nx
from itertools import combinations, product, chain
from NEXHEDRA.Topologies import Meshes
from NEXHEDRA.html_visualizer import preview_topology
from NEXHEDRA.html_visualizer import preview_topology_with_labels
from NEXHEDRA.essentials import extract_atom_types_from_mol2
from NEXHEDRA.dummy_placer import needs_dummy_placer_atoms
from NEXHEDRA.dummy_placer import add_dummy_placer_atoms 
from NEXHEDRA.dummy_placer import SharedAtomAstatineFactory

######################################################################################################################################################

__author__ = "Simone Zucchelli"
__affiliation__ = "Department of Architecture & Engineering, University of Trieste"
__version__ = "0.1.0"
__build_date__ = "2026-05-14"

_ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')

def _color_supported():
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR") is not None:
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def _visible_len(s):
    return len(_ANSI_RE.sub('', s))


def _terminal_width(default=100, min_width=120):
    try:
        width = shutil.get_terminal_size(fallback=(default, 24)).columns
        return max(width, min_width)
    except Exception:
        return max(default, min_width)


def _center_block(lines, width):
    max_visible = max((_visible_len(l) for l in lines), default=0)
    margin = max((width - max_visible) // 2, 0)
    pad = ' ' * margin
    return [pad + line for line in lines]


def _center_line(line, width):
    visible = _visible_len(line)
    margin = max((width - visible) // 2, 0)
    return ' ' * margin + line


def print_logo():
    if _color_supported():
        CYAN = '\033[38;2;128;255;255m'
        YELLOW = '\033[38;2;255;255;0m'
        YELLOW2 = '\033[38;2;255;255;128m'
        WHITE = '\033[38;2;255;128;0m'
        RED = '\033[38;2;255;0;0m'
        MAGENTA = '\033[38;2;255;0;255m'
        RESET = '\033[0m'
        BOLD = '\033[1m'
    else:

        CYAN = YELLOW = YELLOW2 = WHITE = RED = MAGENTA = RESET = BOLD = ''

    width = _terminal_width()

    icon_lines = [
        f"{CYAN}                              ████████",
        f"{WHITE}                  __________ {CYAN}/  \u25cf  \u25cf  \\",
        f"{WHITE}                 │███████████{CYAN}   \u25cf  \u25cf  {WHITE} █",
        f"{CYAN}                             \\  \u25cf  \u25cf  /",
        f"{RED}                           {YELLOW2}\u25c6 {CYAN} ███████{YELLOW2}   \u25c6",
        f"{RED}                            \\  {YELLOW2}\u25c6 \u25c6 \u25c6  {RED}/",
    ]
    title_lines = [
        f"{MAGENTA}{BOLD} ███╗   ██╗███████╗██╗  ██╗██╗  ██╗███████╗██████╗ ██████╗  █████╗ {CYAN}",
        f"{MAGENTA}{BOLD} ████╗  ██║██╔════╝╚██╗██╔╝██║  ██║██╔════╝██╔══██╗██╔══██╗██╔══██╗ {CYAN}",
        f"{MAGENTA}{BOLD} ██╔██╗ ██║█████╗   ╚███╔╝ ███████║█████╗  ██║  ██║██████╔╝███████║ {CYAN}",
        f"{MAGENTA}{BOLD} ██║╚██╗██║██╔══╝   ██╔██╗ ██╔══██║██╔══╝  ██║  ██║██╔══██╗██╔══██║ {CYAN}",
        f"{MAGENTA}{BOLD} ██║ ╚████║███████╗██╔╝ ██╗██║  ██║███████╗██████╔╝██║  ██║██║  ██║ {CYAN}",
        f"{MAGENTA}{BOLD} ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ {CYAN}",
    ]
    _combined = _center_block(icon_lines + title_lines, width)
    icon_lines, title_lines = _combined[:len(icon_lines)], _combined[len(icon_lines):]

    # ---- Block 3: tagline — a single independent line ----
    tagline = _center_line(f"{YELLOW}\u25c6  Atomistic Polyhedra Forge  \u25c6\n", width)

    # ---- Block 4: author box — rows share one margin, box drawn to fit content ----
    box_inner = [
        __author__,
        __affiliation__,
    ]
    box_w = max(len(l) for l in box_inner) + 4  # 2 spaces padding each side
    rule = '-' * box_w
    box_lines = [rule] + [f"| {l.center(box_w - 4)} |" for l in box_inner] + [rule]
    box_lines = _center_block(box_lines, width)

    # ---- Block 5: version / license prose — independent lines ----
    prose = [
        f"* Nexhedra version {__version__} compiled by {__author__} on {__build_date__}",
        "",
        "Nexhedra is free software: you can redistribute it and/or",
        "modify it under the terms of the GNU Lesser General Public License",
        "as published by the Free Software Foundation, either version 3",
        "of the License, or (at your option) any later version.",
        "",
        "Nexhedra is distributed in the hope that it will be useful,",
        "but WITHOUT ANY WARRANTY; without even the implied warranty of",
        "MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the",
        "GNU Lesser General Public License for more details.",
        "",
        f"Copyright (C) {__build_date__[:4]} {__author__} -- {__affiliation__}\n",
    ]
    prose_lines = [_center_line(l, width) if l else '' for l in prose]

    out = [''] + icon_lines + title_lines + [tagline] + box_lines + [''] + prose_lines + ['']
    print(RESET + ('\n' + RESET).join(out) + RESET)
    
######################################################################################################################################################

def show_stk_mol(stk_mol):
    import py3Dmol
    if multiprocessing.current_process().name != "MainProcess":
        return  # no kernel to render into inside a worker
    try:
        rdkit_mol = stk_mol.to_rdkit_mol()
        data = Chem.MolToMolBlock(rdkit_mol)
    except ValueError as e:
        print(f"Error converting molecule: {e}")
        return

    atom_colors = {
        'C': '0x909090', 'H': '0xFFFFFF', 'O': '0xFF0D0D', 'N': '0x3050F8',
        'S': '0xFFFF30', 'P': '0xFF8000', 'F': '0x50F850', 'Cl': '0x1FF01F',
        'I': '0xA62929', 'At': '0x9932CC', 'Sc': '0xE6E6E6', 'Ti': '0xBFC2C7',
        'V': '0xA6A6AB', 'Cr': '0x8A99C7', 'Mn': '0x9C7AC7', 'Fe': '0xE06633',
        'Co': '0xF090A0', 'Ni': '0x50D050', 'Cu': '0xC88033', 'Zn': '0x7D80B0',
        'Y': '0xCCCCCC', 'Zr': '0xB0B0B0', 'Nb': '0xAAAAAA', 'Mo': '0x8A8AFF',
        'Tc': '0x858585', 'Ru': '0x7D1E75', 'Rh': '0x7DFFFF', 'Pd': '0xC0C0C0',
        'Ag': '0xC0C0C0', 'Cd': '0xFFD98F', 'Pt': '0xD0D0E0', 'Au': '0xFFD123',
        'Hg': '0xB8B8D0', 'B': '0x00FF00', 'Xe': '0xB3E3F5'
    }
    DEFAULT_COLOR = '0xDDDDDD'

    p = py3Dmol.view(data=data, width=600, height=600)
    p.setBackgroundColor('0xeeeeee')
    p.zoomTo()
    p.setStyle({}, {'stick': {'color': DEFAULT_COLOR}})
    for atom, color in atom_colors.items():
        p.setStyle({'elem': atom}, {'stick': {'colorscheme': 'elem', 'color': color}})
    p.show()

######################################################################################################################################################

def get_vertex_type_from_i_count(mol):
    i_count = sum(1 for atom in mol.get_atoms() if atom.__class__.__name__ == "At")
    print(f"Detected {i_count} At atoms.")
    if i_count == 2:   return 'ditopic'
    elif i_count == 3: return 'tritopic'
    elif i_count == 4: return 'tetratopic'
    elif i_count == 5: return 'pentatopic'
    elif i_count == 6: return 'hexatopic'
    elif i_count == 7:   return 'heptatopic'
    elif i_count == 8: return 'octatopic'
    elif i_count == 9: return 'nonatopic'
    elif i_count == 10: return 'decatopic'
    elif i_count == 11: return 'undecatopic'
    elif i_count == 12: return 'dodecatopic'
    else:               return 'unknown'

###############################################################################################################################################################

def ask_yes_no(prompt, default='n'):
    default = default.lower()
    while True:
        answer = input(f"{prompt} (y/N): ").strip().lower()
        if not answer and default in ['y', 'n']:
            answer = default
        if answer in ['y', 'n']:
            return answer == 'y'
        print("Invalid input. Please enter 'y' or 'n'.")

###############################################################################################################################################################

def load_building_block_safe(path, functional_groups=None):
    if functional_groups is None:
        functional_groups = [SharedAtomAstatineFactory()]

    rdkit_mol = Chem.MolFromMolFile(path, sanitize=False, removeHs=False)
    if rdkit_mol is None:
        raise ValueError(f"RDKit could not parse {path}")

    rdkit_mol.UpdatePropertyCache(strict=False)

    fixed_atoms = []
    for atom in rdkit_mol.GetAtoms():
        # Handle hypervalent nitrogen (N+ with 4 bonds)
        if atom.GetAtomicNum() == 7 and atom.GetFormalCharge() == 0:
            try:
                if atom.GetTotalValence() > 3:
                    atom.SetFormalCharge(1)
                    fixed_atoms.append(atom.GetIdx())
            except Exception:
                pass
        
        # Handle hypervalent boron (e.g., B with 4 bonds, as in borohydride)
        if atom.GetAtomicNum() == 5:  # Boron
            try:
                # Allow boron to have valence 4 (common in adducts, BH4-, etc.)
                if atom.GetTotalValence() == 4:
                    # Option 1: Set formal charge to -1 (like BH4-)
                    atom.SetFormalCharge(-1)
                    atom.SetNoImplicit(True)
                    fixed_atoms.append(atom.GetIdx())
            except Exception:
                pass

    # Try sanitization; if it still fails, skip problematic parts
    try:
        Chem.SanitizeMol(rdkit_mol)
    except Chem.AtomValenceException as e:
        print(f"Warning: Valence issue detected: {e}")
        # More aggressive: disable valence checking entirely for problematic atoms
        for atom in rdkit_mol.GetAtoms():
            if atom.GetAtomicNum() in (5,):  # Add other problematic elements if needed
                atom.SetNoImplicit(True)
        # Try again with sanitization but skip valence check
        Chem.SanitizeMol(rdkit_mol, sanitizeOps=Chem.SanitizeFlags.SANITIZE_ALL ^ 
                         Chem.SanitizeFlags.SANITIZE_PROPERTIES)

    return stk.BuildingBlock.init_from_rdkit_mol(
        rdkit_mol,
        functional_groups=functional_groups
    )

###############################################################################################################################################################

def preview_matched_topologies_interactive(matched_topologies, polyhedra_folder, topologies_dict=None, batch_size=10):
    """
    Show matched polyhedral meshes using ipywidgets.Tab, rendered in
    batches of `batch_size` at a time. Rendering all matched topologies
    at once instantiates one py3Dmol WebGL view per topology, which can
    heavily load the system when there are many matches. This paginates
    rendering and lets the user opt in/out of continuing after each batch.
    """
    from ipywidgets import Tab, Output
    from IPython.display import display
    import py3Dmol

    if not matched_topologies:
        print("No topologies to display")
        return

    YELLOW = '\033[38;2;255;255;0m'
    GREEN  = '\033[38;2;0;255;0m'
    RESET  = '\033[0m'

    total     = len(matched_topologies)
    n_batches = (total + batch_size - 1) // batch_size

    for batch_idx in range(n_batches):
        start = batch_idx * batch_size
        end   = min(start + batch_size, total)
        batch = matched_topologies[start:end]

        print(f"{YELLOW}\nRendering topologies {start + 1}-{end} of {total} "
              f"(batch {batch_idx + 1}/{n_batches})...{RESET}")

        outputs = []
        titles  = []
        for idx, (name, user_data) in enumerate(batch, start + 1):
            out = Output()
            with out:
                preview_topology(idx, user_data, polyhedra_folder, topologies_dict=topologies_dict)
            outputs.append(out)
            short_name = name[:20] + "..." if len(name) > 20 else name
            titles.append(f"{idx}. {short_name}")

        tab = Tab(children=outputs)
        for i, title in enumerate(titles):
            tab.set_title(i, title)
        display(tab)

        # drop references to this batch's widgets before deciding on the next
        # one, so py3Dmol/WebGL contexts from earlier batches aren't all kept
        # alive in memory at the same time
        del outputs, tab

        if end < total:
            cont = input(
                f"\n Rendered {end}/{total}. Continue rendering the next "
                f"batch of {min(batch_size, total - end)}? (y/N): "
            ).strip().lower()
            if cont != 'y':
                print(f"Stopped preview rendering at {end}/{total}. "
                      f"(All {total} matched topologies are still available for "
                      f"selection below — this only affects the preview.)")
                break

###############################################################################################################################################################

def _topology_counts(topo_data):
    """
    vertices = sum of all c* group counts
    edges    = l2 count only (ditopic linkers = polyhedron edges)
    faces    = sum of all other l* group counts (l3, l4, l5, l6...)
    """
    max_components = topo_data.get("max_components", {})
    n_vertices = sum(v for k, v in max_components.items() if k.startswith("c"))
    n_edges    = max_components.get("l2", 0)
    n_faces    = sum(v for k, v in max_components.items() if k.startswith("l") and k != "l2")
    return n_vertices, n_edges, n_faces

###############################################################################################################################################################

def strip_astatine_xyz(i_xyz_path, out_path):
    """
    Generate a no-At companion xyz from an At-tagged xyz by simply
    dropping the astatine atom lines. Preserves atom order, so the
    obabel-assigned atom_name sequence downstream matches what the
    assembled (post-coupling) cage will actually contain.
    """
    with open(i_xyz_path) as f:
        lines = f.readlines()

    header, comment, body = lines[0], lines[1], lines[2:]
    kept = [l for l in body if l.split() and l.split()[0].upper() != 'AT']

    with open(out_path, 'w') as f:
        f.write(f"{len(kept)}\n")
        f.write(comment)
        f.writelines(kept)

    return out_path

###############################################################################################################################################################

def xyz_has_astatine(xyz_path):
    """
    Return True if the given xyz file contains at least one astatine (At) atom
    in its coordinate block.
    """
    with open(xyz_path) as f:
        lines = f.readlines()
    if len(lines) < 3:
        return False
    body = lines[2:]
    for l in body:
        parts = l.split()
        if parts and parts[0].upper() == 'AT':
            return True
    return False

###############################################################################################################################################################

def select_astatine_xyz_file(fragment_dir):
    """
    Scan fragment_dir for .xyz files containing at least one astatine (At)
    capping atom, and drive the appropriate selection UX:
      - exactly one match  -> auto-pick on Enter (or let the user override)
      - multiple matches   -> numbered picker
      - zero matches       -> return None so the caller re-prompts for a
                               different directory

    Returns the selected filename (str), or None if no At-capped .xyz
    files exist in this directory.
    """
    YELLOW = '\033[38;2;255;255;0m'
    GREEN  = '\033[38;2;0;255;0m'
    ORANGE = '\033[38;2;255;128;0m'
    RED    = '\033[38;2;255;0;0m'
    RESET  = '\033[0m'

    all_xyz     = [f for f in os.listdir(fragment_dir) if f.endswith('.xyz')]
    i_xyz_files = [f for f in all_xyz if xyz_has_astatine(os.path.join(fragment_dir, f))]

    if not i_xyz_files:
        print(f"{RED}No astatine (At)-capped .xyz files detected in this folder. "
              f"Please choose a different directory.{RESET}")
        return None

    if len(i_xyz_files) == 1:
        only_file = i_xyz_files[0]
        print(f"{GREEN}Found one astatine-capped .xyz file: {only_file}{RESET}")
        choice = input("Press Enter to use it, or type another filename: ").strip()
        if choice == "":
            return only_file
        if not choice.endswith('.xyz'):
            choice += '.xyz'
        if choice in i_xyz_files:
            return choice
        if choice in all_xyz:
            print(f"{ORANGE}'{choice}' has no astatine capping atoms. "
                  f"Using auto-detected file instead: {only_file}{RESET}")
        else:
            print(f"{ORANGE}'{choice}' not found. "
                  f"Using auto-detected file instead: {only_file}{RESET}")
        return only_file

    print(f"{ORANGE}More than one astatine-capped .xyz file detected in this "
          f"folder — pick one:{RESET}")
    for idx, fname in enumerate(i_xyz_files, 1):
        print(f"  {idx}. {fname}")

    while True:
        choice = input("Enter the number or filename of the .xyz file to use: ").strip()
        if not choice:
            print(f"{RED}Please select one of the listed files.{RESET}")
            continue
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(i_xyz_files):
                return i_xyz_files[idx]
            print(f"{RED}Invalid number. Choose between 1 and {len(i_xyz_files)}.{RESET}")
            continue
        if not choice.endswith('.xyz'):
            choice += '.xyz'
        if choice in i_xyz_files:
            return choice
        print(f"{RED}'{choice}' is not one of the listed astatine-capped files. Try again.{RESET}")

####################################################################################################################
# ---- Symmetry / automorphism detection, for de-duplicating rotation-equivalent ratio combos ----
####################################################################################################################

def locate_mesh_json(topo_name, topo_data, polyhedra_folder, custom_polyhedral_folder):
    """Same lookup logic as _topology_json_location, but returns the path instead of a label."""
    candidates = {topo_name}
    t_val = topo_data.get('t')
    if t_val:
        candidates.add(t_val)
    for folder in (custom_polyhedral_folder, polyhedra_folder):
        if folder and os.path.isdir(folder):
            for cand in candidates:
                p = os.path.join(folder, f"{cand}.json")
                if os.path.isfile(p):
                    return p
    return None


def compute_mesh_automorphisms(topo_name, topo_data, polyhedra_folder, custom_polyhedral_folder=None):
    """
    Loads the mesh JSON for this topology and returns the list of graph
    automorphisms of its vertex/edge structure. Each automorphism is a dict:
        {"vertex_perm": {old_v_idx: new_v_idx, ...},
         "edge_perm":   {old_e_idx: new_e_idx, ...}}

    Reads the JSON directly (vertex count + edges only) rather than going
    through mesh_parser / mesh_parser_from_path, since automorphism
    computation needs only graph connectivity — not resolved coordinates,
    constants, faces, or centroid-recentering.
    """
    json_path = locate_mesh_json(topo_name, topo_data, polyhedra_folder, custom_polyhedral_folder)
    if json_path is None:
        return []

    with open(json_path, "r") as f:
        data = json.load(f)

    n = len(data["vertexes"])

    raw_edges = data.get("edges")
    if not raw_edges:
        # Fall back to deriving edges from faces if "edges" isn't populated,
        # same convention calculate_vertex_connections uses elsewhere.
        raw_edges = []
        for face in data.get("faces", []):
            for i in range(len(face)):
                raw_edges.append((face[i], face[(i + 1) % len(face)]))

    edges = sorted({tuple(sorted(e)) for e in raw_edges})
    edge_index = {e: i for i, e in enumerate(edges)}

    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)

    GM = nx.algorithms.isomorphism.GraphMatcher(G, G)
    automorphisms = []
    for vertex_perm in GM.isomorphisms_iter():
        edge_perm = {}
        ok = True
        for i, (a, b) in enumerate(edges):
            mapped = tuple(sorted((vertex_perm[a], vertex_perm[b])))
            j = edge_index.get(mapped)
            if j is None:
                ok = False
                break
            edge_perm[i] = j
        if ok:
            automorphisms.append({"vertex_perm": vertex_perm, "edge_perm": edge_perm})

    return automorphisms


def canonical_combo_key(fragment_index_pairs, index_perm_by_symmetry):
    """
    fragment_index_pairs: [(frag, [idx, idx, ...]), ...] for ONE combo,
    in fixed fragment order (order matters — fragments are chemically
    distinct, only their spatial placement is what symmetry can permute).

    index_perm_by_symmetry: list of {old_idx: new_idx} dicts (already the
    right space — vertex_perm for c*-tags, edge_perm for l*-tags).

    Returns a hashable canonical key: the lexicographically smallest image
    of this combo's index-sets over the whole symmetry group. Two combos
    that are rotation-equivalent produce the same key.
    """
    base = tuple(tuple(sorted(idxs)) for _, idxs in fragment_index_pairs)

    if not index_perm_by_symmetry:
        return base  # no symmetry info -> nothing collapses, key is itself

    best = base
    for perm in index_perm_by_symmetry:
        image = tuple(tuple(sorted(perm[i] for i in idxs)) for _, idxs in fragment_index_pairs)
        if image < best:
            best = image
    return best


def dedupe_rotation_equivalent_combos(combos, automorphisms, tag):
    """
    combos: output of generate_ratio_combinations (list of
        [(frag, [idx,...]), (frag, [idx,...]), ...] per combo).
    automorphisms: output of compute_mesh_automorphisms.
    tag: the c*/l* tag being processed, to pick vertex_perm vs edge_perm.

    Returns a filtered list keeping exactly one representative per
    rotation-equivalence class.
    """
    if not automorphisms:
        return combos

    perm_key = "vertex_perm" if tag.startswith("c") else "edge_perm"
    perms = [a[perm_key] for a in automorphisms]

    seen = {}
    kept = []
    for combo in combos:
        key = canonical_combo_key(combo, perms)
        if key not in seen:
            seen[key] = True
            kept.append(combo)
    return kept

###############################################################################################################################################################    

def user_inputs():
    print_logo()
    
    YELLOW = '\033[38;2;255;255;0m'
    GREEN  = '\033[38;2;0;255;0m'
    ORANGE = '\033[38;2;255;128;0m'
    RED    = '\033[38;2;255;0;0m'
    RESET  = '\033[0m'
    BOLD = '\033[1m'
    
    def get_valid_indices_input(tag, allowed_set, already_used, remaining_count=None, auto_fill=False):
        while True:
            idx_input = input(f"    → Assign this fragment to indices (comma-separated): ").strip()
            if auto_fill and idx_input == "":
                remaining = allowed_set - already_used
                print(f"{GREEN}      [Auto-filled remaining indices: {sorted(remaining)}]")
                return list(remaining)
            try:
                indices = set(map(int, idx_input.split(',')))
            except Exception:
                print(f"{RED}Invalid input. Please enter comma-separated integers.")
                continue
            if not indices.issubset(allowed_set):
                print(f"{RED}Invalid indices. Allowed for this group: {sorted(allowed_set)}")
                continue
            if indices & already_used:
                print(f"{ORANGE}These indices are already used: {sorted(indices & already_used)}. Please choose different ones.")
                continue
            return list(indices)

    c_lists = {n: [] for n in range(2, 13)}   # c_lists[2] .. c_lists[12]
    l_lists = {n: [] for n in range(2, 13)}   # l_lists[2] .. l_lists[12]

    default_dir = os.getcwd()
    print(f"{GREEN}Current and default directory: {default_dir}")

    output_dir = input("Enter the output directory (or press Enter for default directory): ").strip() or default_dir
    os.makedirs(output_dir, exist_ok=True)

    # -----------------------------------------------------------------------
    # Load vertex fragments
    # -----------------------------------------------------------------------
    print(f"{RESET}\n" + "|" + "="*26 + "|")
    print(f"\n      VERTEX SELECTION      \n")
    print("|" + "="*26 + "|" + "\n")   
    fragment_count = 0
    while True:
        fragment_count += 1

        while True:
            fragment_dir = input("Enter a vertex fragment directory (or press Enter for default directory): ").strip() or default_dir
            print(f"{RESET}\n" + "|" + "="*28 + "|")
            print(f"      VERTEX FRAGMENT {fragment_count}      ")
            print("|" + "="*28 + "|"+ "\n")
            
            while not os.path.isdir(fragment_dir):
                print(f"{RED}Error: Directory '{fragment_dir}' does not exist.")
                fragment_dir = input("Please enter a valid directory path (or press Enter for default directory): ").strip() or default_dir
                fragment_count -= 1

            os.chdir(fragment_dir)

            i_xyz = select_astatine_xyz_file(fragment_dir)
            if i_xyz is not None:
                break
            # no At-capped .xyz here -> loop back and ask for another directory

        base_xyz = i_xyz.replace('.xyz', '_noAt.xyz')
        strip_astatine_xyz(i_xyz, base_xyz)

        subprocess.run(f"obabel {base_xyz} -O lig1_{fragment_count}.mol2", shell=True, stderr=subprocess.DEVNULL)
        subprocess.run(f"obabel {i_xyz}   -O lig1_{fragment_count}.mol",  shell=True, stderr=subprocess.DEVNULL)

        if os.path.exists(base_xyz):
            os.remove(base_xyz)

        mol_path  = os.path.join(fragment_dir, f"lig1_{fragment_count}.mol")
        mol2_path = os.path.join(fragment_dir, f"lig1_{fragment_count}.mol2")

        if needs_dummy_placer_atoms(mol_path):
            added = add_dummy_placer_atoms(mol_path, mol_path)
            print(f"{YELLOW}Placer-degenerate fragment detected (shared atom or "
                  f"collinear bonders) — added {added} placement-only Xe dummy "
                  f"atom(s).{RESET}")

        gg = load_building_block_safe(mol_path, functional_groups=[SharedAtomAstatineFactory()])
        show_stk_mol(gg)

        vertex_type = get_vertex_type_from_i_count(gg)
        print(f"{YELLOW}Detected vertex type: {vertex_type}")

        _VERTEX_TYPE_TO_N = {
            'ditopic': 2, 'tritopic': 3, 'tetratopic': 4, 'pentatopic': 5,
            'hexatopic': 6, 'heptatopic': 7, 'octatopic': 8, 'nonatopic': 9,
            'decatopic': 10, 'undecatopic': 11, 'dodecatopic': 12,
        }
        if vertex_type not in _VERTEX_TYPE_TO_N:
            raise ValueError(f"{RED}Unsupported vertex type: {vertex_type}")
        c_lists[_VERTEX_TYPE_TO_N[vertex_type]].append((gg, mol2_path, fragment_dir))

        if not ask_yes_no("Choose another vertex fragment? "):
            break

    # -----------------------------------------------------------------------
    # Load face/edge fragments
    #   -> typing 'None' here switches to DIRECT vertex-to-vertex
    #      Edge-connection mode: vertices bond directly to each other along
    #      the polyhedron edges, no linker (l*) fragment is required.
    # -----------------------------------------------------------------------
    direct_mode = False

    while True:
        fragment_count += 1
        
        print(f"{RESET}\n" + "|" + "="*26 + "|")
        print(f"\n    FACE/EDGE SELECTION    \n")
        print("|" + "="*26 + "|")
        prompt_text = (f"\n1) Enter a face/edge fragment directory "
                       f"\n2) Press Enter for default directory"
                       f"\n3) Type 'None' to skip linkers and use DIRECT vertex-to-vertex edge connections \n")
        raw_input_dir = input(prompt_text).strip()

        if raw_input_dir.lower() == 'none' and not any(l_lists[n] for n in range(2, 13)):
            direct_mode = True
            fragment_count -= 1
            print(f"{YELLOW}\nNo face/edge fragments provided — switching to DIRECT "
                  f"vertex-to-vertex Edge-connection mode (vertices will be bonded "
                  f"directly along the polyhedron edges).{RESET}\n")
            break

        fragment_dir = raw_input_dir or default_dir

        while not os.path.isdir(fragment_dir):
            print(f"{RED}Error: Directory '{fragment_dir}' does not exist.")
            retry = input("Enter a valid directory path, press Enter for current directory, "
                          "or type 'None' for direct vertex-to-vertex mode: ").strip()

            if retry.lower() == 'none' and not any(l_lists[n] for n in range(2, 13)):
                direct_mode = True
                fragment_count -= 1
                print(f"{YELLOW}\nNo face/edge fragments provided — switching to DIRECT "
                      f"vertex-to-vertex Edge-connection mode (vertices will be bonded "
                      f"directly along the polyhedron edges).{RESET}\n")
                break

            fragment_dir = retry or default_dir

        if direct_mode:
            break

        os.chdir(fragment_dir)
        print(f"{GREEN}Changed to directory: {fragment_dir}")

        print(f"{RESET}\n" + "|" + "="*28 + "|")
        print(f"     FACE/EDGE FRAGMENT {fragment_count}     ")
        print("|" + "="*28 + "|" + "\n")

        i_xyz = select_astatine_xyz_file(fragment_dir)
        if i_xyz is None:
            fragment_count -= 1
            continue   # go back and ask for a different fragment directory

        base_xyz = i_xyz.replace('.xyz', '_noAt.xyz')
        strip_astatine_xyz(i_xyz, base_xyz)

        subprocess.run(f"obabel {base_xyz} -O lig2_{fragment_count}.mol2", shell=True, stderr=subprocess.DEVNULL)
        subprocess.run(f"obabel {i_xyz}   -O lig2_{fragment_count}.mol",  shell=True, stderr=subprocess.DEVNULL)

        if os.path.exists(base_xyz):
            os.remove(base_xyz)

        mol_path  = os.path.join(fragment_dir, f"lig2_{fragment_count}.mol")
        mol2_path = os.path.join(fragment_dir, f"lig2_{fragment_count}.mol2")

        if needs_dummy_placer_atoms(mol_path):
            added = add_dummy_placer_atoms(mol_path, mol_path)
            print(f"{YELLOW}Placer-degenerate fragment detected (shared atom or "
                  f"collinear bonders) — added {added} placement-only Xe dummy "
                  f"atom(s).{RESET}")

        gg = load_building_block_safe(mol_path, functional_groups=[SharedAtomAstatineFactory()])
        show_stk_mol(gg)

        face_type = get_vertex_type_from_i_count(gg)
        print(f"{YELLOW}Detected face/edge type: {face_type}")

        if face_type not in _VERTEX_TYPE_TO_N:
            raise ValueError(f"{RED}Unsupported face/edge type: {face_type}")
        l_lists[_VERTEX_TYPE_TO_N[face_type]].append((gg, mol2_path, fragment_dir))

        if not ask_yes_no("Choose another face/edge fragment? "):
            break

    # -----------------------------------------------------------------------
    # Match topologies
    # -----------------------------------------------------------------------
    c_map = {f"c{n}": c_lists[n] for n in range(2, 13)}
    l_map = {f"l{n}": l_lists[n] for n in range(2, 13)}
 
    user_c_keys = [k for k in c_map if c_map[k]]
    user_l_keys = [k for k in l_map if l_map[k]]
 
    script_dir              = os.path.dirname(os.path.abspath(__file__))
    polyhedra_folder        = os.path.join(script_dir, "polyhedral_meshes")
    custom_polyhedral_folder = os.path.join(script_dir, "custom_polyhedral_meshes")
 
    def _topology_json_location(name, topo_data):
        """
        'custom' if a JSON for this topology exists in custom_polyhedral_meshes,
        'regular' if it exists in polyhedral_meshes (custom checked first,
        so a topology present in both is treated as custom), else None.
        Tries both the Meshes dict key (`name`) and the topology's own `t`
        field as the filename stem, since either may be used.
        """
        candidates = {name}
        t_val = topo_data.get('t')
        if t_val:
            candidates.add(t_val)
 
        if os.path.isdir(custom_polyhedral_folder):
            for cand in candidates:
                if os.path.isfile(os.path.join(custom_polyhedral_folder, f"{cand}.json")):
                    return 'custom'
        if os.path.isdir(polyhedra_folder):
            for cand in candidates:
                if os.path.isfile(os.path.join(polyhedra_folder, f"{cand}.json")):
                    return 'regular'
        return None
 
    # ---- report anything with no JSON in either folder, once, up front ----
    _missing_json = [
        name for name, topo_data in Meshes.items()
        if _topology_json_location(name, topo_data) is None
    ]
    if _missing_json:
        print(f"{ORANGE}\nNote: {len(_missing_json)} topology(ies) in Meshes have no matching "
              f"JSON in either 'polyhedral_meshes' or 'custom_polyhedral_meshes' and will be "
              f"skipped:{RESET}")
        for _m in _missing_json:
            print(f"   - {_m} [missing json]")
 
    def build_matched_topologies(custom_only):
        """
        Same matching logic as before (unchanged per-candidate rules),
        restricted to either the regular topologies (custom_only=False,
        JSON found in 'polyhedral_meshes') or the custom ones
        (custom_only=True, JSON found in 'custom_polyhedral_meshes').
        Classification is by JSON file location, not by name/type.
        """
        matched = []
        for name, topo_data in Meshes.items():
            location = _topology_json_location(name, topo_data)
            if location is None:
                continue
            is_custom = (location == 'custom')
            if is_custom != custom_only:
                continue
 
            c_keys = [k for k in c_map if k in topo_data]
            l_keys = [k for k in l_map if k in topo_data]
            if not c_keys:
                continue
 
            if direct_mode:
                if topo_data.get("topology_type") != "Edge-connection":
                    continue
                if str(topo_data.get("t", "")).startswith("Lanternshape"):
                    continue
                if set(c_keys) != set(user_c_keys):
                    continue
                if not all(c_map[k] for k in c_keys):
                    continue
 
                max_components = topo_data.get("max_components", {})
                if any(len(c_map[k]) > max_components.get(k, 0) for k in c_keys):
                    continue
 
                l_keys = []
            else:
                if not l_keys:
                    continue
 
                if set(c_keys) != set(user_c_keys):
                    continue
                if set(l_keys) != set(user_l_keys):
                    continue
 
                if not all(c_map[k] for k in c_keys):
                    continue
                if not all(l_map[k] for k in l_keys):
                    continue
 
                max_components = topo_data.get("max_components", {})
                if any(len(c_map[k]) > max_components.get(k, 0) for k in c_keys):
                    continue
                if any(len(l_map[k]) > max_components.get(k, 0) for k in l_keys):
                    continue
 
            c_key = c_keys[0]
            l_key = l_keys[0] if l_keys else None
 
            resolved_topology_type = "Direct-connection" if direct_mode else topo_data['topology_type']
            norm_topo = resolved_topology_type.replace('-', '').lower()
            if topo_data['t'] in ["Lanternshape_square", "Lanternshape_triangular",
                                   "Lanternshape_pentagonal", "Lanternshape_hexagonal"]:
                poly_module_folder = os.path.join(script_dir, "custom_meshes")
                module_file_path   = os.path.join(poly_module_folder, f"{topo_data['t']}.py")
            else:
                module_file_path = os.path.join(output_dir, name, f"{topo_data['t']}_{norm_topo}.py")
 
            all_vertex_mol2s = []
            all_vertex_dirs  = []
            for k in c_keys:
                for fragment_tuple in c_map[k]:
                    all_vertex_mol2s.append(fragment_tuple[1])
                    all_vertex_dirs.append(fragment_tuple[2])
 
            all_linker_mol2s = []
            all_linker_dirs  = []
            for k in l_keys:
                for fragment_tuple in l_map[k]:
                    all_linker_mol2s.append(fragment_tuple[1])
                    all_linker_dirs.append(fragment_tuple[2])
 
            vertex_infos = []
            for i, (mol2_path, frag_dir) in enumerate(zip(all_vertex_mol2s, all_vertex_dirs)):
                tag        = f"V{i}"
                atom_types = extract_atom_types_from_mol2(mol2_path)
                vertex_infos.append({
                    'tag':        tag,
                    'sequence':   atom_types,
                    'atom_count': len(atom_types),
                    'mol2_path':  mol2_path,
                })
 
            user_data = {
                **{f"c{n}": (c_lists[n] if f"c{n}" in c_keys else None) for n in range(2, 13)},
                **{f"l{n}": (l_lists[n] if f"l{n}" in l_keys else None) for n in range(2, 13)},        
                "t":                    topo_data['t'],
                "topology_type":        resolved_topology_type,
                "exclude_faces":        topo_data.get("exclude_faces"),
                "included_face_sizes":  topo_data.get("included_face_sizes"),
                "output_dir":           os.path.join(output_dir, name),
                "fragment_dir_1":       c_map[c_key][0][2],
                "fragment_dir_2":       (l_map[l_key][0][2] if l_key else c_map[c_key][0][2]),
                "module_file_path":     module_file_path,
                "ligand_mol2_vertexes":    all_vertex_mol2s,
                "ligand_mol2_faces_edges": all_linker_mol2s,
                "vertex_infos":         vertex_infos,
                "html_creation":        topo_data.get("html_creation"),
                "direct_connection":    direct_mode,
                "polyhedra_folder":     custom_polyhedral_folder if is_custom else polyhedra_folder,
            }
 
            matched.append((name, user_data))
 
        return matched
 
    def _total_max_components(name):
        max_components = Meshes.get(name, {}).get("max_components", {})
        return sum(max_components.values())
 
    def _is_custom_polyhedron(name):
        return _topology_json_location(name, Meshes.get(name, {})) == 'custom'
 
    MIN_TOTAL_COMPONENTS = 500
 
    def preview_and_select(matched, folder, label):
        """
        Preview + summarize + let the user pick from `matched`. Typing
        'none' at the selection prompt skips this group entirely (returns
        []) without breaking the rest of the flow.
        """
        if not matched:
            print(f"{ORANGE}No {label} polyhedral meshes matched the uploaded building blocks.{RESET}")
            return []
 
        print(f"{RESET}\n" + "|" + "="*73 + "|")
        print(f"       MATCHED {label.upper()} POLYHEDRAL MESHES & ASSOCIATED FRAMEWORK TOPOLOGIES:     ")
        print("|" + "="*73 + "|")
        preview_matched_topologies_interactive(matched, folder, topologies_dict=Meshes)
 
        print(f"\n" + "|" + "="*44 + "|")
        print(f"      SUMMARY OF MATCHED {label.upper()} MESHES:      ")
        print("|" + "="*44 + "|" + f"{YELLOW}" + "\n")
        for idx, (name, user_data) in enumerate(matched, 1):
            topo_data = Meshes.get(name, {})
            nv, ne, nf = _topology_counts(topo_data)
            dict_pos = list(Meshes.keys()).index(name)  # <-- debug: position in Meshes dict
            print(f"{YELLOW}{idx}. {name} (Topology type: {user_data['topology_type']}) "
                  f"{RESET}| V={nv} E={ne} F={nf} | Meshes-dict idx={dict_pos}")
        print(f"{RESET}")
 
        selection = input(
            f"\nSelect {label} meshes [Enter for all (Enter default > 500 components systems "
            f"filtered out - speed-up logic choice), comma-separated numbers, or 'none' to skip "
            f"{label} meshes]: "
        ).strip()
 
        if selection.lower() == 'none':
            print(f"{YELLOW}Skipping {label} mesh selection.{RESET}")
            return []
 
        if not selection:
            selected = [
                (name, user_data) for name, user_data in matched
                if _total_max_components(name) <= MIN_TOTAL_COMPONENTS
            ]
            n_dropped = len(matched) - len(selected)
            if n_dropped:
                print(f"\n{ORANGE}Filtered out {n_dropped} topology(ies) with combined "
                      f"c*+l* max_components higher than {MIN_TOTAL_COMPONENTS}.{RESET}")
        else:
            try:
                selected_indices = [int(i) - 1 for i in selection.split(',')]
                selected = [matched[i] for i in selected_indices if 0 <= i < len(matched)]
            except ValueError:
                print(f"{ORANGE}Invalid input. Selecting all.")
                selected = [
                    (name, user_data) for name, user_data in matched
                    if _total_max_components(name) <= MIN_TOTAL_COMPONENTS
                ]
 
        return [(name, user_data) for name, user_data in selected]
 
    # ---- Stage 1: regular topologies (polyhedral_meshes) -------------------
    matched_regular  = build_matched_topologies(custom_only=False)
    selected_regular = preview_and_select(matched_regular, polyhedra_folder, "regular")
 
    # ---- Stage 2: custom topologies (custom_polyhedral_meshes), opt-in ------
    custom_choice = input(
        "\nSearch for matches among CUSTOM polyhedral meshes? "
        "Press Enter to check, or type 'none' to skip: "
    ).strip()
 
    selected_custom = []
    if custom_choice.lower() != 'none':
        matched_custom  = build_matched_topologies(custom_only=True)
        selected_custom = preview_and_select(matched_custom, custom_polyhedral_folder, "custom")
    else:
        print(f"{YELLOW}Skipping custom polyhedral meshes search.{RESET}")
 
    selected_data = selected_regular + selected_custom
    print(f"\n{BOLD}Total selected meshes: {len(selected_data)}{RESET}")

    # -----------------------------------------------------------------------
    # Fragment → index assignment
    # -----------------------------------------------------------------------
    def parse_ratio_or_indices(user_text):
        s = user_text.strip()
        if s.startswith("{") and s.endswith("}"):
            inner = s[1:-1].strip()
            if inner == "":
                raise ValueError("Empty ratio.")
            return "ratio", int(inner)
        if s == "":
            raise ValueError("Empty input.")
        idxs = set(map(int, s.split(",")))
        return "indices", idxs

    def generate_ratio_combinations(frag_list, remaining_available, ratio_requests):
        counts       = [cnt for _, cnt in ratio_requests]
        total_needed = sum(counts)
        all_indices  = sorted(remaining_available)
        if total_needed > len(all_indices):
            raise ValueError("Requested ratio counts exceed available indices.")
    
        raw_combos = []
    
        def backtrack(i, remaining, acc):
            if i == len(counts):
                raw_combos.append(list(acc)); return
            for comb in combinations(remaining, counts[i]):
                rem = [x for x in remaining if x not in comb]
                backtrack(i + 1, rem, acc + [comb])
    
        backtrack(0, all_indices, [])
    
        results = []
        for partition in raw_combos:
            mapping = [
                (frag_list[frag_idx], list(sorted(idx_set)))
                for (frag_idx, _), idx_set in zip(ratio_requests, partition)
            ]
            results.append(mapping)
        return results

    expanded_results = []

    for idx, (topo_name, user_data) in enumerate(selected_data, 1):
        os.makedirs(user_data["output_dir"], exist_ok=True)

        all_tag_lists = [
            user_data[tag]
            for tag in ["c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12", "l2", "l3", "l4", "l5", "l6", "l7", "l8", "l9", "l10", "l11", "l12"]
            if user_data.get(tag)
        ]
        needs_selection = any(len(lst) > 1 for lst in all_tag_lists)

        if needs_selection:
            print(f"{YELLOW}\nPreview of chosen mesh:{RESET}")
            preview_topology_with_labels(idx, user_data, polyhedra_folder, topologies_dict=Meshes)
            print(f"\n=== Assign fragments to indices for mesh: "
                  f"{YELLOW}{topo_name} ({user_data['topology_type']} topology) ==={RESET}")
        else:
            print(f"{RESET}\nPolyhedral Mesh {YELLOW}{topo_name} ({user_data['topology_type']} topology):{RESET}"
                  f" one fragment uploaded per topicity type, "
                  f"auto-assigning all indices available.")

        allowed = Meshes[topo_name].get("allowed_indices", {})

        vertex_indices_map        = {}
        linker_indices_map        = {}
        vertex_fragment_index_map = {}
        linker_fragment_index_map = {}
        used_indices              = set()

        def handle_group(tag, frag_list):
            if not frag_list:
                return [], []
        
            allowed_idxs = set(allowed.get(tag, []))
            
            if needs_selection:
                print(f"{GREEN}\n  - {tag} group: {len(frag_list)} fragment(s) selected{RESET}")
                print(f"    Total allowed indices for this group: {len(allowed_idxs)}")
                print(f"    Allowed indices: {sorted(allowed_idxs)}\n")
        
            group_indices          = []
            fragment_index_tuples  = []
        
            if len(frag_list) == 1:
                remaining = allowed_idxs - used_indices
                if needs_selection:
                    print(f"{GREEN}    Remaining indices available: {len(remaining)} -> {sorted(remaining)}{RESET}")
                indices = list(sorted(remaining))
                if needs_selection:
                    print(f"      [Auto-assigned all remaining indices: {indices}]")
                used_indices.update(indices)
                fragment_index_tuples.append((frag_list[0], indices))
                group_indices.extend(indices)
                return group_indices, fragment_index_tuples
        
            ratio_requests, fixed_assignments = [], []
            ratio_total = 0
        
            for i, frag in enumerate(frag_list):
                _, mol2_path, _ = frag                          # ← was pdb_path
                print(f"    Fragment {i+1}: {os.path.basename(mol2_path)}")
                auto_fill = (i == len(frag_list) - 1)
        
                while True:
                    remaining = allowed_idxs - used_indices
                    print(f"{GREEN}      Remaining indices available: {len(remaining)} -> {sorted(remaining)}{RESET}")
                    raw = input(
                        f"      → Assign indices or ratio (comma-separated or {{n}}) "
                        f"[auto-fill last with Enter if desired]: "
                    ).strip()
        
                    if auto_fill and raw == "":
                        if ratio_requests:
                            remaining_ratio = max(len(remaining) - ratio_total, 0)
                            print(f"        [Auto-filled remaining ratio: {{{remaining_ratio}}}]")
                            ratio_requests.append((i, remaining_ratio))
                            ratio_total += remaining_ratio
                        else:
                            indices = list(sorted(remaining))
                            print(f"        [Auto-filled remaining indices: {indices}]")
                            fixed_assignments.append((frag, indices))
                            used_indices.update(indices)
                        break
        
                    try:
                        mode, value = parse_ratio_or_indices(raw)
                    except Exception:
                        print("        Invalid input. Enter comma-separated integers or {count}.")
                        continue
        
                    if mode == "indices":
                        if not value.issubset(remaining):
                            print(f"{RED}        Invalid or already-used indices. Allowed remaining: {sorted(remaining)}{RESET}")
                            continue
                        indices = list(sorted(value))
                        fixed_assignments.append((frag, indices))
                        used_indices.update(indices)
                        break
                    else:
                        if value < 0:
                            print("        Ratio must be non-negative.")
                            continue
                        ratio_requests.append((i, value))
                        ratio_total += value
                        break
        
            if ratio_requests:
                remaining_available = allowed_idxs - used_indices
                if ratio_total > len(remaining_available):
                    raise ValueError(f"{RED}Requested ratio counts exceed available indices.{RESET}")
                combos = generate_ratio_combinations(frag_list, remaining_available, ratio_requests)
            
                automorphisms = compute_mesh_automorphisms(
                    topo_name, Meshes[topo_name], polyhedra_folder, custom_polyhedral_folder
                )
                n_before = len(combos)
                combos = dedupe_rotation_equivalent_combos(combos, automorphisms, tag)
                if len(combos) < n_before:
                    print(f"{YELLOW}      [Filtered {n_before - len(combos)} rotation-equivalent "
                          f"combination(s) — {len(combos)} unique arrangement(s) remain]{RESET}")
            
                print(f"{YELLOW}      [Generated {len(combos)} combination(s) for ratios]{RESET}")
                final = []
                for combo in combos:
                    merged        = combo + fixed_assignments
                    merged_sorted = [(f, sorted(idxs)) for f, idxs in merged]
                    final.append(merged_sorted)
                return allowed_idxs, final
            else:
                for frag, idxs in fixed_assignments:
                    group_indices.extend(idxs)
                    fragment_index_tuples.append((frag, idxs))
                return group_indices, fragment_index_tuples

        for tag in ["c2", "c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12"]:
            gi, fi = handle_group(tag, user_data[tag])
            vertex_indices_map[tag]        = gi
            vertex_fragment_index_map[tag] = fi

        for tag in ["l2", "l3", "l4", "l5", "l6", "l7", "l8", "l9", "l10", "l11", "l12"]:
            gi, fi = handle_group(tag, user_data[tag])
            linker_indices_map[tag]        = gi
            linker_fragment_index_map[tag] = fi

        user_data["vertex_indices_map"]        = vertex_indices_map
        user_data["linker_indices_map"]        = linker_indices_map
        user_data["fragment_map"] = {
            "vertex_indices_map": vertex_indices_map,
            "linker_indices_map": linker_indices_map,
        }
        user_data["vertex_fragment_index_map"] = vertex_fragment_index_map
        user_data["linker_fragment_index_map"] = linker_fragment_index_map

        def expand_combos(base_data):
            import copy, itertools
            combo_groups = []
            for grp_map_name in ["vertex_fragment_index_map", "linker_fragment_index_map"]:
                for tag, val in base_data[grp_map_name].items():
                    if isinstance(val, list) and val and isinstance(val[0], list):
                        combo_groups.append((grp_map_name, tag, val))
            if not combo_groups:
                expanded_results.append(base_data); return
            keys = [g[2] for g in combo_groups]
            for combo_choice in itertools.product(*keys):
                clone = copy.deepcopy(base_data)
                for (grp_map_name, tag, _), chosen in zip(combo_groups, combo_choice):
                    clone[grp_map_name][tag] = chosen
                expanded_results.append(clone)

        expand_combos(user_data)

    return expanded_results
