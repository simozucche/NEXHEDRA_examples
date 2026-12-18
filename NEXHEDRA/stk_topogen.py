# -*- coding: utf-8 -*-
# ======================================== #
# POLYHEDRAL STK GRAPH TOPOLOGY GENERATION #
# ======================================== #

import re
import os
import numpy as np
import json
from collections import Counter
import stk
from types import SimpleNamespace
from stk.molecular.topology_graphs.cage import Cage
from stk.molecular.topology_graphs.cage.vertices import NonLinearVertex, LinearVertex

######################################################################################################################################################

def resolve_polyhedron_json_folder(name, script_dir=None):
    """
    Return the folder ('polyhedral_meshes' or 'custom_polyhedra_meshes')
    that actually contains '<name>.json', checking regular first then
    custom, or None if it exists in neither. `script_dir` defaults to the
    directory this module lives in.
    """
    if script_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
 
    candidates = [
        os.path.join(script_dir, "polyhedral_meshes"),
        os.path.join(script_dir, "custom_polyhedral_meshes"),
    ]
    for folder in candidates:
        if os.path.isfile(os.path.join(folder, f"{name}.json")):
            return folder
    return None
 
 
# Custom function to retrieve polyhedron mesh data
def mesh_parser(name):
    script_dir = os.path.dirname(os.path.abspath(__file__))

    folder = resolve_polyhedron_json_folder(name, script_dir)
    if folder is None:
        raise FileNotFoundError(
            f"No JSON found for topology '{name}' in either "
            f"'{os.path.join(script_dir, 'polyhedral_meshes')}' or "
            f"'{os.path.join(script_dir, 'custom_polyhedral_meshes')}'."
        )
    local_path = os.path.join(folder, f"{name}.json")

    with open(local_path, "r") as f:
        data = json.load(f)

    constants = data.get("constants", {})

    def _resolve(expr_str):
        """Substitute named constants then evaluate the coordinate expression."""
        expr = expr_str.strip()
        for const_name, const_val in constants.items():
            expr = re.sub(r'\b' + re.escape(const_name) + r'\b', str(const_val), expr)
        return float(eval(expr))          # safe: local trusted files only

    # Vertices — sort by numeric suffix so V0 < V1 < ... < V13
    vP = []
    for v_key in sorted(data["vertexes"].keys(), key=lambda k: int(k[1:])):
        vP.append(tuple(_resolve(c) for c in data["vertexes"][v_key]))

    # ------------------------------------------------------------------
    # CRITICAL: recenter on the polyhedron's own centroid.
    #
    # stk's built-in cage vertex classes (LinearVertex in particular,
    # see stk/_internal/topology_meshes/cage/vertices.py) compute a
    # ditopic linker's twist using the vertex's ABSOLUTE position as a
    # stand-in for "local outward direction" (target=self._position,
    # not self._position - cage_centroid). This is an unstated
    # precondition of every built-in stk cage topology: vertex
    # coordinates must already be given relative to the cage's own
    # center. Source JSONs that aren't pre-centered (e.g. composite/
    # core-shell exports) silently violate this and cause every
    # ditopic linker's twist to be biased toward one fixed direction
    # in space (the centroid's offset from the origin) instead of its
    # own true local outward direction -- producing linkers that look
    # fine on one side of the cage and backwards on the other.
    #
    # This is a no-op for already-centered data (e.g. dmccooey.com
    # sources), so it's always safe to apply unconditionally here.
    # ------------------------------------------------------------------
    vP_arr = np.array(vP, dtype=float)
    centroid = vP_arr.mean(axis=0)
    vP = [tuple(row) for row in (vP_arr - centroid)]

    # Faces — already plain integer lists in JSON
    fP = [tuple(face) for face in data["faces"]]

    eP = [tuple(e) for e in data.get("edges", [])]

    return vP, fP, eP

######################################################################################################################################################

def calculate_centroids(vertices, faces):
    """Calculate centroids of the faces given by indices in 'faces'."""
    centroids = []
    for face in faces:
        # Assuming 'face' is a list of vertex indices, get the vertices and calculate the mean
        vertices_in_face = np.array([vertices[i] for i in face])
        centroid = np.mean(vertices_in_face, axis=0)
        centroids.append(centroid)
    return centroids

######################################################################################################################################################

def calculate_vertex_connections(vG, fGNW, topology_type, vertex_type_order=None, extra_edges=None, **kwargs):

    vG = np.array(vG)
    pairs = []

    # Centroid of the whole polyhedron
    centroid = np.mean(vG, axis=0)
    FACE_PUSH_DISTANCE = kwargs.get("face_push_distance", 0.1)  # Ã or units of your coords

    def _face_normal_outward(face_verts):
        """
        Compute the unit normal of the plane defined by face_verts,
        oriented to point away from the polyhedron centroid.
        Uses Newell's method â robust for non-planar/asymmetric faces.
        """
        n = len(face_verts)
        normal = np.zeros(3)
        for i in range(n):
            vi = face_verts[i]
            vj = face_verts[(i + 1) % n]
            normal[0] += (vi[1] - vj[1]) * (vi[2] + vj[2])
            normal[1] += (vi[2] - vj[2]) * (vi[0] + vj[0])
            normal[2] += (vi[0] - vj[0]) * (vi[1] + vj[1])

        norm = np.linalg.norm(normal)
        if norm < 1e-10:
            # Degenerate face â fall back to centroid-to-centroid direction
            face_centroid = np.mean(face_verts, axis=0)
            fallback = face_centroid - centroid
            fn = np.linalg.norm(fallback)
            return fallback / fn if fn > 1e-10 else np.array([0., 0., 1.])

        normal /= norm

        # Orient outward: dot with (face_centroid - polyhedron_centroid) must be > 0
        face_centroid = np.mean(face_verts, axis=0)
        if np.dot(normal, face_centroid - centroid) < 0:
            normal = -normal

        return normal

    def _push_centroid(face_verts, raw_centroid):
        """
        Push raw_centroid outward along the face normal by FACE_PUSH_DISTANCE.
        The result stays at the face centroid in-plane and moves perpendicularly.
        """
        normal = _face_normal_outward(face_verts)
        return raw_centroid + normal * FACE_PUSH_DISTANCE

    if topology_type == "Face-connection":
        raw_centroids = calculate_centroids(vG, fGNW)
        # Filter by face size and compute pushed centroids
        filtered = [
            (np.array(mp), face)
            for mp, face in zip(raw_centroids, fGNW)
            if len(face) in {3, 4, 5, 6, 7, 8, 9, 10, 11, 12}
        ]
        raw_centroids_filtered = [mp for mp, _ in filtered]
        faces_filtered         = [face for _, face in filtered]

        centroids = [
            _push_centroid(vG[list(face)], mp)
            for mp, face in zip(raw_centroids_filtered, faces_filtered)
        ]
        centroids_arr = np.array(centroids)
        vPos = np.vstack([vG, centroids_arr])

        for mid_local_idx, (raw_mp, face) in enumerate(zip(raw_centroids_filtered, faces_filtered)):
            mid_global_idx = len(vG) + mid_local_idx
            face_verts = vG[list(face)]
            # Sort by distance to raw (un-pushed) centroid â stable for asymmetric faces
            dists = np.linalg.norm(face_verts - raw_mp, axis=1)
            sorted_face = [face[i] for i in np.argsort(dists)]
            for v_idx in sorted_face:
                pairs.append((v_idx, mid_global_idx))

    elif topology_type == "Edge-connection":
        raw_edges = []
        for face in fGNW:
            for i in range(len(face)):
                raw_edges.append((face[i], face[(i + 1) % len(face)]))
        if extra_edges:
            raw_edges.extend(extra_edges)
   
        edges = list({tuple(sorted(e)) for e in raw_edges})
        
        centroids = [np.mean([vG[e[0]], vG[e[1]]], axis=0) for e in edges]
        centroids_arr = np.array(centroids)
        vPos = np.vstack([vG, centroids_arr])

        vertex_priority = {}
        if vertex_type_order is not None:
            for priority, index_set in enumerate(vertex_type_order):
                for idx in index_set:
                    vertex_priority[idx] = priority
        else:
            for idx in range(len(vG)):
                vertex_priority[idx] = 0

        for i, (v1, v2) in enumerate(edges):
            mid_global_idx = len(vG) + i
            p1 = vertex_priority.get(v1, 999)
            p2 = vertex_priority.get(v2, 999)

            if p1 < p2:
                pairs.append((v1, mid_global_idx))
                pairs.append((v2, mid_global_idx))
            elif p2 < p1:
                pairs.append((v2, mid_global_idx))
                pairs.append((v1, mid_global_idx))
            else:
                pt1, pt2 = vG[v1], vG[v2]
                mid_pt = centroids[i]
                if np.linalg.norm(pt1 - mid_pt) <= np.linalg.norm(pt2 - mid_pt):
                    pairs.append((v1, mid_global_idx))
                    pairs.append((v2, mid_global_idx))
                else:
                    pairs.append((v2, mid_global_idx))
                    pairs.append((v1, mid_global_idx))

    elif topology_type == "Direct-connection":
        # ----------------------------------------------------------------- #
        # Direct vertex-to-vertex Edge-connection: no l2 linker / midpoint  #
        # node is inserted. Vertices bond directly to each other along the #
        # polyhedron's own edges (derived from the faces, deduplicated).   #
        # ----------------------------------------------------------------- #
        raw_edges = []
        for face in fGNW:
            for i in range(len(face)):
                raw_edges.append((face[i], face[(i + 1) % len(face)]))
        if extra_edges:
            raw_edges.extend(extra_edges)
   
        edges = list({tuple(sorted(e)) for e in raw_edges})
        
        vPos = vG.copy()
        centroids = []  # no centroids created in direct mode

        vertex_priority = {}
        if vertex_type_order is not None:
            for priority, index_set in enumerate(vertex_type_order):
                for idx in index_set:
                    vertex_priority[idx] = priority
        else:
            for idx in range(len(vG)):
                vertex_priority[idx] = 0

        for (v1, v2) in edges:
            p1 = vertex_priority.get(v1, 999)
            p2 = vertex_priority.get(v2, 999)
            if p1 <= p2:
                pairs.append((v1, v2))
            else:
                pairs.append((v2, v1))

    elif topology_type == "Hybrid":
        included_face_sizes = kwargs.get("included_face_sizes", {3})

        included_faces = [f for f in fGNW if len(f) in included_face_sizes]
        inter_edges = get_inter_face_edges(vG, fGNW, included_face_sizes)
        cross_edges, excluded_only_vertices = get_cross_face_edges(vG, fGNW, included_face_sizes)
        excluded_edges, _ = get_excluded_face_edges(vG, fGNW, included_face_sizes)

        # Face centroids: push outward along face normal
        raw_face_centroids = [np.mean(vG[list(f)], axis=0) for f in included_faces]
        face_centroids     = [
            _push_centroid(vG[list(face)], mp)
            for face, mp in zip(included_faces, raw_face_centroids)
        ]

        # Edge centroids: no pushing â lie on polyhedron edges
        edge_centroids     = [np.mean([vG[e[0]], vG[e[1]]], axis=0) for e in inter_edges]
        cross_centroids    = [np.mean([vG[e[0]], vG[e[1]]], axis=0) for e in cross_edges]
        excluded_centroids = [np.mean([vG[e[0]], vG[e[1]]], axis=0) for e in excluded_edges]

        centroids = face_centroids + edge_centroids + cross_centroids + excluded_centroids
        vPos = np.vstack([vG, np.array(centroids)]) if centroids else vG.copy()

        face_offset     = len(vG)
        edge_offset     = face_offset  + len(included_faces)
        cross_offset    = edge_offset  + len(inter_edges)
        excluded_offset = cross_offset + len(cross_edges)

        pairs = []

        # Face-connection pairs â sort by distance to raw (un-pushed) centroid
        for f_idx, (face, raw_mp) in enumerate(zip(included_faces, raw_face_centroids)):
            mid_global = face_offset + f_idx
            for v_idx in face:
                pairs.append((v_idx, mid_global))

        vertex_priority = {}
        if vertex_type_order is not None:
            for priority, index_set in enumerate(vertex_type_order):
                for idx in index_set:
                    vertex_priority[idx] = priority
        else:
            for idx in range(len(vG)):
                vertex_priority[idx] = 0

        for e_idx, (v1, v2) in enumerate(inter_edges):
            mid_global = edge_offset + e_idx
            p1 = vertex_priority.get(v1, 999)
            p2 = vertex_priority.get(v2, 999)
            if p1 < p2:
                pairs.append((v1, mid_global))
                pairs.append((v2, mid_global))
            elif p2 < p1:
                pairs.append((v2, mid_global))
                pairs.append((v1, mid_global))
            else:
                pt1, pt2 = vG[v1], vG[v2]
                mid_pt = edge_centroids[e_idx]
                if np.linalg.norm(pt1 - mid_pt) <= np.linalg.norm(pt2 - mid_pt):
                    pairs.append((v1, mid_global))
                    pairs.append((v2, mid_global))
                else:
                    pairs.append((v2, mid_global))
                    pairs.append((v1, mid_global))

        for c_idx, (v1, v2) in enumerate(cross_edges):
            mid_global = cross_offset + c_idx
            if v1 in excluded_only_vertices:
                pairs.append((v1, mid_global))
                pairs.append((v2, mid_global))
            else:
                pairs.append((v2, mid_global))
                pairs.append((v1, mid_global))

        for x_idx, (v1, v2) in enumerate(excluded_edges):
            mid_global = excluded_offset + x_idx
            pt1, pt2 = vG[v1], vG[v2]
            mid_pt = excluded_centroids[x_idx]
            if np.linalg.norm(pt1 - mid_pt) <= np.linalg.norm(pt2 - mid_pt):
                pairs.append((v1, mid_global))
                pairs.append((v2, mid_global))
            else:
                pairs.append((v2, mid_global))
                pairs.append((v1, mid_global))

    else:
        raise ValueError(f"Unknown topology_type: '{topology_type}'. "
                         f"Choose 'Face-connection', 'Edge-connection', 'Direct-connection', or 'Hybrid'.")

    pairs_flat = [item for sublist in pairs for item in sublist]
    vCon = Counter(pairs_flat)
    vCon_sorted = sorted(vCon.items())

    return vPos, vCon_sorted, pairs, centroids

######################################################################################################################################################

def categorize_vertices(vG, vPos, vCon):
    """
    Returns a dict {"c2": [...], "c3": [...], ..., "c12": [...],
                    "l2": [...], "l3": [...], ..., "l12": [...]}
    -- vertex index lists bucketed by connection count (2-12) and by
    whether the vertex is an original polyhedron vertex ("c*") or a
    generated midpoint/centroid ("l*").

    Using a dict instead of a 22-way positional return/unpack removes
    the entire class of count-mismatch / line-continuation bugs that
    came from keeping 22 names in sync by position across four call
    sites -- add a topicity by adding one key, nothing to recount.
    """
    vG = np.array(vG)
    vPos = np.array(vPos)
    vPos = np.round(vPos, 5)
    vG = np.round(vG, 5)

    vCon_dict = dict(vCon)

    TOPICITIES = range(2, 13)  # 2..12
    buckets = {f"c{n}": [] for n in TOPICITIES}
    buckets.update({f"l{n}": [] for n in TOPICITIES})

    for i in range(len(vPos)):
        pos = vPos[i]
        conn = vCon_dict.get(i, 0)
        if conn not in TOPICITIES:
            continue  # 0/1/13+ connections: not a valid c*/l* bucket

        is_original = any(np.all(pos == vG_elem) for vG_elem in vG)
        key = f"{'c' if is_original else 'l'}{conn}"
        buckets[key].append(i)

    return buckets

######################################################################################################################################################

def get_inter_face_edges(vG, fG, included_face_sizes):
    """
    Returns edges (sorted vertex-index pairs) that connect vertices
    belonging to two *different* included-face neighborhoods,
    but are NOT themselves edges of any included face.
    
    Works for any combination of face sizes (3, 4, 5, 6...).
    
    Parameters:
        vG: array of vertex positions
        fG: list of all faces (as vertex index tuples)
        included_face_sizes: set/list of face sizes to treat as Face-connection
                             e.g. {3}, {4}, {3, 4}, {5, 6} etc.
    """
    included_face_sizes = set(included_face_sizes)
    included_faces = [f for f in fG if len(f) in included_face_sizes]

    # Vertices that belong to at least one included face
    included_vertices = set()
    for f in included_faces:
        included_vertices.update(f)

    # Edges that are part of an included face (intra-face edges)
    intra_face_edges = set()
    for f in included_faces:
        for i in range(len(f)):
            e = tuple(sorted((f[i], f[(i + 1) % len(f)])))
            intra_face_edges.add(e)

    # All edges in the full polyhedron
    all_edges = set()
    for face in fG:
        for i in range(len(face)):
            e = tuple(sorted((face[i], face[(i + 1) % len(face)])))
            all_edges.add(e)

    # Inter-face edges: both endpoints in included vertices,
    # but edge itself is NOT an intra-face edge
    inter_face_edges = [
        e for e in all_edges
        if e[0] in included_vertices
        and e[1] in included_vertices
        and e not in intra_face_edges
    ]
    return inter_face_edges

######################################################################################################################################################

def get_cross_face_edges(vG, fG, included_face_sizes):
    """
    Returns edges connecting vertices that belong ONLY to excluded faces
    (e.g. pentagon-only vertices like V0, V1) to vertices that belong
    to included faces (square-corner vertices).
    These become the linker connections between c-type nodes in Hybrid topology.
    """
    included_face_sizes = set(included_face_sizes)
    included_faces  = [f for f in fG if len(f) in included_face_sizes]
    excluded_faces  = [f for f in fG if len(f) not in included_face_sizes]

    included_vertices     = set(v for f in included_faces for v in f)
    excluded_only_vertices = set(v for f in excluded_faces for v in f) - included_vertices

    all_edges = set()
    for face in fG:
        for i in range(len(face)):
            e = tuple(sorted((face[i], face[(i + 1) % len(face)])))
            all_edges.add(e)

    # Edges with one endpoint exclusively in excluded faces, one in included faces
    cross_edges = [
        e for e in all_edges
        if (e[0] in excluded_only_vertices and e[1] in included_vertices)
        or (e[1] in excluded_only_vertices and e[0] in included_vertices)
    ]
    return cross_edges, excluded_only_vertices

######################################################################################################################################################

def get_excluded_face_edges(vG, fG, included_face_sizes):
    """
    Returns edges where BOTH endpoints belong exclusively to excluded faces
    (e.g. c3-to-c3 connections that need an l2 linker between them).
    """
    included_face_sizes = set(included_face_sizes)
    included_faces  = [f for f in fG if len(f) in included_face_sizes]
    excluded_faces  = [f for f in fG if len(f) not in included_face_sizes]

    included_vertices      = set(v for f in included_faces for v in f)
    excluded_only_vertices = set(v for f in excluded_faces for v in f) - included_vertices

    all_edges = set()
    for face in fG:
        for i in range(len(face)):
            e = tuple(sorted((face[i], face[(i + 1) % len(face)])))
            all_edges.add(e)

    excluded_face_edges = [
        e for e in all_edges
        if e[0] in excluded_only_vertices
        and e[1] in excluded_only_vertices
    ]
    return excluded_face_edges, excluded_only_vertices

######################################################################################################################
# GEOMETRIC PRE-ALIGNMENT

def get_i_vectors(bb_source) -> np.ndarray:
    """
    Return (N_i, 3) array of unit vectors from the building-block
    centroid toward every At atom (functional-group markers).

    Parameters
    ----------
    bb_source : str                path to a .mol file
                stk.BuildingBlock  already-loaded object
    """
    bb       = stk.BuildingBlock.init_from_file(bb_source) if isinstance(bb_source, str) else bb_source
    pos      = bb.get_position_matrix()
    centroid = pos.mean(axis=0)
    vecs = []
    for atom in bb.get_atoms():
        if atom.get_atomic_number() == 85:          # At
            d = pos[atom.get_id()] - centroid
            n = np.linalg.norm(d)
            if n > 1e-10:
                vecs.append(d / n)
    return np.array(vecs) if vecs else np.empty((0, 3))


def project_onto_plane(vecs: np.ndarray, normal: np.ndarray) -> np.ndarray:
    """
    Project (N, 3) row-vectors onto the plane perpendicular to `normal`,
    then renormalise each row.  Zero-length projections are left as-is.
    """
    proj  = vecs - np.outer(vecs @ normal, normal)
    norms = np.linalg.norm(proj, axis=1, keepdims=True)
    norms = np.where(norms < 1e-10, 1.0, norms)
    return proj / norms


def compute_best_vertex_alignments(
    vPos,
    pairs,
    target_vertex_ids,          # all vertex IDs to optimise (c2 + c3 + c4  combined)
    vertex_bb,                  # str | stk.BuildingBlock | dict {v_id: str|BB}
    n_original_vertices: int,
) -> dict:
    """
    For every target topology vertex, choose the vertex_alignments integer
    that maximises the angular agreement between the building block's
    in-plane At directions and the in-plane directions toward its
    connected linker centroids.

    How it works
    ------------
    For vertex v with outward normal n^:
      1. Project the vectors (v ? each connected node) onto the plane ? n^.
      2. Project the BB's At unit-vectors onto the plane ? (mean-At direction),
         which is the proxy for the BB primary axis stk aligns with n^.
      3. Try all k cyclic assignments of At_0 ? edge_j and keep the one
         with the highest total dot-product (best directional match).

    Returns
    -------
    va : dict  vertex_id ? global_edge_index
         The global edge index is the index of the tuple in `pairs` whose
         direction best matches the building block's first At vector.
         stk uses this integer as the alignment reference.
    """
    vPos          = np.array(vPos)
    cage_centroid = vPos[:n_original_vertices].mean(axis=0)

    # Normalise vertex_bb to a per-vertex dict
    if not isinstance(vertex_bb, dict):
        vertex_bb = {v: vertex_bb for v in target_vertex_ids}

    # Build adjacency: v_id ? [(global_edge_idx, neighbour_v_id), ...]
    adj: dict = {}
    for e_idx, (v1, v2) in enumerate(pairs):
        adj.setdefault(v1, []).append((e_idx, v2))
        adj.setdefault(v2, []).append((e_idx, v1))

    va = {v_id: 0 for v_id in range(len(vPos))}    # default for every node

    for v_id in target_vertex_ids:
        bb_src     = vertex_bb.get(v_id)
        neighbours = adj.get(v_id, [])
        if bb_src is None or not neighbours:
            continue

        # -- outward vertex normal -----------------------------------------
        normal = vPos[v_id] - cage_centroid
        n_len  = np.linalg.norm(normal)
        normal = normal / n_len if n_len > 1e-10 else np.array([0., 0., 1.])

        # -- in-plane directions toward each connected node ----------------
        nb_vecs = np.array([vPos[nb] - vPos[v_id] for _, nb in neighbours])
        edge_ip = project_onto_plane(nb_vecs, normal)          # (k, 3)
        k       = len(neighbours)

        # -- in-plane I directions ----------------------------------------
        try:
            i_vecs = get_i_vectors(bb_src)
        except Exception as exc:
            print(f"[alignment] Skipping vertex {v_id}: {exc}")
            continue
        if i_vecs.size == 0:
            continue

        avg_i  = i_vecs.mean(axis=0)
        avg_n   = np.linalg.norm(avg_i)
        bb_axis = avg_i / avg_n if avg_n > 1e-10 else np.array([0., 0., 1.])
        i_ip   = project_onto_plane(i_vecs, bb_axis)         # (n_i, 3)
        n_i    = len(i_ip)

        # -- score all k cyclic alignments, keep the winner ----------------
        use_n      = min(k, n_i)
        best_score = -np.inf
        best_local = 0
        for local_j in range(k):
            score = sum(
                float(i_ip[fg % n_i] @ edge_ip[(local_j + fg) % k])
                for fg in range(use_n)
            )
            if score > best_score:
                best_score, best_local = score, local_j

        # stk vertex_alignments takes the *global edge index* (index in `pairs`)
        va[v_id] = best_local

    return va

######################################################################################################################################################

def build_cage_factory(t, topology_type, exclude_faces=None, included_face_sizes=None):
    """
    Compute a polyhedron's geometry & connectivity once, and return a
    factory whose `.build(scaling_factor, **building_blocks)` constructs a
    fresh stk.ConstructedMolecule directly in memory for any scaling factor.

    Replaces the old pattern of writing a scaled .py module per iteration
    and importlib-reimporting it. A Python `class` statement is just sugar
    for `type(name, bases, namespace)`, so the Cage subclass is built the
    same way stk would build it from a file — just without the file.

    NOTE: only for topologies generated via mesh_parser(). Custom
    topologies (hand-authored geometry in custom_meshes/) still
    use the legacy file-based path.
    """
    vG, fG, eG = mesh_parser(t)
    vG = np.array(vG)

    if topology_type == "Face-connection":
        fGNW = [face for face in fG if len(face) not in (exclude_faces or [])]
    elif topology_type in ("Edge-connection", "Direct-connection", "Hybrid"):
        fGNW = fG
    else:
        raise ValueError(
            "Wrong type chosen, choose 'Face-connection', 'Edge-connection', "
            "'Direct-connection', or 'Hybrid'."
        )

    hybrid_kwargs = (
        {"included_face_sizes": included_face_sizes}
        if (topology_type == "Hybrid" and included_face_sizes) else {}
    )

    # Two-pass, mirroring generate_stk_template: first pass to categorize
    # vertices, second pass with vertex_type_order for stable priority
    # ordering at shared-priority edges.
    vPos, vCon, pairs, _ = calculate_vertex_connections(
        vG, fGNW, topology_type, extra_edges=eG, **hybrid_kwargs)      # no vertex_type_order here
    cats = categorize_vertices(vG, vPos, vCon)
    vertex_type_order = [
        cats[k] for k in ("c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12", "c2")
        if cats[k]
    ]

    vPos, vCon, pairs, _ = calculate_vertex_connections(
        vG, fGNW, topology_type, vertex_type_order=vertex_type_order, extra_edges=eG, **hybrid_kwargs)

    vCon_dict = dict(vCon)
    base_positions = np.round(vPos, 5)
    n_vertices = len(base_positions)
    is_linear = [vCon_dict.get(i, 0) == 2 for i in range(n_vertices)]

    class_name = f"{re.sub(r'\d+$', '', t)}_dynamic"

    def build(scaling_factor, **building_blocks):
        from NEXHEDRA.user_data import load_building_block_safe
        scaled = base_positions * float(scaling_factor)

        vertex_prototypes = tuple(
            (LinearVertex if is_linear[i] else NonLinearVertex)(
                id=i, position=scaled[i].tolist()
            )
            for i in range(n_vertices)
        )
        edge_prototypes = tuple(
            stk.Edge(id=i, vertex1=vertex_prototypes[v1], vertex2=vertex_prototypes[v2])
            for i, (v1, v2) in enumerate(pairs)
        )

        CageClass = type(class_name, (Cage,), {
            "_vertex_prototypes": vertex_prototypes,
            "_edge_prototypes": edge_prototypes,
        })

        # Expand kwargs, but ALSO remember which category tag ("c5","c6",
        # "l2", ...) each expanded key belongs to, so we can trace every
        # atom back to its physical fragment TYPE (not just its molecule
        # object identity, which is shared across every placement of the
        # same fragment).
        expanded    = {}
        tag_of_key  = {}
        for tag, block_list in building_blocks.items():
            if isinstance(block_list, list):
                for i, item in enumerate(block_list):
                    key = f"{tag}_{i}"
                    tag_of_key[key] = tag
                    if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], list):
                        expanded[key] = (item[0], tuple(item[1]))
                    elif isinstance(item, tuple):
                        expanded[key] = item[0]
                    else:
                        expanded[key] = item
            else:
                tag_of_key[tag] = tag
                expanded[tag] = block_list

        bb          = {}
        bb_category = {}  
        vertex_bb   = {}
        
        for key, val in expanded.items():
            if isinstance(val, stk.BuildingBlock):
                mol, indices = val, None
            elif isinstance(val, str):
                mol, indices = load_building_block_safe(val), None
            elif isinstance(val, tuple):
                mol, indices = val
                if isinstance(mol, str):
                    mol = stk.BuildingBlock.init_from_file(mol)
            else:
                raise ValueError(f"Unsupported input type for {key}: {type(val)}")
            bb[mol] = indices
            bb_category[id(mol)] = tag_of_key.get(key, key)

            if indices:                     
                for v_id in indices:
                    vertex_bb[v_id] = mol

        va = compute_best_vertex_alignments(  
            vPos=scaled,
            pairs=pairs,
            target_vertex_ids=list(vertex_bb.keys()),
            vertex_bb=vertex_bb,
            n_original_vertices=len(vG),
        )

        cage = stk.ConstructedMolecule(
            CageClass(building_blocks=bb, vertex_alignments=va)
        )

        # ------------------------------------------------------------------
        # Authoritative, collision-proof residue tagging straight from STK.
        #
        # AtomInfo.get_building_block_id() is a unique integer PER PLACED
        # INSTANCE of a building block (i.e. per physical vertex/linker in
        # the assembled cage) -- exactly the "residue" boundary we need.
        # AtomInfo.get_building_block() returns the original BuildingBlock
        # python object, which we already mapped to its category tag above.
        #
        # This replaces atom-name/sequence matching entirely: it can never
        # mis-tag or split a residue, no matter how many distinct fragment
        # types are mixed, how many instances of each there are, or how
        # symmetric/repetitive the atom-name patterns happen to be.
        # ------------------------------------------------------------------
        atom_categories = [None] * cage.get_num_atoms()
        for atom_info in cage.get_atom_infos():
            atom_id        = atom_info.get_atom().get_id()
            instance_id    = atom_info.get_building_block_id()
            mol_obj        = atom_info.get_building_block()
            category       = bb_category.get(id(mol_obj), "UNK")
            atom_categories[atom_id] = (category, instance_id)

        return cage, atom_categories

    return SimpleNamespace(
        build=build,
        n_vertices=n_vertices,
        pairs=pairs,
        vertex_categories=cats,
        class_name=class_name,
    )

######################################################################################################################################################

def generate_stk_template(
    t,
    output_dir,
    topology_type=None,
    exclude_faces=None,
    vertex_indices_map=None,
    linker_indices_map=None,
    vertex_fragment_index_map=None,  
    linker_fragment_index_map=None, 
    included_face_sizes=None,
    **kwargs                          
):
    """
    Generate a topology mesh file for a given polyhedron.
    
    Parameters:
        t (str): Name of the polyhedron.
        output_dir (str): Folder to save the output file.
        topology_type (str): "Face-connection", "Edge-connection", "Direct-connection" or "Hybrid".
        exclude_faces (list, optional): Face lengths to exclude.
        vertex_indices_map (dict): Mapping of c* type (e.g., 'c2') to list of vertex indices.
        linker_indices_map (dict): Mapping of l* type (e.g., 'l3') to list of linker indices.
    """
    vG, fG, eG = mesh_parser(t)
    vG = np.array(vG)

    topo_name = re.sub(r'\d+$', '', t)

    if topology_type == "Face-connection":
        if exclude_faces:
            fGNW = [face for face in fG if len(face) not in exclude_faces]
            exclude_suffix = "_no" + "_no".join(map(str, exclude_faces))
        else:
            fGNW = fG
            exclude_suffix = ""
        type_suffix = "_faceconnection"
    elif topology_type == "Edge-connection":
        fGNW = fG
        exclude_suffix = ""
        type_suffix = "_edgeconnection"
    elif topology_type == "Direct-connection":
        fGNW = fG
        exclude_suffix = ""
        type_suffix = "_directconnection"
    elif topology_type == "Hybrid":
        fGNW = fG          # Hybrid uses full fG; face selection is done internally
        exclude_suffix = ""
        type_suffix = "_hybrid"

    else:
        raise ValueError("Wrong type chosen, choose 'Face-connection', 'Edge-connection', 'Direct-connection', or 'Hybrid'.")

    filename = f"{topo_name}{type_suffix}"

    hybrid_kwargs = {"included_face_sizes": included_face_sizes} if (topology_type == "Hybrid" and included_face_sizes) else {}

    vPos, vCon, pairs, centroids = calculate_vertex_connections(
        vG, fGNW, topology_type, extra_edges=eG, **hybrid_kwargs)  
    vCon_dict = dict(vCon)
    cats = categorize_vertices(vG, vPos, vCon)

    vertex_type_order = [
        cats[k] for k in ("c3", "c4", "c5", "c6", "c7", "c8", "c9", "c10", "c11", "c12", "c2")
        if cats[k]
    ]

    vPos, vCon, pairs, centroids = calculate_vertex_connections(
        vG, fGNW, topology_type, vertex_type_order=vertex_type_order, extra_edges=eG, **hybrid_kwargs)
    vCon_dict = dict(vCon)

    # re-categorize after the ordered pass, since vPos/vCon changed
    cats = categorize_vertices(vG, vPos, vCon)

    topicity = {2: "ditopic", 3: "tritopic", 4: "tetratopic", 5: "pentatopic", 6: "exatopic",
                7: "heptatopic", 8: "octatopic", 9: "nonatopic", 10: "decatopic",
                11: "undecatopic", 12: "dodecatopic"}.get(vCon[0][1], "unknown")

    vPos = np.round(vPos, 5)

    with open(f"{output_dir}/{filename}.py", "w") as f:
        f.write('"""\n')
        f.write(f" --- POLYHEDRON DESCRIPTION ---\n\n")
        f.write(f"Polyhedral mesh type: {t}\n")
        f.write(f"Framework topology type: {topology_type}\n")

        # Add categorized vertex indices
        f.write("\nVertex Categories:\n")
        for n, label in [(2,"ditopic"),(3,"tritopic"),(4,"tetratopic"),(5,"pentatopic"),
                          (6,"hexatopic"),(7,"heptatopic"),(8,"octatopic"),(9,"nonatopic"),
                          (10,"decatopic"),(11,"undecatopic"),(12,"dodecatopic")]:
            bucket = cats[f"c{n}"]
            f.write(f"  {label} vertices (c{n}): {bucket if bucket else 'None'} ({len(bucket)} vertices)\n")

        f.write("\nLinker categories:\n")
        for n, label in [(2,"ditopic"),(3,"tritopic"),(4,"tetratopic"),(5,"pentatopic"),
                          (6,"hexatopic"),(7,"heptatopic"),(8,"octatopic"),(9,"nonatopic"),
                          (10,"decatopic"),(11,"undecatopic"),(12,"dodecatopic")]:
            bucket = cats[f"l{n}"]
            f.write(f"  {label} linkers (l{n}): {bucket if bucket else 'None'} ({len(bucket)} linkers)\n")
    
        f.write('"""\n\n')

        f.write("import stk\n")
        f.write("from stk.molecular.topology_graphs.topology_graph import Edge\n")
        f.write("from stk.molecular.topology_graphs.cage import Cage\n")
        f.write("from stk.molecular.topology_graphs.cage.vertices import NonLinearVertex, LinearVertex\n\n")

        f.write(f"class {topo_name}{exclude_suffix}{type_suffix}(Cage):\n\n")
        f.write("    _vertex_prototypes = (\n")
        
        for i in range(len(vPos)):
            pos = vPos[i]
            vertex_class = "LinearVertex" if vCon_dict.get(i, 0) == 2 else "NonLinearVertex"
            f.write(f"        {vertex_class}(\n")
            f.write(f"            id={i},\n")
            f.write(f"            position=[{round(pos[0], 2)}, {round(pos[1], 2)}, {round(pos[2], 2)}]\n")
            f.write("        ),\n")
        f.write("    )\n\n")

        f.write("    _edge_prototypes = (\n")
        for i, (v1, v2) in enumerate(pairs):
            f.write("        stk.Edge(\n")
            f.write(f"            id={i},\n")
            f.write(f"            vertex1=_vertex_prototypes[{v1}],\n")
            f.write(f"            vertex2=_vertex_prototypes[{v2}],\n")
            f.write("        ),\n")
        f.write("    )\n\n\n")

        function_name = f"{topo_name}"
        f.write(f"def {function_name}(cage_name, cage_folder, **kwargs):\n\n")

        f.write("    # Convert all kwargs to BuildingBlock or (BuildingBlock, tuple) form.\n")
        f.write("    for _k in list(kwargs):\n")
        f.write("        val = kwargs[_k]\n")
        f.write("        if isinstance(val, stk.BuildingBlock):\n")
        f.write("            continue\n")
        f.write("        elif isinstance(val, str):\n")
        f.write("            kwargs[_k] = load_building_block_safe(val)\n")
        f.write("        elif isinstance(val, tuple):\n")
        f.write("            mol = val[0]\n")
        f.write("            indices = val[1]\n")
        f.write("            if isinstance(mol, str):\n")
        f.write("                mol = stk.BuildingBlock.init_from_file(mol)\n")
        f.write("            kwargs[_k] = (mol, indices)\n")
        f.write("        else:\n")
        f.write("            raise ValueError(f'Unsupported input type for {_k}: {type(val)}')\n\n")

        f.write(f"    va = {{ num: 0 for num in range(0, {len(vPos)}) }}\n\n")
        f.write("    bb = {\n")

        def write_bb_lines(tag, frag_data):
            lines = []
            for i, (_, indices) in enumerate(frag_data):
                joined_indices = ', '.join(map(str, indices))
                key = f"{tag}_{i}"
        
                # Convert the string-Link `kwargs['key']` to the proper BuildingBlock
                lines.append(
                    f"        (kwargs['{key}'][0] if isinstance(kwargs['{key}'], tuple) "
                    f"else (stk.BuildingBlock.init_from_file(kwargs['{key}']) if isinstance(kwargs['{key}'], str) "
                    f"else kwargs['{key}'])): ({joined_indices}),"
                )
            return lines

        # Write vertex fragments
        if vertex_fragment_index_map:
            for tag, frag_data in vertex_fragment_index_map.items():
                for line in write_bb_lines(tag, frag_data):
                    f.write(f"{line}\n")

        # Write linker fragments (empty in Direct-connection mode → no lines written)
        if linker_fragment_index_map:
            for tag, frag_data in linker_fragment_index_map.items():
                for line in write_bb_lines(tag, frag_data):
                    f.write(f"{line}\n")

        f.write("    }\n\n")
        f.write("    TOPOLOGY = stk.ConstructedMolecule(\n")
        f.write(f"        {topo_name}{exclude_suffix}{type_suffix}(\n")
        f.write("            building_blocks=bb,\n")
        f.write("            vertex_alignments=va,\n")
        f.write("        )\n")
        f.write("    )\n")
        f.write("    return TOPOLOGY\n")