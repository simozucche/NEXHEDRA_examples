NewMeshes = {
    "NonClassicalPolyhedra": {
        "t": "NonClassicalPolyhedra", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 21, "l2": 42},
        "allowed_indices": {"c4": list(range(0, 21)), "l2": list(range(21, 63))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": lambda i, face: False
        }
    },
    "NonClassicalPolyhedra_all_faces": {
        "t": "NonClassicalPolyhedra", "c4": "c4", "l3": "l3", "l4": "l4", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 21, "l3": 10, "l4": 12, "l6": 1},
        "allowed_indices": {"c4": list(range(0, 21)), "l3": list(range(21, 31)), "l4": list(range(31, 43)), "l6": list(range(43, 44))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": lambda i, face: True
        }
    },
    "NonClassicalPolyhedra_tetratopic_faces_only": {
        "t": "NonClassicalPolyhedra", "c2": "c2", "c3": "c3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3, 6],
        "max_components": {"c2": 3, "c3": 12, "l4": 12},
        "allowed_indices": {"c2": [8, 12, 16], "c3": [0, 1, 2, 3, 4, 5, 6, 7, 17, 18, 19, 20], "l4": list(range(21, 33))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": lambda i, face, ef=[3, 6]: len(face) not in ef
        }
    },
    "NonClassicalPolyhedra_tritopic_and_tetratopic_faces": {
        "t": "NonClassicalPolyhedra", "c3": "c3", "c4": "c4", "l3": "l3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [6],
        "max_components": {"c3": 6, "c4": 15, "l3": 10, "l4": 12},
        "allowed_indices": {"c3": [9, 10, 11, 13, 14, 15], "c4": [0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 17, 18, 19, 20], "l3": list(range(21, 31)), "l4": list(range(31, 43))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": lambda i, face, ef=[6]: len(face) not in ef
        }
    },
    "NonClassicalPolyhedra_tetratopic_and_octatopic_faces": {
        "t": "NonClassicalPolyhedra", "c2": "c2", "c3": "c3", "l4": "l4", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 9, "c3": 12, "l4": 12, "l6": 1},
        "allowed_indices": {"c2": list(range(8, 17)), "c3": [0, 1, 2, 3, 4, 5, 6, 7, 17, 18, 19, 20], "l4": list(range(21, 33)), "l6": list(range(33, 34))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "NonClassicalPolyhedra_tritopic_faces": {
        "t": "NonClassicalPolyhedra", "c2": "c2", "c3": "c3", "l2": "l2", "l3": "l3", "topology_type": "Hybrid",
        "exclude_faces": None,
        "included_face_sizes": {3},
        "max_components": {"c2": 9, "c3": 12, "l2": 12, "l3": 10},
        "allowed_indices": {"c2": list(range(8, 17)), "c3": [0, 1, 2, 3, 4, 5, 6, 7, 17, 18, 19, 20], "l2": list(range(31, 43)), "l3": list(range(21, 31))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": None
        }
    },
    "NonClassicalPolyhedra_tetratopic_faces": {
        "t": "NonClassicalPolyhedra", "c2": "c2", "c3": "c3", "l4": "l4", "l6": "l6", "topology_type": "Hybrid",
        "exclude_faces": None,
        "included_face_sizes": {4, 6},
        "max_components": {"c2": 9, "c3": 12, "l4": 12, "l6": 1},
        "allowed_indices": {"c2": list(range(8, 17)), "c3": [0, 1, 2, 3, 4, 5, 6, 7, 17, 18, 19, 20], "l4": list(range(21, 33)), "l6": list(range(33, 34))},
        "html_creation": {
            "name": "NonClassicalPolyhedra",
            "face_filter": None
        }
    },
}
