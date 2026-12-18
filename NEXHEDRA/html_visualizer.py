# -*- coding: utf-8 -*-
# =============== #
# HTML VISUALIZER #
# =============== #

from pathlib import Path
import numpy as np
import json
import py3Dmol
from NEXHEDRA.stk_topogen import mesh_parser
from NEXHEDRA.stk_topogen import calculate_vertex_connections
from NEXHEDRA.stk_topogen import get_inter_face_edges
from NEXHEDRA.stk_topogen import get_cross_face_edges
from NEXHEDRA.stk_topogen import get_excluded_face_edges

######################################################################################################################################################

LANTERNSHAPE_NAMES = {"Lanternshape_square", "Lanternshape_triangular", "Lanternshape_pentagonal", "Lanternshape_hexagonal"}

######################################################################################################################################################

def show_legend():
    viewer = py3Dmol.view(width=400, height=200)
    viewer.setBackgroundColor('white')

    # Define spheres with fixed positions
    items = [
        {'name': 'Vertices', 'pos': (0, 0, 0), 'sphere_color': 'blue',
         'label_color': 'black', 'label_bg': 'lightblue'},
        {'name': 'Edges',    'pos': (1.5, 0, 0), 'sphere_color': 'red',
         'label_color': 'black', 'label_bg': 'orange'},
        {'name': 'Faces',    'pos': (3, 0, 0), 'sphere_color': 'violet',
         'label_color': 'black', 'label_bg': '#D8BFD8'} 
    ]

    for item in items:
        # Add sphere
        viewer.addSphere({
            'center': {'x': item['pos'][0], 'y': item['pos'][1], 'z': item['pos'][2]},
            'radius': 0.3,
            'color': item['sphere_color']
        })
        # Add label just above the sphere with custom background
        viewer.addLabel(
            item['name'],
            {
                'position': {'x': item['pos'][0], 'y': item['pos'][1] + 0.5, 'z': item['pos'][2]},
                'backgroundColor': item['label_bg'],
                'fontColor': item['label_color'],
                'fontSize': 14
            }
        )

    viewer.zoomTo()
    viewer.zoom(5)
    viewer.show()

#######################################################################################################################################################

def _render_lanternshape(viewer, vG):
    """
    Special rendering for Lanternshape topologies.
    V0 and V1 are the top/bottom nodes (blue).
    All other vertices (V2..Vn) are equatorial connectioner nodes (red).
    Edges are drawn from every equatorial node to both V0 and V1.
    No face midpoints are added.
    """
    v0, v1 = vG[0], vG[1]

    # V0 and V1 — blue (non-linear / tetratopic vertices)
    for idx in (0, 1):
        pos = vG[idx]
        viewer.addSphere({
            "center": dict(x=pos[0], y=pos[1], z=pos[2]),
            "radius": 0.07,
            "color": "blue"
        })

    # V2..Vn — red (linear / equatorial vertices)
    for idx in range(2, len(vG)):
        pos = vG[idx]
        viewer.addSphere({
            "center": dict(x=pos[0], y=pos[1], z=pos[2]),
            "radius": 0.05,
            "color": "red"
        })
        # Edge to V0
        viewer.addCylinder({
            "start": dict(x=pos[0], y=pos[1], z=pos[2]),
            "end":   dict(x=v0[0],  y=v0[1],  z=v0[2]),
            "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
        })
        # Edge to V1
        viewer.addCylinder({
            "start": dict(x=pos[0], y=pos[1], z=pos[2]),
            "end":   dict(x=v1[0],  y=v1[1],  z=v1[2]),
            "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
        })


def _render_lanternshape_with_labels(viewer, vG):
    """
    Same as _render_lanternshape but with V/E labels on each sphere.
    """
    v0, v1 = vG[0], vG[1]

    # V0 and V1 — blue
    for idx in (0, 1):
        pos = vG[idx]
        viewer.addSphere({
            "center": dict(x=pos[0], y=pos[1], z=pos[2]),
            "radius": 0.07,
            "color": "blue"
        })
        viewer.addLabel(f"V{idx}", {
            "position": dict(x=pos[0], y=pos[1], z=pos[2]),
            "backgroundColor": "lightblue",
            "fontColor": "black",
            "fontSize": 12
        })

    # V2..Vn — red
    for idx in range(2, len(vG)):
        pos = vG[idx]
        viewer.addSphere({
            "center": dict(x=pos[0], y=pos[1], z=pos[2]),
            "radius": 0.05,
            "color": "red"
        })
        viewer.addLabel(f"E{idx}", {
            "position": dict(x=pos[0], y=pos[1], z=pos[2]),
            "backgroundColor": "orange",
            "fontColor": "black",
            "fontSize": 12
        })
        # Edge to V0
        viewer.addCylinder({
            "start": dict(x=pos[0], y=pos[1], z=pos[2]),
            "end":   dict(x=v0[0],  y=v0[1],  z=v0[2]),
            "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
        })
        # Edge to V1
        viewer.addCylinder({
            "start": dict(x=pos[0], y=pos[1], z=pos[2]),
            "end":   dict(x=v1[0],  y=v1[1],  z=v1[2]),
            "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
        })

#######################################################################################################################################################

def plot_polyhedron(name, topologies_dict, topology_type=None, exclude_faces=None):
    """
    Plot a consistent polyhedron using the Topologies dictionary.

    - Edge-connection: vertices + edges only (with l2 midpoint nodes).
    - Direct-connection: vertices + edges only (direct vertex-vertex bonds, no midpoints).
    - Face-connection: vertices + faces only.
    - Vertex IDs match `_vertex_prototypes`.
    - Edge IDs match `_edge_prototypes`.
    """
    # ---- Look up topology metadata ----
    # "Direct-connection" reuses the geometry/html_creation info stored under
    # the corresponding "Edge-connection" entry in Meshes (same polyhedron,
    # just rendered/connected differently downstream).
    lookup_topology_type = topology_type
    if topology_type and topology_type.lower() == "direct-connection":
        lookup_topology_type = "Edge-connection"

    topo_meta = next(
        (v for v in topologies_dict.values()
         if v.get("t") == name
         and (lookup_topology_type is None or v.get("topology_type", "").lower() == lookup_topology_type.lower())
         and (exclude_faces is None or v.get("exclude_faces") == exclude_faces)),
        None
    )
    if topo_meta is None:
        raise ValueError(f"Topology '{name}' not found.")

    resolved_topology_type = topology_type.lower() if topology_type else topo_meta["topology_type"].lower()
    face_filter  = topo_meta.get("html_creation", {}).get("face_filter")
    exclude_faces = topo_meta.get("exclude_faces") or []

    # ---- Geometry ----
    vG, fG, eG = mesh_parser(name)
    vG = np.array(vG)
    #print(f"RAW fG: {len(fG)} faces → sizes: {[len(f) for f in fG]}")

    # keep only faces we really want
    fG_filtered = [
        face for i, face in enumerate(fG)
        if (not exclude_faces or len(face) not in exclude_faces)
        and (not face_filter or face_filter(i, face))
    ]
    #print(f"FILTERED fG: {len(fG_filtered)} faces → sizes: {[len(f) for f in fG_filtered]}")

    viewer = py3Dmol.view(width=600, height=600)
    viewer.setBackgroundColor("white")

    # ---------------------------------------------------
    # LANTERNSHAPE EXCEPTION
    # ---------------------------------------------------
    if name in LANTERNSHAPE_NAMES:
        _render_lanternshape(viewer, vG)

    # ---------------------------------------------------
    # EDGE-connection  (vertices + edges, via l2 midpoints)
    # ---------------------------------------------------
    elif resolved_topology_type == "edge-connection":
        vPos, vCon, pairs, _ = calculate_vertex_connections(
            vG, fG, topology_type="Edge-connection", extra_edges=eG
        )
        vCon_dict = dict(vCon)
        for idx, pos in enumerate(vPos):
            vclass = "LinearVertex" if vCon_dict.get(idx, 0) == 2 else "NonLinearVertex"
            color  = "red" if vclass == "LinearVertex" else "blue"
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.05 if color == "red" else 0.07,
                "color":  color
            })
        for i, (v1, v2) in enumerate(pairs):
            p1, p2 = vPos[v1], vPos[v2]
            viewer.addCylinder({
                "start": dict(x=p1[0], y=p1[1], z=p1[2]),
                "end":   dict(x=p2[0], y=p2[1], z=p2[2]),
                "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
            })
            mid = (p1 + p2) / 2

    # ---------------------------------------------------
    # DIRECT-connection  (vertices + edges, direct bonds, no midpoints)
    # ---------------------------------------------------
    elif resolved_topology_type == "direct-connection":
        vPos, vCon, pairs, _ = calculate_vertex_connections(
            vG, fG, topology_type="Direct-connection", extra_edges=eG
        )
        for idx, pos in enumerate(vPos):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })
        for i, (v1, v2) in enumerate(pairs):
            p1, p2 = vPos[v1], vPos[v2]
            viewer.addCylinder({
                "start": dict(x=p1[0], y=p1[1], z=p1[2]),
                "end":   dict(x=p2[0], y=p2[1], z=p2[2]),
                "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
            })

    # ---------------------------------------------------
    # FACE-connection  (vertices + face midpoints as *new* vertices)
    # ---------------------------------------------------
    elif resolved_topology_type == "face-connection":
        # Plot original vertices only once (blue)
        for idx, pos in enumerate(vG):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })

        # Faces become new vertex IDs after the real vertices
        face_offset = len(vG)
        for f_idx, face in enumerate(fG_filtered):
            face_vertices = vG[np.array(face)]
            midpoint = face_vertices.mean(axis=0)
            new_id = face_offset + f_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "violet"
            })
            for idx in face:
                v = vG[idx]
                viewer.addCylinder({
                    "start": dict(x=v[0], y=v[1], z=v[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

    # ---------------------------------------------------
    # HYBRID  (vertices + face midpoints + inter-face + cross-face edge midpoints)
    # ---------------------------------------------------
    elif resolved_topology_type == "hybrid":

        included_face_sizes = topo_meta.get("included_face_sizes", {3})
        included_faces = [f for f in fG if len(f) in included_face_sizes]
        inter_edges = get_inter_face_edges(vG, fG, included_face_sizes)
        cross_edges, excluded_only_vertices = get_cross_face_edges(vG, fG, included_face_sizes)
        excluded_edges, _ = get_excluded_face_edges(vG, fG, included_face_sizes)

        face_offset  = len(vG)
        edge_offset  = face_offset + len(included_faces)
        cross_offset = edge_offset + len(inter_edges)
        excluded_offset = cross_offset + len(cross_edges)

        # Original vertices — blue
        for idx, pos in enumerate(vG):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })

        # Face midpoints — violet
        for f_idx, face in enumerate(included_faces):
            face_verts = vG[np.array(list(face))]
            midpoint = face_verts.mean(axis=0)
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "violet"
            })
            for v_idx in face:
                v = vG[v_idx]
                viewer.addCylinder({
                    "start": dict(x=v[0], y=v[1], z=v[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        # Inter-face edge midpoints — red
        for e_idx, (v1, v2) in enumerate(inter_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        # Cross-face edge midpoints — red (c3/excluded → included vertex l2 linkers)
        for c_idx, (v1, v2) in enumerate(cross_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        for x_idx, (v1, v2) in enumerate(excluded_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            node_id = excluded_offset + x_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            # labeled variant only:
            viewer.addLabel(f"E{node_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "orange",
                "fontColor": "black", "fontSize": 12
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })                

    else:
        raise ValueError("Unknown topology_type.")

    viewer.zoomTo()
    viewer.zoom(5)
    viewer.show()

###############################################################################################################################################################

def resolve_polyhedron_json_folder(poly_name, polyhedra_folder=None, custom_polyhedral_folder=None):
    """
    Return the folder containing '<poly_name>.json', checking the custom
    folder first (so a topology present in both is treated as custom),
    then the regular folder. Returns None if not found in either.
    """
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    polyhedra_folder = polyhedra_folder or os.path.join(script_dir, "polyhedral_meshes")
    custom_polyhedral_folder = custom_polyhedral_folder or os.path.join(script_dir, "custom_polyhedral_meshes")

    if os.path.isdir(custom_polyhedral_folder) and os.path.isfile(
        os.path.join(custom_polyhedral_folder, f"{poly_name}.json")
    ):
        return custom_polyhedral_folder
    if os.path.isdir(polyhedra_folder) and os.path.isfile(
        os.path.join(polyhedra_folder, f"{poly_name}.json")
    ):
        return polyhedra_folder
    return None

###############################################################################################################################################################

def preview_topology(num, topo_info, polyhedra_folder, topologies_dict):
    html_info = topo_info.get("html_creation")
    if not html_info:
        print(f"{num}. {topo_info['t']}  [no html_creation]")
        return
    poly_name = html_info["name"]
    face_filter = html_info["face_filter"]
 
    json_file = Path(polyhedra_folder) / f"{poly_name}.json"
    if not json_file.exists():
        # fall back: check both known folders regardless of which was passed
        fallback_folder = resolve_polyhedron_json_folder(poly_name)
        if fallback_folder is None:
            print(f"{num}. {poly_name}  [missing json]")
            return
 
    print(f"{num}. {poly_name} ({topo_info['topology_type']})")
    plot_polyhedron(name=topo_info.get("t"), topologies_dict=topologies_dict,
                    topology_type=topo_info.get("topology_type"),
                    exclude_faces=topo_info.get("exclude_faces"))
    show_legend()

###############################################################################################################################################################

def plot_polyhedron_with_labels(name, topologies_dict, topology_type=None, exclude_faces=None):
    """
    Plot a consistent polyhedron using the Topologies dictionary.

    - Edge-connection: vertices + edges only (with l2 midpoint nodes).
    - Direct-connection: vertices + edges only (direct vertex-vertex bonds, no midpoints).
    - Face-connection: vertices + faces only.
    - Vertex IDs match `_vertex_prototypes`.
    - Edge IDs match `_edge_prototypes`.
    """
    # ---- Look up topology metadata ----
    lookup_topology_type = topology_type
    if topology_type and topology_type.lower() == "direct-connection":
        lookup_topology_type = "Edge-connection"

    topo_meta = next(
        (v for v in topologies_dict.values()
         if v.get("t") == name
         and (lookup_topology_type is None or v.get("topology_type", "").lower() == lookup_topology_type.lower())
         and (exclude_faces is None or v.get("exclude_faces") == exclude_faces)),
        None
    )
    if topo_meta is None:
        raise ValueError(f"Topology '{name}' not found.")

    resolved_topology_type = topology_type.lower() if topology_type else topo_meta["topology_type"].lower()
    face_filter  = topo_meta.get("html_creation", {}).get("face_filter")
    exclude_faces = topo_meta.get("exclude_faces") or []

    # ---- Geometry ----
    vG, fG, eG = mesh_parser(name)
    vG = np.array(vG)

    # keep only faces we really want
    fG_filtered = [
        face for i, face in enumerate(fG)
        if (not exclude_faces or len(face) not in exclude_faces)
        and (not face_filter or face_filter(i, face))
    ]

    viewer = py3Dmol.view(width=600, height=600)
    viewer.setBackgroundColor("white")

    # ---------------------------------------------------
    # LANTERNSHAPE EXCEPTION
    # ---------------------------------------------------
    if name in LANTERNSHAPE_NAMES:
        _render_lanternshape_with_labels(viewer, vG)

    # ---------------------------------------------------
    # EDGE-connection  (vertices + edges, via l2 midpoints)
    # ---------------------------------------------------
    elif resolved_topology_type == "edge-connection":
        vPos, vCon, pairs, _ = calculate_vertex_connections(
            vG, fG, topology_type="Edge-connection", extra_edges=eG
        )
        for idx, pos in enumerate(vPos):
            vclass = "LinearVertex" if vCon[idx][1] == 2 else "NonLinearVertex"
            color  = "red" if vclass == "LinearVertex" else "blue"
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.05 if color == "red" else 0.07,
                "color":  color
            })
            label_prefix = "E" if vclass == "LinearVertex" else "V"
            viewer.addLabel(f"{label_prefix}{idx}", {
                "position": dict(x=pos[0], y=pos[1], z=pos[2]),
                "backgroundColor": "orange" if color == "red" else "lightblue",
                "fontColor": "black",
                "fontSize": 12
            })
        for i, (v1, v2) in enumerate(pairs):
            p1, p2 = vPos[v1], vPos[v2]
            viewer.addCylinder({
                "start": dict(x=p1[0], y=p1[1], z=p1[2]),
                "end":   dict(x=p2[0], y=p2[1], z=p2[2]),
                "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
            })

    # ---------------------------------------------------
    # DIRECT-connection  (vertices + edges, direct bonds, no midpoints)
    # ---------------------------------------------------
    elif resolved_topology_type == "direct-connection":
        vPos, vCon, pairs, _ = calculate_vertex_connections(
            vG, fG, topology_type="Direct-connection", extra_edges=eG
        )
        for idx, pos in enumerate(vPos):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })
            viewer.addLabel(f"V{idx}", {
                "position": dict(x=pos[0], y=pos[1], z=pos[2]),
                "backgroundColor": "lightblue",
                "fontColor": "black", "fontSize": 12
            })
        for i, (v1, v2) in enumerate(pairs):
            p1, p2 = vPos[v1], vPos[v2]
            viewer.addCylinder({
                "start": dict(x=p1[0], y=p1[1], z=p1[2]),
                "end":   dict(x=p2[0], y=p2[1], z=p2[2]),
                "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
            })

    # ---------------------------------------------------
    # FACE-connection  (vertices + face midpoints as *new* vertices)
    # ---------------------------------------------------
    elif resolved_topology_type == "face-connection":
        for idx, pos in enumerate(vG):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })
            viewer.addLabel(f"V{idx}", {
                "position": dict(x=pos[0], y=pos[1], z=pos[2]),
                "backgroundColor": "lightblue",
                "fontColor": "black", "fontSize": 12
            })

        face_offset = len(vG)
        for f_idx, face in enumerate(fG_filtered):
            face_vertices = vG[np.array(face)]
            midpoint = face_vertices.mean(axis=0)
            new_id = face_offset + f_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "violet"
            })
            viewer.addLabel(f"F{new_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "#D8BFD8",
                "fontColor": "black", "fontSize": 12
            })
            for idx in face:
                v = vG[idx]
                viewer.addCylinder({
                    "start": dict(x=v[0], y=v[1], z=v[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

    # ---------------------------------------------------
    # HYBRID  (vertices + face midpoints + inter-face + cross-face edge midpoints, with labels)
    # ---------------------------------------------------
    elif resolved_topology_type == "hybrid":

        included_face_sizes = topo_meta.get("included_face_sizes", {3})
        included_faces = [f for f in fG if len(f) in included_face_sizes]
        inter_edges = get_inter_face_edges(vG, fG, included_face_sizes)
        cross_edges, excluded_only_vertices = get_cross_face_edges(vG, fG, included_face_sizes)
        excluded_edges, _ = get_excluded_face_edges(vG, fG, included_face_sizes)

        face_offset  = len(vG)
        edge_offset  = face_offset + len(included_faces)
        cross_offset = edge_offset + len(inter_edges)
        excluded_offset = cross_offset + len(cross_edges)

        # Original vertices — blue, labeled V0..Vn
        for idx, pos in enumerate(vG):
            viewer.addSphere({
                "center": dict(x=pos[0], y=pos[1], z=pos[2]),
                "radius": 0.07, "color": "blue"
            })
            viewer.addLabel(f"V{idx}", {
                "position": dict(x=pos[0], y=pos[1], z=pos[2]),
                "backgroundColor": "lightblue",
                "fontColor": "black", "fontSize": 12
            })

        # Face midpoints — violet, labeled F{node_id}
        for f_idx, face in enumerate(included_faces):
            face_verts = vG[np.array(list(face))]
            midpoint = face_verts.mean(axis=0)
            node_id = face_offset + f_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "violet"
            })
            viewer.addLabel(f"F{node_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "#D8BFD8",
                "fontColor": "black", "fontSize": 12
            })
            for v_idx in face:
                v = vG[v_idx]
                viewer.addCylinder({
                    "start": dict(x=v[0], y=v[1], z=v[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        # Inter-face edge midpoints — red, labeled E{node_id}
        for e_idx, (v1, v2) in enumerate(inter_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            node_id = edge_offset + e_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            viewer.addLabel(f"E{node_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "orange",
                "fontColor": "black", "fontSize": 12
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        # Cross-face edge midpoints — red, labeled E{node_id}
        for c_idx, (v1, v2) in enumerate(cross_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            node_id = cross_offset + c_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            viewer.addLabel(f"E{node_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "orange",
                "fontColor": "black", "fontSize": 12
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })

        for x_idx, (v1, v2) in enumerate(excluded_edges):
            p1, p2 = vG[v1], vG[v2]
            midpoint = (p1 + p2) / 2
            node_id = excluded_offset + x_idx
            viewer.addSphere({
                "center": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "radius": 0.05, "color": "red"
            })
            # labeled variant only:
            viewer.addLabel(f"E{node_id}", {
                "position": dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                "backgroundColor": "orange",
                "fontColor": "black", "fontSize": 12
            })
            for p in (p1, p2):
                viewer.addCylinder({
                    "start": dict(x=p[0], y=p[1], z=p[2]),
                    "end":   dict(x=midpoint[0], y=midpoint[1], z=midpoint[2]),
                    "radius": 0.01, "color": "green", "fromCap": 1, "toCap": 1
                })    

    else:
        raise ValueError("Unknown topology_type.")

    viewer.zoomTo()
    viewer.zoom(5)
    viewer.show()

def preview_topology_with_labels(num, topo_info, polyhedra_folder, topologies_dict):
    html_info = topo_info.get("html_creation")
    if not html_info:
        print(f"{num}. {topo_info['t']}  [no html_creation]")
        return
    poly_name = html_info["name"]
    face_filter = html_info["face_filter"]
 
    json_file = Path(polyhedra_folder) / f"{poly_name}.json"
    if not json_file.exists():
        fallback_folder = resolve_polyhedron_json_folder(poly_name)
        if fallback_folder is None:
            print(f"{num}. {poly_name}  [missing json]")
            return
 
    print(f"{num}. {poly_name} ({topo_info['topology_type']})")
    plot_polyhedron_with_labels(name=topo_info.get("t"), topologies_dict=topologies_dict,
                                topology_type=topo_info.get("topology_type"),
                                exclude_faces=topo_info.get("exclude_faces"))
    show_legend()