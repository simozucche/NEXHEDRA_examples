# -*- coding: utf-8 -*-
# ========== #
# ESSENTIALS #
# ========== #

import numpy as np

######################################################################################################################################################
# mol2 HELPER

def format_mol2_atom_line(parts):
    """
    Reconstruct a mol2 @<TRIPOS>ATOM line from a list of whitespace-split fields.
    Fields beyond index 8 are preserved verbatim.
    """
    atom_id    = parts[0]
    atom_name  = parts[1]
    x          = float(parts[2])
    y          = float(parts[3])
    z          = float(parts[4])
    atom_type  = parts[5] if len(parts) > 5 else 'Du'
    subst_id   = parts[6] if len(parts) > 6 else '1'
    subst_name = parts[7] if len(parts) > 7 else 'LIG'
    charge     = parts[8] if len(parts) > 8 else '0.0000'
    extra      = ('  ' + '  '.join(parts[9:])) if len(parts) > 9 else ''
    return (
        f"  {atom_id:<6}  {atom_name:<8}  {x:12.4f}  {y:12.4f}  {z:12.4f}"
        f"  {atom_type:<8}  {subst_id:<4}  {subst_name:<8}  {charge}{extra}"
    )

######################################################################################################################################################

def count_atoms_in_mol2(mol2_file):
    """
    Count entries in @<TRIPOS>ATOM section.
    """
    count   = 0
    in_atom = False
    with open(mol2_file, 'r') as f:
        for line in f:
            stripped = line.strip()
            if stripped == '@<TRIPOS>ATOM':
                in_atom = True;  continue
            if stripped.startswith('@<TRIPOS>') and in_atom:
                break
            if in_atom and stripped:
                count += 1
    return count

######################################################################################################################################################

def extract_atom_types_from_mol2(mol2_file):
    """
    Return ordered list of atom *names* (field 1) from @<TRIPOS>ATOM.
    """
    names   = []
    in_atom = False
    with open(mol2_file, 'r') as f:
        for line in f:
            stripped = line.strip()
            if stripped == '@<TRIPOS>ATOM':
                in_atom = True;  continue
            if stripped.startswith('@<TRIPOS>') and in_atom:
                break
            if in_atom and stripped:
                parts = stripped.split()
                if len(parts) >= 2:
                    names.append(parts[1])
    return names

######################################################################################################################################################

category_residue_prefixes = {
    "c2": "ZA", "c3": "ZB", "c4": "ZC", "c5": "ZD", "c6": "ZE", "c7": "ZF", "c8": "ZG", "c9": "ZH", "c10": "ZI", "c11": "ZJ", "c12": "ZK",
    "l2": "LI", "l3": "LJ", "l4": "LK", "l5": "LL", "l6": "LM", "l7": "LN", "l8": "LO", "l9": "LP", "l10": "LQ", "l11": "LR", "l12": "LS",
}


def tag_mol2_residues_from_categories(mol2_path, atom_categories, category_prefixes, output_path):
    """
    Assign subst_name directly from (category, instance_id) pairs derived
    from STK's own atom bookkeeping (see build_cage_factory.build()).

    atom_categories[i] must be (category, instance_id) for the atom at
    0-based STK index i, or None if unavailable. STK index i is assumed
    to map 1:1 to mol2 atom_id (i + 1), which holds for a straight
    `obabel in.mol -O out.mol2` conversion with no atom reordering.

    category_prefixes: dict mapping category ("c5", "c6", "l2", ...) to a
    fixed residue-name prefix. Vertex categories MUST map to a prefix
    starting with 'Z' (V = vanadium) ; linker categories MUST map to a prefix starting
    with 'L' -- both compute_min_interatomic_clash and
    compute_residue_distances filter residues by that leading letter.
    """
    lines    = open(mol2_path).readlines()
    modified = list(lines)
    in_atom  = False

    residue_number_of = {}   # (category, instance_id) -> assigned number
    next_number        = {}  # category -> next free number (unbounded)

    n_atoms_seen = 0
    n_untagged   = 0

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped == '@<TRIPOS>ATOM':
            in_atom = True;  continue
        if stripped.startswith('@<TRIPOS>') and in_atom:
            in_atom = False; continue
        if not in_atom or not stripped:
            continue

        parts = stripped.split()
        if len(parts) < 8:
            continue

        n_atoms_seen += 1
        atom_id = int(parts[0])                      # 1-indexed in mol2
        cat_info = (atom_categories[atom_id - 1]
                    if 0 <= atom_id - 1 < len(atom_categories) else None)
        if cat_info is None:
            n_untagged += 1
            continue

        category, instance_id = cat_info
        key = (category, instance_id)
        if key not in residue_number_of:
            n = next_number.get(category, 1)
            residue_number_of[key] = n
            next_number[category]  = n + 1

        prefix = category_prefixes.get(category)
        if prefix is None:
            raise KeyError(
                f"tag_mol2_residues_from_categories: no residue prefix "
                f"configured for category '{category}'. Add it to "
                f"category_residue_prefixes."
            )

        parts[7] = f"{prefix}{residue_number_of[key]}"
        modified[i] = format_mol2_atom_line(parts) + '\n'

    if n_untagged:
        print(f"[WARNING] tag_mol2_residues_from_categories: {n_untagged}/"
              f"{n_atoms_seen} atoms had no STK category (mol2 atom count "
              f"vs. STK atom count mismatch -- check the mol->mol2 "
              f"conversion isn't reordering/dropping atoms).")

    with open(output_path, 'w') as fh:
        fh.writelines(modified)

######################################################################################################################################################

def rename_residues_by_input_sequences(mol2_file, vertex_sequences, vertex_tags, linker_tag):
    """
    Slide a window matching each vertex atom-name sequence over @<TRIPOS>ATOM;
    assign the matching vertex tag as subst_name, linker_tag for everything else.
    needed for custom_meshes only.
    """
    lines = open(mol2_file).readlines()

    in_atom           = False
    atom_line_indices = []
    atom_name_seq     = []

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped == '@<TRIPOS>ATOM':
            in_atom = True;  continue
        if stripped.startswith('@<TRIPOS>') and in_atom:
            in_atom = False; continue
        if in_atom and stripped:
            parts = stripped.split()
            atom_line_indices.append(i)
            atom_name_seq.append(parts[1] if len(parts) >= 2 else '')

    n = len(atom_name_seq)
    claimed = [False] * n
    index_to_tag = {}

    # longest sequences first so a short/generic pattern can't steal atoms
    # out from under a longer, more specific match
    ordering = sorted(range(len(vertex_sequences)), key=lambda k: -len(vertex_sequences[k]))

    per_tag_tagged = {tag: 0 for tag in vertex_tags}

    for k in ordering:
        seq, tag = vertex_sequences[k], vertex_tags[k]
        L = len(seq)
        if L == 0:
            continue
        pos = 0
        while pos <= n - L:
            if any(claimed[pos:pos + L]):
                pos += 1
                continue
            if atom_name_seq[pos:pos + L] == seq:
                for off in range(L):
                    idx = pos + off
                    claimed[idx] = True
                    index_to_tag[atom_line_indices[idx]] = tag
                per_tag_tagged[tag] += L
                pos += L        # jump past the match, no overlapping re-match
            else:
                pos += 1

    for tag, count in per_tag_tagged.items():
        if count == 0:
            print(f"[WARNING] rename_residues_by_input_sequences: no atoms "
                  f"matched for fragment tag '{tag}' -- check that its "
                  f"reference sequence actually appears verbatim (and "
                  f"unfragmented) in the assembled cage.")

    modified = list(lines)
    for line_idx in atom_line_indices:
        parts = lines[line_idx].strip().split()
        if len(parts) < 8:
            continue
        parts[7] = index_to_tag.get(line_idx, linker_tag)
        modified[line_idx] = format_mol2_atom_line(parts) + '\n'

    return ''.join(modified)

######################################################################################################################################################

def rename_residues(mol2_file, vertex_infos, counter_2, output_path="renamed_output.mol2"):
    """
    Map subst_names (V0 / V1 / SE2 ...) to Z*/L* residue prefixes in mol2 format.
    needed for custom_meshes only.
    """
    ALL_Z_PREFIXES = ["ZA","ZB","ZC","ZD","ZE","ZF","ZG","ZH","ZI","ZJ","ZK"]

    if len(vertex_infos) > len(ALL_Z_PREFIXES):
        raise ValueError(
            f"rename_residues: {len(vertex_infos)} distinct vertex fragment "
            f"types requested but only {len(ALL_Z_PREFIXES)} Z-prefixes are "
            f"defined. Add more entries to ALL_Z_PREFIXES."
        )

    vertex_state = {
        vi['tag']: {
            'prefix':         ALL_Z_PREFIXES[i],   # fixed forever, never shared
            'residue_number': 1,
            'atom_counter':   0,
        }
        for i, vi in enumerate(vertex_infos)
    }

    L_PREFIX = "LI"   # single fixed linker prefix, unbounded residue counter
    l_residue_num  = 1
    l_atom_counter = 0

    lines   = open(mol2_file).readlines()
    updated = []
    in_atom = False

    for line in lines:
        stripped = line.strip()
        if stripped == '@<TRIPOS>ATOM':
            in_atom = True;  updated.append(line); continue
        if stripped.startswith('@<TRIPOS>') and in_atom:
            in_atom = False; updated.append(line); continue
        if not in_atom or not stripped:
            updated.append(line); continue

        parts = stripped.split()
        if len(parts) < 8:
            updated.append(line); continue

        subst_name = parts[7]

        if subst_name == 'SE2':                           # linker
            parts[7] = f"{L_PREFIX}{l_residue_num}"
            updated.append(format_mol2_atom_line(parts) + '\n')
            l_atom_counter += 1
            if l_atom_counter >= counter_2:
                l_atom_counter = 0
                l_residue_num += 1        # unbounded -- no wraparound

        elif subst_name in vertex_state:                  # vertex
            st       = vertex_state[subst_name]
            parts[7] = f"{st['prefix']}{st['residue_number']}"
            updated.append(format_mol2_atom_line(parts) + '\n')
            st['atom_counter'] += 1
            vi_count = next(v['atom_count'] for v in vertex_infos if v['tag'] == subst_name)
            if st['atom_counter'] >= vi_count:
                st['atom_counter']    = 0
                st['residue_number'] += 1   # unbounded -- no cross-tag spillover
        else:
            updated.append(line)

    with open(output_path, 'w') as fh:
        fh.writelines(updated)

######################################################################################################################################################

def get_all_residues_with_atoms(mol2_file, exclude_atom_types=None):
    """
    Parse @<TRIPOS>ATOM → {subst_name: {atom_name+id: np.array([x,y,z])}}.

    exclude_atom_types : optional set of SYBYL atom-type strings (element
        part only, e.g. {"Xe"}) whose atoms are left out entirely -- used
        to hide placement-only dummy atoms from geometric analysis
        (clash detection, junction distance, spherical push) while they
        remain physically present in the mol2 file for STK's placement.
    """
    exclude_atom_types = exclude_atom_types or set()
    all_residues_positions = {}
    in_atom = False

    with open(mol2_file, 'r') as f:
        for line in f:
            stripped = line.strip()
            if stripped == '@<TRIPOS>ATOM':
                in_atom = True;  continue
            if stripped.startswith('@<TRIPOS>') and in_atom:
                in_atom = False; continue
            if not in_atom or not stripped:
                continue

            parts = stripped.split()
            if len(parts) < 8:
                continue

            atom_element = parts[5].split('.')[0]
            if atom_element in exclude_atom_types:
                continue

            atom_id    = int(parts[0])
            atom_name  = parts[1]
            x, y, z   = float(parts[2]), float(parts[3]), float(parts[4])
            subst_name = parts[7]

            if subst_name not in all_residues_positions:
                all_residues_positions[subst_name] = {}
            all_residues_positions[subst_name][f"{atom_name}{atom_id}"] = np.array([x, y, z])

    return all_residues_positions

######################################################################################################################################################

def parse_mol2_connectivity_with_sorted_atoms(mol2_file, exclude_atom_types=None):
    """
    Build a formatted connectivity dict from @<TRIPOS>ATOM + @<TRIPOS>BOND.

    exclude_atom_types : optional set of SYBYL atom-type strings, e.g.
        {"Xe"}. Atoms of these types -- and any bond touching them -- are
        excluded, so a dummy placement atom can never be misidentified as
        a cross-residue "linking atom".
    """
    exclude_atom_types = exclude_atom_types or set()
    atom_names    = {}
    atom_residues = {}
    connectivity  = {}
    excluded_ids  = set()

    in_atom = in_bond = False

    with open(mol2_file, 'r') as f:
        for line in f:
            stripped = line.strip()
            if stripped == '@<TRIPOS>ATOM':
                in_atom, in_bond = True,  False; continue
            if stripped == '@<TRIPOS>BOND':
                in_bond, in_atom = True,  False; continue
            if stripped.startswith('@<TRIPOS>'):
                in_atom = in_bond = False;        continue

            if in_atom and stripped:
                p = stripped.split()
                if len(p) >= 8:
                    aid = int(p[0])
                    atom_element = p[5].split('.')[0]
                    if atom_element in exclude_atom_types:
                        excluded_ids.add(aid)
                        continue
                    atom_names[aid]    = p[1]
                    atom_residues[aid] = p[7]

            if in_bond and stripped:
                p = stripped.split()
                if len(p) >= 3:
                    a1, a2 = int(p[1]), int(p[2])
                    if a1 in excluded_ids or a2 in excluded_ids:
                        continue
                    connectivity.setdefault(a1, set()).add(a2)
                    connectivity.setdefault(a2, set()).add(a1)

    formatted_connectivity = {}
    for atom_id in sorted(connectivity.keys()):
        aname = atom_names.get(atom_id,    "Unknown")
        res   = atom_residues.get(atom_id, "Unknown")
        label = f"Atom {atom_id}[{aname}, {res}]"
        formatted_connectivity[label] = {
            cid: {
                "Atom Type": atom_names.get(cid,    "Unknown"),
                "Residue":   atom_residues.get(cid, "Unknown"),
            }
            for cid in sorted(connectivity[atom_id])
        }

    return formatted_connectivity, atom_names, atom_residues

######################################################################################################################################################

def extract_residue_connections(formatted_connectivity):
    residue_connections = {}

    # Iterate over the atom connectivity data
    for atom, connections in formatted_connectivity.items():
        # Parse the current atom's details
        atom_details = atom.split('[')
        atom_index = atom_details[0].replace("Atom ", "").strip()
        atom_type, residue_info = atom_details[1].split(', ')
        residue_name = residue_info.strip(']')
        
        # Ensure the residue is in the result dictionary
        if residue_name not in residue_connections:
            residue_connections[residue_name] = {
                'linked_atoms': [],  # Atoms of this residue linking to others
                'external_atoms': []  # Atoms in other residues linked to this residue
            }
        
        # Check each connection
        for conn_idx, conn_formatted_connectivity in connections.items():
            connected_residue = conn_formatted_connectivity['Residue']
            connected_atom_type = conn_formatted_connectivity['Atom Type']
            
            # If the connection is to a different residue, record it
            if connected_residue != residue_name:
                # Add current atom in format like 'N9'
                residue_connections[residue_name]['linked_atoms'].append(f"{atom_type}{atom_index}")
                # Add external atom in format like 'C46'
                residue_connections[residue_name]['external_atoms'].append(f"{connected_atom_type}{conn_idx}")
    
    # Convert to the desired format
    final_structure = {}
    for residue, formatted_connectivity in residue_connections.items():
        final_structure[f"Residue: {residue}"] = [
            formatted_connectivity['linked_atoms'],
            formatted_connectivity['external_atoms']
        ]
    
    return final_structure

######################################################################################################################################################

def compute_residue_distances(residue_connectivity, all_residues_positions, iteration=None, verbose=True):
    distances            = {}
    total_distance       = 0
    num_distances        = 0
    overall_min_distance = float('inf')
    overall_max_distance = float('-inf')
    skipped_pairs        = 0
    total_pairs          = 0
    seen_pairs           = set()   # canonical (atom1, atom2) pairs already counted

    for residue, atom_groups in residue_connectivity.items():
        if not residue.startswith("Residue: Z"):
            continue
        residue_name      = residue.split(": ")[-1]
        residue_distances = []

        for atom1, atom2 in zip(atom_groups[0], atom_groups[1]):
            # Every genuine cross-residue bond appears twice in
            # residue_connectivity -- once from each residue's own
            # perspective (A's entry lists B as external, and B's entry
            # lists A as external). In linker-mediated (Z<->L) topologies
            # this is invisible here because only "Residue: Z" entries
            # ever get iterated (the L-side entry is filtered out above),
            # so each bond is naturally counted once. But in
            # Direct-connection topologies EVERY residue is "Residue:
            # Z...", so both ends of every Z<->Z bond get processed here,
            # silently doubling total_pairs/skipped_pairs and every entry
            # under `distances`. Canonicalizing by sorted atom-label pair
            # fixes this without touching linker-mediated behaviour at all.
            pair_key = tuple(sorted((atom1, atom2)))
            if pair_key in seen_pairs:
                continue
            seen_pairs.add(pair_key)

            total_pairs += 1
            found_atom1, found_atom2 = None, None
            for residue_data in all_residues_positions.values():
                if atom1 in residue_data:
                    found_atom1 = residue_data[atom1]
                if atom2 in residue_data:
                    found_atom2 = residue_data[atom2]
                if found_atom1 is not None and found_atom2 is not None:
                    break

            if found_atom1 is None or found_atom2 is None:
                missing = atom1 if found_atom1 is None else atom2
                print(f"[WARNING] iter {iteration}: atom '{missing}' not found â "
                      f"junction pair {atom1}â{atom2} skipped")
                skipped_pairs += 1
                continue

            distance = np.linalg.norm(np.array(found_atom1) - np.array(found_atom2))
            residue_distances.append((atom1, atom2, distance))
            total_distance   += distance
            num_distances    += 1
            overall_min_distance = min(overall_min_distance, distance)
            overall_max_distance = max(overall_max_distance, distance)

        if residue_distances:
            distances[residue] = {
                'pairs':            residue_distances,
                'average_distance': np.mean([d for _, _, d in residue_distances]),
                'min_distance':     np.min( [d for _, _, d in residue_distances]),
                'max_distance':     np.max( [d for _, _, d in residue_distances]),
            }

    if num_distances > 0:
        overall_avg_distance = total_distance / num_distances
        if verbose:
            colors   = [196,202,208,214,220,226,46,47,48,49,50,51,21,27,33,39,45,51,226,227,228,229,230,231]
            color    = colors[iteration % len(colors)] if iteration is not None else 231
            iter_str = f"[iter {iteration}] " if iteration is not None else ""
            #print(f"\033[38;5;{color}m{iter_str}"
                  #f"Min: {overall_min_distance:.3f} | Max: {overall_max_distance:.3f} | "
                  #f"Skipped: {skipped_pairs}/{total_pairs}\033[0m")
    else:
        overall_avg_distance = None
        overall_min_distance = None
        overall_max_distance = None

    if total_pairs > 0 and skipped_pairs > 0:
        frac = skipped_pairs / total_pairs
        #print(f"[WARNING] iter {iteration}: {skipped_pairs}/{total_pairs} "
              #f"junction pairs skipped ({frac:.0%}) â distances may be unreliable")

    return distances, overall_avg_distance, overall_min_distance, overall_max_distance, skipped_pairs, total_pairs

######################################################################################################################################################

def compute_min_interatomic_clash(all_residues_positions, clash_threshold=1.5, direct_connection=False):
    """
    Compute the minimum cross-residue interatomic distance used for steric
    clash detection.

    - Normal (linker-mediated) topologies: only L*<->Z* cross-family pairs
      matter (same-family pairs, L*-L* or Z*-Z*, are ignored), since L* and
      Z* atoms are the ones pushed toward each other to form the new
      junction bond.
    - direct_connection=True (Direct-connection / vertex-to-vertex bonding,
      no linker fragment at all): there is no L* family, so instead the
      minimum distance between atoms belonging to *different* Z* residues
      is used — that is the relevant clash metric when vertices bond
      directly to one another.

    Returns:
        (min_dist, atom1_label, atom2_label)
        or (inf, None, None) if no valid pairs exist.
    """
    if direct_connection:
        z_residues = {k: v for k, v in all_residues_positions.items()
                      if k.startswith('Z') and len(v) > 0}
        z_names = list(z_residues.keys())

        if len(z_names) < 2:
            return float('inf'), None, None

        z_arrays = {k: np.array(list(v.values())) for k, v in z_residues.items()}
        z_keys   = {k: list(v.keys()) for k, v in z_residues.items()}

        global_min = float('inf')
        min_pair   = (None, None)

        for i in range(len(z_names)):
            name_a   = z_names[i]
            coords_a = z_arrays[name_a]
            for j in range(i + 1, len(z_names)):
                name_b   = z_names[j]
                coords_b = z_arrays[name_b]

                diff  = coords_a[:, np.newaxis, :] - coords_b[np.newaxis, :, :]
                dists = np.linalg.norm(diff, axis=2)

                idx = np.unravel_index(np.argmin(dists), dists.shape)
                d   = dists[idx]

                if d < global_min:
                    global_min = d
                    a1 = f"{name_a}:{z_keys[name_a][idx[0]]}"
                    a2 = f"{name_b}:{z_keys[name_b][idx[1]]}"
                    min_pair = (a1, a2)

        return global_min, min_pair[0], min_pair[1]

    # ------------------------------------------------------------------ #
    # Default (linker-mediated) behaviour: L* vs Z* cross-family clashes #
    # ------------------------------------------------------------------ #
    # Split residues into L* and Z* families
    l_residues = {k: v for k, v in all_residues_positions.items()
                  if k.startswith('L') and len(v) > 0}
    z_residues = {k: v for k, v in all_residues_positions.items()
                  if k.startswith('Z') and len(v) > 0}

    if not l_residues or not z_residues:
        return float('inf'), None, None

    # Pre-build arrays once
    l_names  = list(l_residues.keys())
    z_names  = list(z_residues.keys())
    l_arrays = {k: np.array(list(v.values())) for k, v in l_residues.items()}
    z_arrays = {k: np.array(list(v.values())) for k, v in z_residues.items()}
    l_keys   = {k: list(v.keys()) for k, v in l_residues.items()}
    z_keys   = {k: list(v.keys()) for k, v in z_residues.items()}

    global_min = float('inf')
    min_pair   = (None, None)

    for l_name in l_names:
        coords_l = l_arrays[l_name]          # shape (Nl, 3)
        for z_name in z_names:
            coords_z = z_arrays[z_name]      # shape (Nz, 3)

            diff  = coords_l[:, np.newaxis, :] - coords_z[np.newaxis, :, :]
            dists = np.linalg.norm(diff, axis=2)   # shape (Nl, Nz)

            idx = np.unravel_index(np.argmin(dists), dists.shape)
            d   = dists[idx]

            if d < global_min:
                global_min = d
                a1 = f"{l_name}:{l_keys[l_name][idx[0]]}"
                a2 = f"{z_name}:{z_keys[z_name][idx[1]]}"
                min_pair = (a1, a2)

    return global_min, min_pair[0], min_pair[1]