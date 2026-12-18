# -*- coding: utf-8 -*-
# =================================== #
# ADD NEW MESHES & TOPOLOGIES HELPERS #
# =================================== #
# Helper functions for NEXHEDRA that let a user take a synthesized structure
# from the literature (an .xyz file), extract a polyhedral vertex/edge mesh
# from it, and register one or more topology "flavors" (Edge-connection /
# Face-connection / Hybrid) for use them in NEXHEDRA.
#
# This module only defines the building-block functions. For the full
# workflow strung together end to end, see the example notebook cell in
# examples/add_new_topology_from_xyz.ipynb.

import os
import re
import numpy as np
import py3Dmol
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from collections import Counter
from NEXHEDRA.stk_topogen import calculate_vertex_connections, categorize_vertices
from NEXHEDRA.composite_polyhedra import mesh_parser_from_path

__all__ = [
    "read_xyz_element_coords",
    "degree_map",
    "render_labeled_vertices",
    "apply_manual_overrides",
    "remove_vertices",
    "infer_faces_from_edges",
    "equalize_edge_lengths",
    "add_topology_entry",
    "reset_new_topologies",
]

# Accumulates topology entries across add_topology_entry() calls in a
# session. Call reset_new_topologies() to clear it (e.g. when starting a
# fresh structure / fresh output file).
_NEW_TOPOLOGIES = {}

####################################################################################################################
# ---- 1. Read the .xyz and pull out the {REF_ELEMENT_VERTEXES} coordinates ----
####################################################################################################################
def read_xyz_element_coords(path, element):
    """Extract the 3D coordinates of every atom of `element` from an .xyz file."""
    with open(path) as f:
        lines = f.readlines()
    body = lines[2:]  # skip the atom-count line + comment line
    coords = []
    for line in body:
        parts = line.split()
        if not parts:
            continue
        symbol = re.match(r"[A-Za-z]+", parts[0]).group(0)
        if symbol.capitalize() == element.capitalize():
            coords.append([float(parts[1]), float(parts[2]), float(parts[3])])
    return np.array(coords)


def degree_map(edges, n):
    """Return {vertex_index: degree} for a given edge set/list over n vertices."""
    deg = Counter()
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    return {i: deg.get(i, 0) for i in range(n)}


####################################################################################################################
# ---- 2. Render with labels so you can visually spot which vertices are wrong ----
####################################################################################################################
def render_labeled_vertices(vertices, edges, width=700, height=700):
    """py3Dmol view of vertices (labeled V0, V1, ...) and edges, for visual QC."""
    viewer = py3Dmol.view(width=width, height=height)
    viewer.setBackgroundColor("white")
    for idx, pos in enumerate(vertices):
        viewer.addSphere({"center": dict(x=pos[0], y=pos[1], z=pos[2]),
                           "radius": 0.07, "color": "blue"})
        viewer.addLabel(f"V{idx}", {
            "position": dict(x=pos[0], y=pos[1], z=pos[2]),
            "backgroundColor": "lightblue", "fontColor": "black", "fontSize": 12
        })
    for a, b in edges:
        pa, pb = vertices[a], vertices[b]
        viewer.addCylinder({"start": dict(x=pa[0], y=pa[1], z=pa[2]),
                             "end": dict(x=pb[0], y=pb[1], z=pb[2]),
                             "radius": 0.015, "color": "green", "fromCap": 1, "toCap": 1})
    viewer.zoomTo()
    viewer.show()


####################################################################################################################
# ---- 3. Manual override — only for the vertices the auto cutoff got wrong ----
####################################################################################################################
def apply_manual_overrides(edges, n_vertices):
    """
    Prompts only for vertex indices you choose to correct (e.g. mixed-topicity
    vertices the distance cutoff mis-detected). For each one, replaces ALL of
    its edges with the neighbor list you give — leaves every other vertex's
    auto-detected edges untouched.
    """
    edges = set(edges)
    raw = input(
        "\nVertex indices to manually correct (comma-separated, blank to accept auto edges as-is): "
    ).strip()
    if raw == "":
        return edges

    override_idxs = set(int(x.strip()) for x in raw.split(","))
    for i in override_idxs:
        # drop every existing edge touching this vertex
        edges = {e for e in edges if i not in e}
        while True:
            nbr_raw = input(
                f"  V{i}: full corrected neighbor list (comma-separated, "
                f"blank to isolate this vertex — no edges at all): "
            ).strip()
            if nbr_raw == "":
                neighbors = set()
                break
            try:
                neighbors = set(int(x.strip()) for x in nbr_raw.split(","))
                if any(not (0 <= n < n_vertices) for n in neighbors):
                    raise ValueError("index out of range")
                if i in neighbors:
                    raise ValueError("cannot bond a vertex to itself")
            except Exception as e:
                print(f"    Invalid input ({e}), try again e.g. 1,4,7")
                continue
            break
        for j in neighbors:
            edges.add(tuple(sorted((i, j))))

    deg = degree_map(edges, n_vertices)
    print(f"\n[corrected] vertex degree distribution: {dict(Counter(deg.values()))}")
    print(f"[corrected] per-vertex degree: {deg}")
    return edges

def remove_vertices(vertices, edges, n_vertices=None):
    """
    Prompts for vertex indices to delete entirely from the structure (e.g.
    spurious/duplicate atoms the .xyz reader picked up, or vertices that
    don't belong in the final polyhedron). Unlike apply_manual_overrides
    (which only edits an existing vertex's own edge list, e.g. to isolate
    it), this actually drops the row from `vertices` and renumbers every
    remaining vertex/edge index so the array stays a contiguous 0..n-1 --
    required by every downstream step (infer_faces_from_edges,
    equalize_edge_lengths, calculate_vertex_connections, ...), which all
    assume vertex i's position lives at vertices[i].

    Returns (new_vertices, new_edges, old_to_new). old_to_new maps every
    SURVIVING original index to its new index, so you can also remap any
    other per-vertex data (labels, element tags, etc.) you're tracking
    outside this module. Deleted indices are simply absent from it.
    """
    vertices = np.asarray(vertices, dtype=float)
    n = len(vertices) if n_vertices is None else n_vertices
    edges = set(tuple(sorted(e)) for e in edges)

    raw = input(
        "\nVertex indices to remove entirely (comma-separated, blank to keep all): "
    ).strip()
    if raw == "":
        return vertices, edges, {i: i for i in range(n)}

    to_remove = set(int(x.strip()) for x in raw.split(","))
    bad = {i for i in to_remove if not (0 <= i < n)}
    if bad:
        raise ValueError(f"Index out of range: {sorted(bad)}")

    kept = [i for i in range(n) if i not in to_remove]
    old_to_new = {old: new for new, old in enumerate(kept)}

    new_vertices = vertices[kept]
    new_edges = {
        (old_to_new[a], old_to_new[b])
        for a, b in edges
        if a not in to_remove and b not in to_remove
    }
    new_edges = set(tuple(sorted(e)) for e in new_edges)

    dropped_edges = len(edges) - len(new_edges)
    print(f"[remove_vertices] Removed {len(to_remove)} vertex(es): {sorted(to_remove)}")
    print(f"[remove_vertices] Dropped {dropped_edges} edge(s) touching them.")
    print(f"[remove_vertices] {len(kept)} vertices remain, renumbered 0..{len(kept)-1}.")
    deg = degree_map(new_edges, len(kept))
    print(f"[remove_vertices] new vertex degree distribution: {dict(Counter(deg.values()))}")

    return new_vertices, new_edges, old_to_new

####################################################################################################################
# ---- 4. Infer face topicity type by the neighboring not-edge-connected vertices ----
####################################################################################################################
def infer_faces_from_edges(vertices, edges, max_face_len=None):
    """
    Reconstructs polygonal faces purely from vertex positions + edge
    connectivity (no triangulation, no convex hull). At each vertex, edges
    are sorted angularly around the local outward normal (vertex - centroid);
    then each directed edge is traced forward by always continuing onto the
    NEXT edge in that rotation order at the arrival vertex, until the walk
    closes into a cycle — that cycle is one face. This is the standard
    half-edge / rotation-system face-tracing algorithm, generalized from
    planar DCEL meshes to a (roughly convex) closed polyhedral graph.

    Requires `edges` to already be topologically correct and closed (every
    edge belongs to exactly two faces) — i.e. run this AFTER your manual
    override / degree-check step, not on a rough auto-detected guess.
    """
    vertices = np.asarray(vertices, dtype=float)
    centroid = vertices.mean(axis=0)
    n = len(vertices)

    adj = {i: [] for i in range(n)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)

    ordered_adj = {}
    for v, neighbors in adj.items():
        normal = vertices[v] - centroid
        nlen = np.linalg.norm(normal)
        normal = normal / nlen if nlen > 1e-10 else np.array([0., 0., 1.])
        arbitrary = np.array([1., 0., 0.]) if abs(normal[0]) < 0.9 else np.array([0., 1., 0.])
        u = arbitrary - np.dot(arbitrary, normal) * normal
        u /= np.linalg.norm(u)
        w = np.cross(normal, u)

        def angle(nb, v=v, normal=normal, u=u, w=w):
            d = vertices[nb] - vertices[v]
            d_proj = d - np.dot(d, normal) * normal
            return np.arctan2(np.dot(d_proj, w), np.dot(d_proj, u))

        ordered_adj[v] = sorted(neighbors, key=angle)

    visited = set()
    faces = []
    for v in range(n):
        for w in ordered_adj[v]:
            if (v, w) in visited:
                continue
            face, cur_v, cur_w, guard = [], v, w, 0
            while guard < 2 * len(edges) + 5:
                guard += 1
                visited.add((cur_v, cur_w))
                face.append(cur_v)
                nbrs = ordered_adj[cur_w]
                idx = nbrs.index(cur_v)
                next_v = nbrs[(idx - 1) % len(nbrs)]
                cur_v, cur_w = cur_w, next_v
                if (cur_v, cur_w) == (v, w):
                    break
            else:
                print(f"[infer_faces] WARNING: trace from ({v},{w}) never closed — "
                      f"edges list is probably not a clean closed manifold.")
                continue
            if max_face_len is None or len(face) <= max_face_len:
                faces.append(face)

    # ---- sanity check: Euler's formula V - E + F = 2 for a closed polyhedron ----
    V, E, F = n, len(edges), len(faces)
    euler = V - E + F
    print(f"[infer_faces] V={V} E={E} F={F} -> Euler characteristic V-E+F={euler} "
          f"({'OK, closed manifold' if euler == 2 else 'MISMATCH — check edges for errors'})")
    return faces


####################################################################################################################
# ---- 5. Equalize edge lengths, preserving overall vertex disposition ----
####################################################################################################################
def equalize_edge_lengths(vertices, edges, target_length=None, reg_weight=0.05, maxiter=500):
    """Nudge vertices via L-BFGS-B so all edges approach a common target length,
    regularized against the original positions so overall shape is preserved."""
    verts0 = np.asarray(vertices, dtype=float)
    n = len(verts0)

    edges = sorted(tuple(sorted(e)) for e in edges)  # normalize: set/list of tuples -> sorted list
    if not edges:
        raise ValueError("edges is empty — did you call this before building/correcting the edge list?")
    edges_arr = np.array(edges)

    lengths0 = np.linalg.norm(verts0[edges_arr[:, 0]] - verts0[edges_arr[:, 1]], axis=1)
    if target_length is None:
        target_length = float(np.mean(lengths0))

    def objective(x):
        v = x.reshape(n, 3)
        d = v[edges_arr[:, 0]] - v[edges_arr[:, 1]]
        lengths = np.linalg.norm(d, axis=1)
        edge_term = np.sum((lengths - target_length) ** 2)
        reg_term = reg_weight * np.sum((v - verts0) ** 2)
        return edge_term + reg_term

    res = minimize(objective, verts0.flatten(), method='L-BFGS-B',
                    options={'maxiter': maxiter})
    v_opt = res.x.reshape(n, 3)

    lengths_opt = np.linalg.norm(v_opt[edges_arr[:, 0]] - v_opt[edges_arr[:, 1]], axis=1)
    print(f"[equalize] target={target_length:.4f} | "
          f"before: mean={lengths0.mean():.4f} std={lengths0.std():.4f} | "
          f"after:  mean={lengths_opt.mean():.4f} std={lengths_opt.std():.4f} "
          f"(optimizer converged: {res.success})")
    return v_opt


####################################################################################################################
# ---- 6. Auto-generate Graphs-dict entries from report_graph_metadata logic ----
####################################################################################################################
def reset_new_topologies():
    """Clear the accumulated _NEW_TOPOLOGIES dict — call this when starting
    a fresh structure / a fresh output_file, so old entries don't bleed into
    the new file."""
    _NEW_TOPOLOGIES.clear()


def _contiguous_ranges_src(indices):
    """Same contiguity check report_graph_metadata uses, but returns
    Python SOURCE TEXT ('list(range(a, b))' or a raw list literal)
    instead of a printed string."""
    idxs = sorted(indices)
    if idxs == list(range(idxs[0], idxs[-1] + 1)):
        return f"list(range({idxs[0]}, {idxs[-1] + 1}))"
    return repr(idxs)


def _face_filter_src(topology_type, exclude_faces=None):
    """Mirrors the three face_filter shapes already used across Graphs
    entries in Topologies.py, keyed by topology_type."""
    if topology_type == "Edge-connection":
        return "lambda i, face: False"
    if topology_type == "Face-connection":
        if exclude_faces:
            return f"lambda i, face, ef={exclude_faces!r}: len(face) not in ef"
        return "lambda i, face: True"
    if topology_type == "Hybrid":
        return "None"
    raise ValueError(f"Unsupported topology_type for face_filter: {topology_type}")


def add_topology_entry(
    entry_name, json_path, topology_type,
    exclude_faces=None, included_face_sizes=None,
    output_file="newTopologies.py",
):
    """
    Runs the SAME two-pass categorize_vertices logic as
    report_graph_metadata (from stk_topogen.py) against json_path, then
    assembles + accumulates a full Graphs-style dict entry keyed by
    `entry_name`, and rewrites `output_file` as a standalone
    'NewMeshes = {...}' module you can import alongside Topologies.py.

    Entries accumulate across calls (module-level _NEW_TOPOLOGIES) so you
    can build up several topology variants of the same/different structures
    into one output_file. Call reset_new_topologies() to start clean.
    """
    t_name = os.path.splitext(os.path.basename(json_path))[0]
    vG, fG, eG = mesh_parser_from_path(json_path)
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

    # identical two-pass pattern to report_graph_metadata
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

    _NEW_TOPOLOGIES[entry_name] = {
        "t": t_name,
        "topology_type": topology_type,
        "exclude_faces": exclude_faces,
        "included_face_sizes": included_face_sizes if topology_type == "Hybrid" else None,
        "tags": list(used.keys()),
        "max_components": {k: len(v) for k, v in used.items()},
        "allowed_indices": {k: sorted(v) for k, v in used.items()},
        "face_filter_src": _face_filter_src(topology_type, exclude_faces),
    }

    _write_new_topologies_file(output_file)
    print(f"[add_topology_entry] Added '{entry_name}' ({topology_type}) -> {output_file}")


def _write_new_topologies_file(output_file):
    lines = ["NewMeshes = {\n"]
    for name, e in _NEW_TOPOLOGIES.items():
        tags_src = ", ".join(f'"{k}": "{k}"' for k in e["tags"])
        mc_src = "{" + ", ".join(f'"{k}": {v}' for k, v in e["max_components"].items()) + "}"
        ai_src = "{" + ", ".join(
            f'"{k}": {_contiguous_ranges_src(v)}' for k, v in e["allowed_indices"].items()
        ) + "}"

        lines.append(f'    "{name}": {{\n')
        lines.append(f'        "t": "{e["t"]}", {tags_src}, "topology_type": "{e["topology_type"]}",\n')
        lines.append(f'        "exclude_faces": {e["exclude_faces"]!r},\n')
        if e["included_face_sizes"] is not None:
            lines.append(f'        "included_face_sizes": {e["included_face_sizes"]!r},\n')
        lines.append(f'        "max_components": {mc_src},\n')
        lines.append(f'        "allowed_indices": {ai_src},\n')
        lines.append('        "html_creation": {\n')
        lines.append(f'            "name": "{e["t"]}",\n')
        lines.append(f'            "face_filter": {e["face_filter_src"]}\n')
        lines.append('        }\n')
        lines.append('    },\n')
    lines.append("}\n")

 
    out_dir = os.path.dirname(output_file)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_file, "w") as f:
        f.writelines(lines)