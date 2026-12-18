# -*- coding: utf-8 -*-
# ============================================ #
# COMPOSITE / HIERARCHICAL POLYHEDRON GEOMETRY  #
# ============================================ #
#
# Pure-geometry layer: place an oriented copy of a MICRO polyhedral mesh at
# every vertex of a MACRO polyhedral mesh, rotated so a chosen set of its
# faces point at the macro neighbours, and connect each pair of facing
# faces vertex-by-vertex with edges whose length matches the micro
# polyhedron's own face-edge length. Exports a .json in the same scheme
# mesh_parser() already reads.

import os
import json
import itertools
from collections import defaultdict, Counter
import numpy as np
import sys
import re
from collections import Counter
import numpy as np
from pathlib import Path
from NEXHEDRA.stk_topogen import mesh_parser, calculate_vertex_connections, categorize_vertices

######################################################################################################################
# GEOMETRY HELPERS
######################################################################################################################

def raw_edges_from_faces(faces):
    edges = set()
    for face in faces:
        n = len(face)
        for i in range(n):
            edges.add(tuple(sorted((face[i], face[(i + 1) % n]))))
    return edges


def face_normal_and_center(vG, face, polyhedron_center):
    """Newell's-method outward normal (robust for near-planar polygons) + centroid."""
    verts = vG[list(face)]
    center = verts.mean(axis=0)
    n = len(face)
    normal = np.zeros(3)
    for i in range(n):
        vi, vj = verts[i], verts[(i + 1) % n]
        normal[0] += (vi[1] - vj[1]) * (vi[2] + vj[2])
        normal[1] += (vi[2] - vj[2]) * (vi[0] + vj[0])
        normal[2] += (vi[0] - vj[0]) * (vi[1] + vj[1])
    norm = np.linalg.norm(normal)
    if norm < 1e-10:
        fallback = center - polyhedron_center
        fn = np.linalg.norm(fallback)
        normal = fallback / fn if fn > 1e-10 else np.array([0., 0., 1.])
    else:
        normal = normal / norm
        if np.dot(normal, center - polyhedron_center) < 0:
            normal = -normal
    return normal, center


def polygon_edge_length(vG, face):
    verts = vG[list(face)]
    n = len(face)
    lengths = [np.linalg.norm(verts[i] - verts[(i + 1) % n]) for i in range(n)]
    return float(np.median(lengths))


def select_orthogonal_subset(vectors, k):
    """Pick the k rows of `vectors` (unit, (n,3)) that are collectively closest
    to mutually orthogonal -- minimizes sum of squared cosines between pairs."""
    n = len(vectors)
    idxs = list(range(n))
    if n <= 1 or k >= n:
        return idxs[:k]

    def score(subset):
        s = 0.0
        for i in range(len(subset)):
            for j in range(i + 1, len(subset)):
                s += float(np.dot(vectors[subset[i]], vectors[subset[j]])) ** 2
        return s

    from math import comb
    if comb(n, k) <= 5000:
        best, best_score = None, float('inf')
        for combo in itertools.combinations(idxs, k):
            sc = score(combo)
            if sc < best_score:
                best_score, best = sc, combo
        return list(best)

    chosen = [0]
    remaining = set(idxs) - {0}
    while len(chosen) < k:
        best_next, best_sc = None, float('inf')
        for cand in remaining:
            sc = score(chosen + [cand])
            if sc < best_sc:
                best_sc, best_next = sc, cand
        chosen.append(best_next)
        remaining.discard(best_next)
    return chosen


def kabsch_rotation(P, Q):
    """Proper rotation R (det=+1) minimising sum ||R p_i - q_i||^2. Apply: Q ~= P @ R.T"""
    H = P.T @ Q
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1.0, 1.0, float(d)])
    return Vt.T @ D @ U.T


def best_correspondence_rotation(local_vecs, target_vecs):
    """
    Brute-force k! permutations matching local_vecs -> target_vecs, Kabsch-fit
    each, keep the best (highest summed cosine similarity after rotation).
    Returns (R, perm) where local_vecs[i] is matched to target_vecs[perm[i]].
    """
    k = len(local_vecs)
    best = None
    for perm in itertools.permutations(range(k)):
        Q = target_vecs[list(perm)]
        R = kabsch_rotation(local_vecs, Q)
        rotated = local_vecs @ R.T
        score = float(np.sum(np.sum(rotated * Q, axis=1)))
        if best is None or score > best[0]:
            best = (score, R, perm)
    return best[1], best[2]


def best_cyclic_face_match(posA, posB):
    """
    posA, posB: (n,3) arrays -- vertex positions of two facing n-gon faces,
    listed in each face's own polygon cyclic order. Tries all n rotations x
    2 directions (mirror) and returns the (a_local_idx, b_local_idx) pairing
    that minimises total squared distance -- i.e. the discrete "twist angle"
    that brings corresponding vertices closest together, without crossing
    edges (unlike a naive nearest-point match).
    """
    n = len(posA)
    idxA = list(range(n))
    best = None
    for direction in (1, -1):
        base = list(range(n))[::direction]
        for offset in range(n):
            idxB = base[offset:] + base[:offset]
            d = sum(np.linalg.norm(posA[i] - posB[j]) ** 2 for i, j in zip(idxA, idxB))
            if best is None or d < best[0]:
                best = (d, list(zip(idxA, idxB)))
    return best[1]

######################################################################################################################
# COMPOSITE BUILDER
######################################################################################################################

def build_macro_micro_geometry(
    macro_t, macro_topology_type,
    micro_t,
    connect_face_type=None,
    macro_exclude_faces=None,
    micro_scale=1.0,
    macro_target_degree=None,
    face_vertex_indices=None,
    edge_length_tolerance=0.15,
    merge_vertices=False, # if True, merge faces instead of creating edges
    micro_topology_type=None,
    micro_included_face_sizes=None,
    port_category=None,
    macro_included_face_sizes=None,
    macro_scale=None,
    periodic_repeats=None,   # e.g. (3, 3, 3); None = single unit
    periodic_gap=None,       # face-to-face gap between units; None = bond length
    merge_periodic=False,    # how replicas are joined (True = fuse vertices, False = bond edges)
):

    if connect_face_type is None:
        if port_category and port_category[1:].isdigit():
            connect_face_type = int(port_category[1:])
        else:
            raise ValueError("connect_face_type must be given (e.g. 3 for triangular faces, 4 for square faces).")
    if macro_scale is not None:
        print("[composite] Note: macro_scale is derived automatically; the value you passed is ignored.")

    # ---- macro raw geometry ---------------------------------------------
    macro_vG = np.array(mesh_parser(macro_t)[0])
    macro_fG = mesh_parser(macro_t)[1]
    macro_fG_conn = (
        [f for f in macro_fG if len(f) not in (macro_exclude_faces or [])]
        if macro_topology_type == "Face-connection" else macro_fG
    )
    n_macro = len(macro_vG)

    macro_raw_edges = raw_edges_from_faces(macro_fG_conn)
    macro_adj = defaultdict(list)
    for v1, v2 in macro_raw_edges:
        macro_adj[v1].append(v2)
        macro_adj[v2].append(v1)
    degrees = {v: len(macro_adj[v]) for v in range(n_macro)}
    degree_values = sorted(set(degrees.values()))

    if macro_target_degree is not None:
        target_k = macro_target_degree
    elif len(degree_values) == 1:
        target_k = degree_values[0]
    else:
        raise ValueError(f"Macro topology '{macro_t}' has mixed vertex degrees {degree_values}; pass macro_target_degree explicitly.")

    raw_macro_edge_length = float(np.median(
        [np.linalg.norm(macro_vG[v1] - macro_vG[v2]) for v1, v2 in macro_raw_edges]
    ))

    # ---- micro raw geometry ----------------------------------------------
    micro_vG = np.array(mesh_parser(micro_t)[0])
    micro_fG = mesh_parser(micro_t)[1]
    micro_center = micro_vG.mean(axis=0)
    n_micro = len(micro_vG)

    candidate_faces = [f for f in micro_fG if len(f) == connect_face_type]
    if not candidate_faces:
        raise ValueError(f"Micro topology '{micro_t}' has no faces of size {connect_face_type}.")

    face_normals, face_centers = [], []
    for f in candidate_faces:
        nrm, ctr = face_normal_and_center(micro_vG, f, micro_center)
        face_normals.append(nrm); face_centers.append(ctr)
    face_normals = np.array(face_normals)
    face_centers = np.array(face_centers)

    chosen_local = (
        sorted(face_vertex_indices) if face_vertex_indices is not None
        else select_orthogonal_subset(face_normals, target_k)
    )
    if len(chosen_local) != target_k:
        raise ValueError(f"Need exactly {target_k} faces of size {connect_face_type} on '{micro_t}' to match macro vertex degree {target_k}; found {len(candidate_faces)} candidates total.")

    chosen_faces   = [candidate_faces[i] for i in chosen_local]
    chosen_normals = face_normals[chosen_local]
    chosen_centers = face_centers[chosen_local]

    d_face_raw = float(np.mean([np.dot(c - micro_center, n) for c, n in zip(chosen_centers, chosen_normals)]))
    E_raw = float(np.mean([polygon_edge_length(micro_vG, f) for f in chosen_faces]))

    print(f"[composite] micro '{micro_t}': {len(candidate_faces)} face(s) of size {connect_face_type}; docking faces = local indices {chosen_local} (centroid->face={d_face_raw:.4f}, face edge length={E_raw:.4f}).")

    # ---- derive macro_scale ----
    E_scaled = micro_scale * E_raw
    d_face_scaled = micro_scale * d_face_raw
    
    if merge_vertices:
        center_to_center = 2.0 * d_face_scaled  # faces meet exactly
    else:
        center_to_center = 2.0 * d_face_scaled + E_scaled  # gap for edges
    
    derived_macro_scale = center_to_center / raw_macro_edge_length
    print(f"[composite] derived macro_scale={derived_macro_scale:.6f} -> "
          f"{'faces meet (merge mode)' if merge_vertices else f'bond length target = {E_scaled:.4f}'}")

    # ---- orient + place micro copies ----
    components, all_vertices_list, all_faces = [], [], []

    for v in range(n_macro):
        neighbor_ids  = list(macro_adj[v])
        neighbor_dirs = np.array([
            (macro_vG[nb] - macro_vG[v]) / np.linalg.norm(macro_vG[nb] - macro_vG[v])
            for nb in neighbor_ids
        ])
        if len(neighbor_dirs) != target_k:
            raise ValueError(f"Macro vertex {v} has degree {len(neighbor_dirs)}, expected {target_k}.")

        R, perm = best_correspondence_rotation(chosen_normals, neighbor_dirs)
        neighbor_to_local_face = {neighbor_ids[perm[i]]: i for i in range(target_k)}

        offset = len(all_vertices_list)
        centered   = (micro_vG - micro_center) * micro_scale
        translated = centered @ R.T + macro_vG[v] * derived_macro_scale
        all_vertices_list.extend(translated.tolist())

        for face in micro_fG:
            all_faces.append([offset + vi for vi in face])

        docking_faces_global = {}
        for nb, local_idx in neighbor_to_local_face.items():
            face_local = chosen_faces[local_idx]
            docking_faces_global[nb] = [offset + vi for vi in face_local]

        components.append({
            'macro_vertex_id': v,
            'vertex_offset': offset,
            'n_vertices': n_micro,
            'rotation': R,
            'chosen_local_faces': chosen_local,
            'chosen_face_vertex_lists': chosen_faces,
            'neighbor_to_local_face': neighbor_to_local_face,
            'docking_faces_global': docking_faces_global,
        })

    all_vertices = np.array(all_vertices_list)
    
    # ---- CONNECTION / MERGE PHASE ----
    connection_edges = []
    rejected_edges = []
    handled = set()
    vertex_merge_map = {}
    vertices_to_remove = set()
    
    for v1, v2 in sorted(macro_raw_edges):
        key = tuple(sorted((v1, v2)))
        if key in handled:
            continue
        handled.add(key)

        comp1, comp2 = components[v1], components[v2]
        if v2 not in comp1['neighbor_to_local_face'] or v1 not in comp2['neighbor_to_local_face']:
            continue
        
        f1_local = comp1['neighbor_to_local_face'][v2]
        f2_local = comp2['neighbor_to_local_face'][v1]

        face1_global = comp1['docking_faces_global'][v2]
        face2_global = comp2['docking_faces_global'][v1]

        pos1 = all_vertices[face1_global]
        pos2 = all_vertices[face2_global]

        if merge_vertices:
            match_pairs = best_cyclic_face_match(pos1, pos2)
            for a_local, b_local in match_pairs:
                gv1 = face1_global[a_local]
                gv2 = face2_global[b_local]
                if gv2 not in vertex_merge_map:
                    vertex_merge_map[gv2] = gv1
                    vertices_to_remove.add(gv2)
        else:
            for a_local, b_local in best_cyclic_face_match(pos1, pos2):
                ga = face1_global[a_local]
                gb = face2_global[b_local]
                edge_len = np.linalg.norm(all_vertices[ga] - all_vertices[gb])
                diff = abs(edge_len - E_scaled) / E_scaled
                if diff <= edge_length_tolerance:
                    connection_edges.append((ga, gb))
                else:
                    rejected_edges.append({'pair': (ga, gb), 'length': edge_len, 'target': E_scaled, 'diff_ratio': diff})

    # ---- POST-PROCESSING FOR MERGE MODE ----
    if merge_vertices and vertex_merge_map:
        # Resolve merge chains
        resolved_map = {}
        for src, dst in vertex_merge_map.items():
            current = dst
            while current in vertex_merge_map:
                current = vertex_merge_map[current]
            resolved_map[src] = current
        
        old_to_new = {}
        new_vertices_list = []
        for i in range(len(all_vertices_list)):
            if i in vertices_to_remove:
                continue
            old_to_new[i] = len(new_vertices_list)
            new_vertices_list.append(all_vertices_list[i])
        
        all_vertices_list = new_vertices_list
        all_vertices = np.array(all_vertices_list)
        
        # Update component offsets and n_vertices
        for comp in components:
            old_off = comp['vertex_offset']
            if old_off in old_to_new:
                comp['vertex_offset'] = old_to_new[old_off]
            else:
                # Find the first kept vertex at or after old_off
                for i in range(old_off, old_off + comp['n_vertices']):
                    if i in old_to_new:
                        comp['vertex_offset'] = old_to_new[i]
                        break
            
            # Count how many vertices from this component survived
            surviving = sum(1 for i in range(old_off, old_off + comp['n_vertices']) if i in old_to_new)
            comp['n_vertices'] = surviving
        
        new_all_faces = []
        for face in all_faces:
            new_face = []
            for vi in face:
                current = vi
                while current in resolved_map:
                    current = resolved_map[current]
                if current in old_to_new:
                    new_face.append(old_to_new[current])
            if len(set(new_face)) >= 3:
                new_all_faces.append(new_face)
        all_faces = new_all_faces
        
        print(f"[composite] Merge mode: removed {len(vertices_to_remove)} duplicate vertices, {len(all_vertices_list)} vertices remaining")

    # ---- QC ----
    if not merge_vertices:
        if rejected_edges:
            rejected_lengths = [r['length'] for r in rejected_edges]
            print(f"[composite] Accepted {len(connection_edges)} edges, rejected {len(rejected_edges)} edges (tolerance={edge_length_tolerance:.0%})")
        else:
            print(f"[composite] All {len(connection_edges)} edges accepted (tolerance={edge_length_tolerance:.0%})")

    # ---- Full edge list ----
    all_edges = set()
    for face in all_faces:
        n_f = len(face)
        for idx in range(n_f):
            all_edges.add(tuple(sorted((face[idx], face[(idx + 1) % n_f]))))
    for a, b in connection_edges:
        all_edges.add(tuple(sorted((a, b))))

    result = {
        'vertices': all_vertices,
        'faces': all_faces,
        'edges': sorted(all_edges),
        'components': components,
        'connection_edges': connection_edges,
        'rejected_edges': rejected_edges,
        'connect_face_type': connect_face_type,
        'chosen_local_faces_template': chosen_local,
        'macro_t': macro_t, 'micro_t': micro_t,
        'macro_scale': derived_macro_scale, 'micro_scale': micro_scale,
        'target_edge_length': E_scaled,
        'edge_length_tolerance': edge_length_tolerance,
        'merge_vertices': merge_vertices,
    }
    if periodic_repeats is not None:
        return build_periodic_array_geometry(
            result, repeats=periodic_repeats, gap=periodic_gap,
            edge_length_tolerance=edge_length_tolerance,
            merge_periodic=merge_periodic)
    return result

######################################################################################################################
# COMPOSITE CORE-SHELL BUILDER
######################################################################################################################

def build_core_shell_geometry(
    core_t,
    shell_t,
    connect_face_type=None,
    core_micro_scale=1.0,
    shell_micro_scale=1.0,
    edge_length_tolerance=0.15,
    merge_vertices=False,  # if True, merge faces instead of creating edges
    periodic_repeats=None,
    periodic_gap=None,
    merge_periodic=False,    # how replicas are joined (True = fuse vertices, False = bond edges)
):
    """
    Place a CORE polyhedron at origin, then attach SHELL polyhedra to each
    of its faces of size `connect_face_type`.
    
    Args:
        core_t: Core polyhedron topology name
        shell_t: Shell polyhedron topology name
        connect_face_type: Face size to connect (3=tri, 4=square, 5=pent, 6=hex)
        core_micro_scale: Scale factor for core
        shell_micro_scale: Scale factor for shell units
        edge_length_tolerance: Tolerance for edge length matching
        merge_vertices: If True, shell face vertices replace core face vertices
                       (faces are merged). If False, edges are created between them.
    """
    if connect_face_type is None:
        raise ValueError("connect_face_type must be given (e.g. 3 for triangular faces)")
    
    # ---- Parse core geometry ----
    core_vG = np.array(mesh_parser(core_t)[0])
    core_fG = mesh_parser(core_t)[1]
    core_center = core_vG.mean(axis=0)
    n_core = len(core_vG)
    
    core_faces_of_type = [f for f in core_fG if len(f) == connect_face_type]
    if not core_faces_of_type:
        raise ValueError(f"Core '{core_t}' has no faces of size {connect_face_type}.")
    
    print(f"[core-shell] Core '{core_t}' has {len(core_faces_of_type)} faces of size {connect_face_type}")
    print(f"[core-shell] Mode: {'MERGE vertices' if merge_vertices else 'EDGE connections'}")
    
    core_face_info = []
    for f in core_faces_of_type:
        nrm, ctr = face_normal_and_center(core_vG, f, core_center)
        core_face_info.append({
            'face': f,
            'normal': nrm,
            'center': ctr,
            'edge_length': polygon_edge_length(core_vG, f),
            'vertices': core_vG[list(f)],
        })
    
    # ---- Parse shell geometry ----
    shell_vG = np.array(mesh_parser(shell_t)[0])
    shell_fG = mesh_parser(shell_t)[1]
    shell_center = shell_vG.mean(axis=0)
    n_shell = len(shell_vG)
    
    shell_faces_of_type = [f for f in shell_fG if len(f) == connect_face_type]
    if not shell_faces_of_type:
        raise ValueError(f"Shell '{shell_t}' has no faces of size {connect_face_type}.")
    
    print(f"[core-shell] Shell '{shell_t}' has {len(shell_faces_of_type)} faces of size {connect_face_type}")
    
    shell_face_info = []
    for f in shell_faces_of_type:
        nrm, ctr = face_normal_and_center(shell_vG, f, shell_center)
        shell_face_info.append({
            'face': f,
            'normal': nrm,
            'center': ctr,
            'edge_length': polygon_edge_length(shell_vG, f),
            'vertices': shell_vG[list(f)],
        })
    
    # ---- Calculate scales ----
    core_E = np.mean([fi['edge_length'] for fi in core_face_info])
    shell_E = np.mean([fi['edge_length'] for fi in shell_face_info])
    
    E_target = core_E * core_micro_scale
    shell_scale = (E_target / shell_E) if shell_E > 0 else shell_micro_scale
    
    if merge_vertices:
        # In merge mode, shell faces sit exactly on core faces (no gap)
        shell_scale = core_micro_scale  # Same scale so faces match exactly
    
    print(f"[core-shell] Core edge length: {core_E:.4f} (scaled: {E_target:.4f})")
    print(f"[core-shell] Shell edge length: {shell_E:.4f} -> shell_scale={shell_scale:.4f}")
    
    # ---- Build the structure ----
    all_vertices_list = []
    all_faces = []
    all_connection_edges = []
    all_rejected_edges = []
    components = []
    
    # Track which core vertices get replaced (for merge mode)
    core_vertex_replacement = {}  # old_global_idx -> new_global_idx
    
    # Place core at origin
    core_offset = 0
    core_translated = (core_vG - core_center) * core_micro_scale
    all_vertices_list.extend(core_translated.tolist())
    
    for face in core_fG:
        all_faces.append([core_offset + vi for vi in face])
    
    components.append({
        'type': 'core',
        'vertex_offset': core_offset,
        'n_vertices': n_core,
        'rotation': np.eye(3),
        'position': np.zeros(3),
    })
    
    all_vertices = np.array(all_vertices_list)
    
    # For each core face, place a shell unit
    for i, cfi in enumerate(core_face_info):
        core_normal = cfi['normal']
        core_face_center = cfi['center'] * core_micro_scale
        core_face_verts_local = cfi['vertices'] - cfi['center']
        core_face_verts_global = [core_offset + vi for vi in cfi['face']]
        core_face_pos = all_vertices[core_face_verts_global]
        
        # Find best shell face
        best_shell_idx = None
        best_dot = -float('inf')
        for j, sfi in enumerate(shell_face_info):
            dot = np.dot(sfi['normal'], -core_normal)
            if dot > best_dot:
                best_dot = dot
                best_shell_idx = j
        
        if best_shell_idx is None:
            continue
        
        sfi = shell_face_info[best_shell_idx]
        shell_face = sfi['face']
        shell_face_center_local = sfi['center']
        shell_face_verts_local = sfi['vertices'] - shell_face_center_local
        shell_normal_local = sfi['normal']
        
        # Mirror shell vertices
        shell_face_verts_mirrored = np.array([
            v - 2 * np.dot(v, shell_normal_local) * shell_normal_local 
            for v in shell_face_verts_local
        ])
        shell_vG_mirrored = np.array([
            v - 2 * np.dot(v - shell_center, shell_normal_local) * shell_normal_local
            for v in shell_vG
        ])
        
        # Align
        shell_verts_scaled = shell_face_verts_mirrored * shell_scale
        core_verts_scaled = core_face_verts_local * core_micro_scale
        R_shell = kabsch_rotation(shell_verts_scaled, core_verts_scaled)
        
        shell_face_center_mirrored = shell_face_center_local - 2 * np.dot(shell_face_center_local, shell_normal_local) * shell_normal_local
        shell_face_center_rotated = (shell_face_center_mirrored * shell_scale) @ R_shell.T
        
        target_face_pos = core_face_center if merge_vertices else core_face_center + core_normal * E_target
        shell_pos = target_face_pos - shell_face_center_rotated
        
        # Transform mirrored shell vertices
        shell_centered = (shell_vG_mirrored - shell_center) * shell_scale
        shell_rotated = shell_centered @ R_shell.T
        shell_translated = shell_rotated + shell_pos
        
        # ---- FIND FACE VERTEX INDICES IN SHELL ----
        shell_face_verts_in_full = []
        for v_face in sfi['vertices']:
            for j, v_full in enumerate(shell_vG):
                if np.allclose(v_face, v_full):
                    shell_face_verts_in_full.append(j)
                    break
        
        # ================================================================
        # MERGE MODE vs EDGE MODE
        # ================================================================
        if merge_vertices:
            # Match shell face vertices to core face vertices
            shell_face_pos_global = shell_translated[shell_face_verts_in_full]
            match_pairs = best_cyclic_face_match(core_face_pos, shell_face_pos_global)
            
            # Build mapping: shell vertex index -> global vertex index
            old_to_new_global = {}
            
            # Face vertices map to core vertices
            for a_local, b_local in match_pairs:
                shell_full_idx = shell_face_verts_in_full[b_local]
                core_global_idx = core_face_verts_global[a_local]
                old_to_new_global[shell_full_idx] = core_global_idx
            
            # Non-face vertices get new indices
            shell_non_face_mask = np.ones(n_shell, dtype=bool)
            shell_non_face_mask[shell_face_verts_in_full] = False
            shell_non_face_indices = np.where(shell_non_face_mask)[0]
            
            current_offset = len(all_vertices_list)
            for j, old_idx in enumerate(shell_non_face_indices):
                old_to_new_global[old_idx] = current_offset + j
            
            all_vertices_list.extend(shell_translated[shell_non_face_indices].tolist())
            all_vertices = np.array(all_vertices_list)
            
            # Build faces using the unified mapping
            for face in shell_fG:
                new_face = [old_to_new_global[vi] for vi in face]
                all_faces.append(new_face)
            
            # ============================================================
            # ADD CONNECTION EDGES for merge mode:
            # Connect shell non-face vertices to core face vertices
            # using the original shell edges that cross the face boundary
            # ============================================================
            for face in shell_fG:
                n_f = len(face)
                for idx in range(n_f):
                    vi_a = face[idx]
                    vi_b = face[(idx + 1) % n_f]
                    
                    ga = old_to_new_global[vi_a]
                    gb = old_to_new_global[vi_b]
                    
                    # Only add as connection edge if one vertex is a core vertex
                    # and the other is a shell vertex (crosses the merge boundary)
                    a_is_core = ga < n_core
                    b_is_core = gb < n_core
                    
                    if a_is_core != b_is_core:  # One is core, one is shell
                        edge_len = np.linalg.norm(all_vertices[ga] - all_vertices[gb])
                        diff = abs(edge_len - E_target) / E_target
                        
                        if diff <= edge_length_tolerance:
                            all_connection_edges.append((ga, gb))
                        else:
                            all_rejected_edges.append({
                                'pair': (ga, gb), 'length': edge_len,
                                'target': E_target, 'diff_ratio': diff,
                            })
            
            n_added = len(shell_non_face_indices)
            
        else:
            # EDGE MODE: add all vertices
            current_offset = len(all_vertices_list)
            all_vertices_list.extend(shell_translated.tolist())
            all_vertices = np.array(all_vertices_list)
            
            for face in shell_fG:
                all_faces.append([current_offset + vi for vi in face])
            
            n_added = n_shell
            
            # Create connection edges
            shell_face_verts_global = [current_offset + vi for vi in shell_face]
            shell_face_pos = all_vertices[shell_face_verts_global]
            
            for a_local, b_local in best_cyclic_face_match(core_face_pos, shell_face_pos):
                ga = core_face_verts_global[a_local]
                gb = shell_face_verts_global[b_local]
                edge_len = np.linalg.norm(all_vertices[ga] - all_vertices[gb])
                diff = abs(edge_len - E_target) / E_target
                
                if diff <= edge_length_tolerance:
                    all_connection_edges.append((ga, gb))
                else:
                    all_rejected_edges.append({
                        'pair': (ga, gb), 'length': edge_len,
                        'target': E_target, 'diff_ratio': diff,
                    })
        
        components.append({
            'type': 'shell',
            'core_face_index': i,
            'vertex_offset': current_offset,
            'n_vertices': n_added,
            'rotation': R_shell,
            'position': shell_pos,
            'merged': merge_vertices,
        })
    
    all_vertices = np.array(all_vertices_list)
    
    # Build full edge list
    all_edges = set()
    for comp in components:
        if comp['type'] == 'core':
            off = comp['vertex_offset']
            for face in core_fG:
                n_f = len(face)
                for idx in range(n_f):
                    all_edges.add(tuple(sorted((off + face[idx], off + face[(idx + 1) % n_f]))))
        elif comp['type'] == 'shell':
            if merge_vertices:
                # In merge mode, edges come from the remapped faces (all_faces)
                # Find the faces that belong to this shell
                # Shell faces start after core faces + previous shell faces
                # We already built them in all_faces, just extract edges from them
                shell_face_start = len(core_fG) + i * len(shell_fG)  # approximate
                # Actually, just use all_faces directly - they're already correct
                pass  # edges are already captured from all_faces below
            else:
                off = comp['vertex_offset']
                for face in shell_fG:
                    n_f = len(face)
                    for idx in range(n_f):
                        all_edges.add(tuple(sorted((off + face[idx], off + face[(idx + 1) % n_f]))))
    
    # Extract ALL edges from ALL faces (this works for both modes)
    for face in all_faces:
        n_f = len(face)
        for idx in range(n_f):
            all_edges.add(tuple(sorted((face[idx], face[(idx + 1) % n_f]))))
    
    for a, b in all_connection_edges:
        all_edges.add(tuple(sorted((a, b))))
    
    n_shells = len([c for c in components if c['type'] == 'shell'])
    print(f"[core-shell] Placed {n_shells} shell units, "
          f"{len(all_connection_edges)} connection edges "
          f"({len(all_rejected_edges)} rejected)")
    
    result = {
        'vertices': all_vertices,
        'faces': all_faces,
        'edges': sorted(all_edges),
        'components': components,
        'connection_edges': all_connection_edges,
        'rejected_edges': all_rejected_edges,
        'connect_face_type': connect_face_type,
        'core_t': core_t, 'shell_t': shell_t,
        'core_scale': core_micro_scale,
        'shell_scale': shell_scale,
        'target_edge_length': E_target,
        'edge_length_tolerance': edge_length_tolerance,
        'n_shells': n_shells,
        'merge_vertices': merge_vertices,
    }
    if periodic_repeats is not None:
        return build_periodic_array_geometry(
            result, repeats=periodic_repeats, gap=periodic_gap,
            edge_length_tolerance=edge_length_tolerance,
            merge_periodic=merge_periodic)
    return result

######################################################################################################################
# PRINTING
######################################################################################################################

def print_composite_qc(geometry):
    """Sanity check: how close are the actual connection-edge lengths to target?"""
    v = geometry['vertices']
    target = geometry['target_edge_length']
    tolerance = geometry.get('edge_length_tolerance', 0.15)
    
    lengths = [np.linalg.norm(v[a] - v[b]) for a, b in geometry['connection_edges']]
    rejected = geometry.get('rejected_edges', [])
    
    if not lengths and not rejected:
        print("[composite QC] No connection edges were created.")
        return
    
    if lengths:
        lengths = np.array(lengths)
        print(f"[composite QC] {len(lengths)} accepted bonds | target={target:.4f} "
              f"mean={lengths.mean():.4f} min={lengths.min():.4f} max={lengths.max():.4f}")
    
    if rejected:
        rej_lengths = [r['length'] for r in rejected]
        print(f"[composite QC] {len(rejected)} rejected bonds | "
              f"range=[{min(rej_lengths):.4f}, {max(rej_lengths):.4f}] "
              f"(tolerance={tolerance:.0%})")

######################################################################################################################
# .JSON EXPORT
######################################################################################################################

def round_val(x, decimals=8):
    r = round(float(x), decimals)
    if r == 0.0:
        r = 0.0  # normalize -0.0
    return r

def format_literal(x, decimals=8):
    r = round_val(x, decimals)
    if r == int(r):
        return f"{r:.1f}"
    s = f"{r:.{decimals}f}".rstrip('0')
    if s.endswith('.'):
        s += '0'
    return s

def build_constants_table(vertices, decimals=8, min_repeat=2):
    """
    Numeric dedup heuristic: any nonzero |coordinate| magnitude (rounded to
    `decimals`) that recurs >= min_repeat times across all vertices becomes
    a shared constant C0..Cn (sorted ascending by magnitude). Everything
    else stays a literal decimal string. NOTE: this is a numeric dedup
    pass, not symbolic algebra -- generated composite geometries don't
    carry clean algebraic relations the way a hand-derived canonical
    polyhedron does, so it won't reproduce a hand-curated constants table
    value-for-value, only reduce repetition.
    """
    mags = Counter()
    for v in vertices:
        for c in v:
            r = round_val(c, decimals)
            if r != 0.0:
                mags[abs(r)] += 1
    repeated = sorted(m for m, cnt in mags.items() if cnt >= min_repeat)
    return {m: f"C{i}" for i, m in enumerate(repeated)}


def coord_to_str(x, const_map, decimals=8):
    r = round_val(x, decimals)
    if r == 0.0:
        return "0.0"
    mag = abs(r)
    if mag in const_map:
        name = const_map[mag]
        return name if r > 0 else f"-{name}"
    return format_literal(r, decimals)

def compute_vertex_degrees(n_vertices, edges):
    """
    Degree ("topicity") of each vertex in the FINAL mesh, i.e. after all
    face edges AND connection/bonding edges have been added. Pass
    geometry['edges'] (the fully resolved edge list), not just face edges.
    """
    deg = [0] * n_vertices
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    return deg
 
def reorder_vertices_by_topicity(vertices, faces, edges, connection_edges=None, rejected_edges=None):
    """
    Renumber vertices 0..n-1 so vertex index is non-decreasing in degree:
    lower-topicity vertices get lower indices, higher-topicity vertices get
    higher indices. Ties broken by original index (stable) -> deterministic,
    reproducible run to run for the same geometry.
 
    Returns:
        new_vertices, new_faces, new_edges,
        new_connection_edges, new_rejected_edges,
        old_to_new_map
    """
    n = len(vertices)
    deg = compute_vertex_degrees(n, edges)
    order = sorted(range(n), key=lambda i: (deg[i], i))   
    old_to_new = {old: new for new, old in enumerate(order)}
 
    new_vertices = np.asarray(vertices)[order]
    new_faces = [[old_to_new[vi] for vi in f] for f in faces]
    new_edges = sorted(tuple(sorted((old_to_new[a], old_to_new[b]))) for a, b in edges)
 
    new_connection_edges = (
        [(old_to_new[a], old_to_new[b]) for a, b in connection_edges]
        if connection_edges is not None else None
    )
 
    new_rejected_edges = None
    if rejected_edges is not None:
        new_rejected_edges = []
        for r in rejected_edges:
            a, b = r['pair']
            r2 = dict(r)
            r2['pair'] = (old_to_new[a], old_to_new[b])
            new_rejected_edges.append(r2)
 
    return new_vertices, new_faces, new_edges, new_connection_edges, new_rejected_edges, old_to_new

def save_composite_polyhedron_canonical_json(
    geometry, path, name=None,
    source="NEXHEDRA composite/core-shell builder",
    simplify_constants=True,
    decimals=8,
    sort_vertices_by_topicity=True,
):
    vertices = geometry['vertices']
    faces = geometry['faces']
    edges = geometry['edges']
 
    if sort_vertices_by_topicity:
        vertices, faces, edges, _, _, _ = reorder_vertices_by_topicity(
            vertices, faces, edges,
            geometry.get('connection_edges'),
            geometry.get('rejected_edges'),
        )
 
    const_map = build_constants_table(vertices, decimals=decimals) if simplify_constants else {}
    constants_out = {cname: mag for mag, cname in sorted(const_map.items(), key=lambda kv: kv[0])}
 
    vertexes_out = {
        f"V{i}": [coord_to_str(c, const_map, decimals) for c in v]
        for i, v in enumerate(vertices)
    }
 
    def face_sort_key(f):
        return (len(f), tuple(sorted(f)))          # tri -> quad -> penta -> hexa, already correct
    faces_sorted = sorted((list(map(int, f)) for f in faces), key=face_sort_key)
 
    edges_sorted = sorted(tuple(sorted((int(a), int(b)))) for a, b in edges)
 
    face_size_counts = Counter(len(f) for f in faces_sorted)
    size_name = {3: "triangle", 4: "quadrilateral", 5: "pentagon",
                 6: "hexagon", 7: "heptagon", 8: "octagon"}
    face_types = {size_name.get(s, f"{s}-gon"): c for s, c in sorted(face_size_counts.items())}
    V, E, F = len(vertices), len(edges_sorted), len(faces_sorted)
 
    auto_name = None
    for a_key, b_key in (('macro_t', 'micro_t'), ('core_t', 'shell_t')):
        if a_key in geometry and b_key in geometry:
            auto_name = f"{geometry[a_key]}_of_{geometry[b_key]}"
            break
    if auto_name and 'repeats' in geometry:
        nx, ny, nz = geometry['repeats']
        auto_name += f"_{nx}x{ny}x{nz}"
 
    data = {
        "name": name or auto_name or "composite_polyhedron",
        "type": "polyhedral_mesh",
        "constants": constants_out,
        "vertexes": vertexes_out,
        "faces": [list(f) for f in faces_sorted],
        "edges": [list(e) for e in edges_sorted],
        "metadata": {
            "num_vertices": V, "num_edges": E, "num_faces": F,
            "num_constants": len(constants_out),
            "face_types": face_types,
            "face_type_distribution": {str(s): c for s, c in sorted(face_size_counts.items())},
            "source": source,
            "vertices_sorted_by_topicity": bool(sort_vertices_by_topicity),
        },
    }
 
    import os
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as fh:
        json.dump(data, fh, indent=2)
    return path

def verify_composite_json(geometry, json_path, decimals=6, verbose=True):
    """
    Confirms the exported JSON describes the EXACT same mesh (vertex
    coordinates, edges, faces) as `geometry` -- the same dict
    plot_composite_polyhedron renders from -- even though JSON indices are
    renumbered by topicity and plot indices are in placement order.
    Comparison is done on coordinates, not on index labels.
    """
    with open(json_path) as fh:
        data = json.load(fh)
 
    consts = data['constants']
 
    def parse_coord(s):
        neg = s.startswith('-')
        base = s[1:] if neg else s
        val = consts[base] if base in consts else float(base)
        return -val if neg else val
 
    n_json = len(data['vertexes'])
    json_vertices = [
        tuple(round(parse_coord(c), decimals) for c in data['vertexes'][f"V{i}"])
        for i in range(n_json)
    ]
    geo_vertices = [tuple(round(float(c), decimals) for c in v) for v in geometry['vertices']]
 
    vertices_match = Counter(geo_vertices) == Counter(json_vertices)
 
    def edge_coord_set(edge_list, coord_list):
        return {frozenset((coord_list[a], coord_list[b])) for a, b in edge_list}
 
    geo_edges = edge_coord_set(geometry['edges'], geo_vertices)
    json_edges = edge_coord_set([tuple(e) for e in data['edges']], json_vertices)
    edges_match = geo_edges == json_edges
 
    def face_coord_multiset(face_list, coord_list):
        result = Counter()
        for f in face_list:
            coords = tuple(coord_list[vi] for vi in f)
            n = len(coords)
            candidates = []
            for direction in (1, -1):
                seq = coords[::direction]
                candidates.extend(seq[s:] + seq[:s] for s in range(n))
            result[min(candidates)] += 1
        return result
 
    geo_faces = face_coord_multiset(geometry['faces'], geo_vertices)
    json_faces = face_coord_multiset(data['faces'], json_vertices)
    faces_match = geo_faces == json_faces
 
    ok = vertices_match and edges_match and faces_match
    if verbose:
        print(f"[verify] vertices match: {vertices_match}  (geo={len(geo_vertices)}, json={len(json_vertices)})")
        print(f"[verify] edges match:    {edges_match}  (geo={len(geo_edges)}, json={len(json_edges)})")
        print(f"[verify] faces match:    {faces_match}  (geo={len(geometry['faces'])}, json={len(data['faces'])})")
        print(f"[verify] OVERALL: {'PASS' if ok else 'FAIL'}")
    return ok
    
######################################################################################################################
# HTML VISUALISATION
######################################################################################################################

def plot_composite_polyhedron(geometry, labels=False, width=800, height=800, 
                               show_connections=True, show_rejected=False):
    import py3Dmol
    palette = ["blue", "green", "orange", "purple", "teal", "brown", "magenta", "darkcyan", "olive", "navy"]

    viewer = py3Dmol.view(width=width, height=height)
    viewer.setBackgroundColor("white")

    vertices = geometry['vertices']
    faces = geometry['faces']
    components = geometry['components']
    merge_vertices = geometry.get('merge_vertices', False)

    def _xyz(pos):
        return {"x": float(pos[0]), "y": float(pos[1]), "z": float(pos[2])}

    if merge_vertices:
        # In merge mode, just draw everything as one connected structure
        for vi in range(len(vertices)):
            viewer.addSphere({"center": _xyz(vertices[vi]), "radius": 0.05, "color": "steelblue"})
        for a, b in geometry['edges']:
            if a < len(vertices) and b < len(vertices):
                viewer.addCylinder({"start": _xyz(vertices[a]), "end": _xyz(vertices[b]),
                                     "radius": 0.015, "color": "steelblue", "fromCap": 1, "toCap": 1})
    else:
        for c_idx, comp in enumerate(components):
            color = palette[c_idx % len(palette)]
            off = comp['vertex_offset']
            n = comp['n_vertices']
            
            # Safety bounds check
            if off >= len(vertices):
                continue
            if off + n > len(vertices):
                n = len(vertices) - off
            if n <= 0:
                continue
            
            for vi in range(off, off + n):
                viewer.addSphere({"center": _xyz(vertices[vi]), "radius": 0.05, "color": color})

            comp_faces = [f for f in faces if all(off <= vi < off + n for vi in f)]
            edges = set()
            for face in comp_faces:
                n_f = len(face)
                for i in range(n_f):
                    a, b = face[i], face[(i + 1) % n_f]
                    if a < len(vertices) and b < len(vertices):
                        edges.add(tuple(sorted((a, b))))
            for a, b in edges:
                viewer.addCylinder({"start": _xyz(vertices[a]), "end": _xyz(vertices[b]),
                                     "radius": 0.015, "color": color, "fromCap": 1, "toCap": 1})

    if show_connections:
        for a, b in geometry.get('connection_edges', []):
            if a < len(vertices) and b < len(vertices):
                viewer.addCylinder({"start": _xyz(vertices[a]), "end": _xyz(vertices[b]),
                                     "radius": 0.02, "color": "red", "fromCap": 1, "toCap": 1})
    
    if show_rejected and 'rejected_edges' in geometry:
        for r in geometry['rejected_edges']:
            a, b = r['pair']
            if a < len(vertices) and b < len(vertices):
                viewer.addCylinder({"start": _xyz(vertices[a]), "end": _xyz(vertices[b]),
                                     "radius": 0.01, "color": "gray", "fromCap": 1, "toCap": 1,
                                     "dashed": True})

    viewer.zoomTo()
    viewer.show()

######################################################################################################################
# NECESSARY INFOS FOR MESH DICTIONARY UPDATE IN TOPOLOGIES .PY MODULE OF NEXHEDRA
######################################################################################################################

def mesh_parser_from_path(json_path):
    """
    Same parsing logic as mesh_parser(), but reads directly from an
    explicit file path instead of resolving a name through
    topologies/custom_topologies. Use this to inspect a
    freshly-saved composite/core-shell JSON in place, before (or without)
    ever copying it into the package's topology folders.
    """
    with open(json_path, "r") as f:
        data = json.load(f)

    constants = data.get("constants", {})

    def _resolve(expr_str):
        expr = expr_str.strip()
        for const_name, const_val in constants.items():
            expr = re.sub(r'\b' + re.escape(const_name) + r'\b', str(const_val), expr)
        return float(eval(expr))          # safe: local trusted files only

    vP = []
    for v_key in sorted(data["vertexes"].keys(), key=lambda k: int(k[1:])):
        vP.append(tuple(_resolve(c) for c in data["vertexes"][v_key]))

    fP = [tuple(face) for face in data["faces"]]
    eP = [tuple(e) for e in data.get("edges", [])]

    return vP, fP, eP

def report_mesh_metadata(t=None, topology_type="Edge-connection", exclude_faces=None,
                           included_face_sizes=None, json_path=None):
    """
    Run the same two-pass categorize_vertices logic generate_stk_template
    uses, and print a ready-to-paste Meshes dict entry fragment:
    max_components + allowed_indices, plus a quick sanity summary.

    Call this once, right after exporting a composite/core-shell JSON, to
    get the c*/l* counts and index ranges for that JSON's meshes entry --
    without having to build the topology and count by hand.
    """
    if json_path is not None:
        vG, fG, eG = mesh_parser_from_path(json_path)
        label = t or os.path.splitext(os.path.basename(json_path))[0]
    else:
        if t is None:
            raise ValueError("Must supply either t or json_path.")
        vG, fG, eG = mesh_parser(t)
        label = t

    vG = np.array(vG)

    if topology_type == "Face-connection":
        fGNW = [face for face in fG if len(face) not in (exclude_faces or [])]
    elif topology_type in ("Edge-connection", "Direct-connection", "Hybrid"):
        fGNW = fG
    else:
        raise ValueError(
            "topology_type must be 'Face-connection', 'Edge-connection', "
            "'Direct-connection', or 'Hybrid'."
        )

    hybrid_kwargs = (
        {"included_face_sizes": included_face_sizes}
        if (topology_type == "Hybrid" and included_face_sizes) else {}
    )

    # Pass 1: categorize with no priority ordering
    vPos, vCon, pairs, _ = calculate_vertex_connections(
        vG, fGNW, topology_type, extra_edges=eG, **hybrid_kwargs)
    cats = categorize_vertices(vG, vPos, vCon)

    # Pass 2: rebuild with vertex_type_order, mirroring generate_stk_template
    # exactly, so index assignment matches what the real .py file would get
    vertex_type_order = [
        cats[k] for k in ("c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12", "c2")
        if cats[k]
    ]
    vPos, vCon, pairs, _ = calculate_vertex_connections(
        vG, fGNW, topology_type, vertex_type_order=vertex_type_order,
        extra_edges=eG, **hybrid_kwargs)
    cats = categorize_vertices(vG, vPos, vCon)

    used = {k: v for k, v in cats.items() if v}

    def _contiguous_ranges(indices):
        """Report as list(range(a,b)) when contiguous, else raw sorted list."""
        idxs = sorted(indices)
        if idxs == list(range(idxs[0], idxs[-1] + 1)):
            return f"list(range({idxs[0]}, {idxs[-1] + 1}))"
        return str(idxs)

    print(f"\n{'='*70}")
    print(f"--- Mesh metadata ({topology_type}) ---")
    print(f"{'='*70}")

    print(f"\n--- Paste infos for Mesh dictionary in Topologies module of NEXHEDRA ---\n")
    max_components_str = "{" + ", ".join(f'"{k}": {len(v)}' for k, v in used.items()) + "}"
    allowed_indices_str = "{" + ", ".join(f'"{k}": {_contiguous_ranges(v)}' for k, v in used.items()) + "}"

    print(f'"max_components": {max_components_str},')
    print(f'"allowed_indices": {allowed_indices_str},')
    print(f"{'='*70}\n")

######################################################################################################################
# PERIODIC ARRAY BUILDER
######################################################################################################################

def build_periodic_array_geometry(unit, repeats=(3, 3, 3), gap=None,
                                  edge_length_tolerance=0.15, match_tol=1e-4,
                                  merge_periodic=False, dedupe_faces=False):
    """
    Tile a built unit on an (nx, ny, nz) cubic lattice.

    merge_vertices=False : units sit `gap` apart (default: bond length) and
                           facing outer-face vertices are joined by bond edges.
    merge_periodic=True  : units touch (gap = 0); facing outer-face vertices
                           coincide and are fused into single shared vertices.
                           No inter-unit edges are created.
    merge_periodic=None  : inherit unit['merge_vertices'].

    dedupe_faces: in merge mode, drop faces that end up with an identical
                  vertex set (the coincident walls between touching units).
                  Default False, which matches the non-periodic merge builders.
    """
    V = np.asarray(unit['vertices'])
    n_unit = len(V)
    E = unit['target_edge_length']

    if merge_periodic:
        if gap not in (None, 0, 0.0):
            print("[periodic] Note: gap is ignored when merge_periodic=True (faces must touch).")
        gap = 0.0
    else:
        gap = E if gap is None else gap

    extent = V.max(axis=0) - V.min(axis=0)
    pitch = extent + gap
    lo_v, hi_v = V.min(axis=0), V.max(axis=0)

    # local vertex pairs (a on +face, b on -face) with identical transverse coords
    local_pairs = {}
    for ax in range(3):
        oth = [i for i in range(3) if i != ax]
        hi = np.where(V[:, ax] > hi_v[ax] - match_tol)[0]
        lo = np.where(V[:, ax] < lo_v[ax] + match_tol)[0]
        local_pairs[ax] = [(a, b) for a in hi for b in lo
                           if np.linalg.norm(V[a, oth] - V[b, oth]) < match_tol * max(1, E)]

    nx, ny, nz = repeats
    cell_base, verts, faces, components = {}, [], [], []
    conn_edges, all_edges, rejected = [], set(), []
    for idx, (i, j, k) in enumerate(np.ndindex(nx, ny, nz)):
        base = idx * n_unit
        cell_base[(i, j, k)] = base
        shift = np.array([i, j, k]) * pitch
        verts.append(V + shift)
        faces += [[base + vi for vi in f] for f in unit['faces']]
        all_edges.update((base + a, base + b) for a, b in unit['edges'])
        conn_edges += [(base + a, base + b) for a, b in unit['connection_edges']]
        rejected += [dict(r, pair=(base + r['pair'][0], base + r['pair'][1]))
                     for r in unit.get('rejected_edges', [])]
        components.append({'type': 'unit', 'cell': (i, j, k), 'vertex_offset': base,
                           'n_vertices': n_unit, 'rotation': np.eye(3), 'position': shift})
    verts = np.vstack(verts)

    steps = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

    # ------------------------------------------------------------------ MERGE
    if merge_periodic:
        parent = list(range(len(verts)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                if ra < rb: parent[rb] = ra
                else:       parent[ra] = rb

        tol = match_tol * max(1, E)
        n_pairs = n_bad = 0
        for (i, j, k), base in cell_base.items():
            for ax, step in enumerate(steps):
                nb = (i + step[0], j + step[1], k + step[2])
                if nb not in cell_base:
                    continue
                for a, b in local_pairs[ax]:
                    ga, gb = base + a, cell_base[nb] + b
                    if np.linalg.norm(verts[ga] - verts[gb]) <= tol:
                        union(ga, gb); n_pairs += 1
                    else:
                        n_bad += 1

        roots = [find(x) for x in range(len(verts))]
        keep = sorted(set(roots))
        new_index = {r: n for n, r in enumerate(keep)}
        o2n = np.array([new_index[r] for r in roots])
        new_verts = verts[keep]

        # faces
        new_faces, seen = [], set()
        for f in faces:
            nf = [int(o2n[v]) for v in f]
            if len(set(nf)) < 3:
                continue
            if dedupe_faces:
                key = frozenset(nf)
                if key in seen:
                    continue
                seen.add(key)
            new_faces.append(nf)

        # edges (drop self-loops produced by merging, dedupe)
        new_edges = set()
        for a, b in all_edges:
            na, nb_ = int(o2n[a]), int(o2n[b])
            if na != nb_:
                new_edges.add((min(na, nb_), max(na, nb_)))
        new_conn = sorted({(min(int(o2n[a]), int(o2n[b])), max(int(o2n[a]), int(o2n[b])))
                           for a, b in conn_edges if o2n[a] != o2n[b]})
        for r in rejected:
            r['pair'] = (int(o2n[r['pair'][0]]), int(o2n[r['pair'][1]]))

        # components are informational only in merge mode (vertices are shared)
        for comp in components:
            b0 = comp['vertex_offset']
            comp['vertex_ids'] = sorted(set(int(o2n[b0 + t]) for t in range(n_unit)))
            comp['vertex_offset'] = min(comp['vertex_ids'])
            comp['n_vertices'] = len(comp['vertex_ids'])

        print(f"[periodic] MERGE {nx}x{ny}x{nz} = {nx*ny*nz} units, pitch={np.round(pitch, 4)}, "
              f"{len(verts)} -> {len(new_verts)} vertices ({n_pairs} fused pairs, {n_bad} not coincident)")

        out = {
            'vertices': new_verts, 'faces': new_faces, 'edges': sorted(new_edges),
            'components': components,
            'connection_edges': new_conn, 'rejected_edges': rejected,
            'periodic_edges': [], 'repeats': tuple(repeats),
            'target_edge_length': E, 'edge_length_tolerance': edge_length_tolerance,
            'merge_vertices': True,
        }

    # ------------------------------------------------------------------- EDGES
    else:
        periodic_edges = []
        for (i, j, k), base in cell_base.items():
            for ax, step in enumerate(steps):
                nb = (i + step[0], j + step[1], k + step[2])
                if nb not in cell_base:
                    continue
                for a, b in local_pairs[ax]:
                    ga, gb = base + a, cell_base[nb] + b
                    L = np.linalg.norm(verts[ga] - verts[gb])
                    diff = abs(L - E) / E
                    if diff <= edge_length_tolerance:
                        periodic_edges.append((ga, gb))
                    else:
                        rejected.append({'pair': (ga, gb), 'length': L, 'target': E, 'diff_ratio': diff})

        conn_edges += periodic_edges
        all_edges.update(tuple(sorted(e)) for e in periodic_edges)
        print(f"[periodic] {nx}x{ny}x{nz} = {nx*ny*nz} units, pitch={np.round(pitch, 4)}, "
              f"{len(verts)} vertices, {len(periodic_edges)} inter-unit bonds ({len(rejected)} rejected)")

        out = {
            'vertices': verts, 'faces': faces, 'edges': sorted(all_edges),
            'components': components,
            'connection_edges': conn_edges, 'rejected_edges': rejected,
            'periodic_edges': periodic_edges, 'repeats': tuple(repeats),
            'target_edge_length': E, 'edge_length_tolerance': edge_length_tolerance,
            'merge_vertices': False,
        }

    for k in ('macro_t', 'micro_t', 'core_t', 'shell_t', 'connect_face_type'):
        if k in unit:
            out[k] = unit[k]
    return out
