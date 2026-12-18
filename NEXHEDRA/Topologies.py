# ===================================================== #
# POLYHEDRAL MESHES and FRAMEWORK TOPOLOGIES DEFINITION #
# ===================================================== #

Meshes = {

    ###################
    # -- ALL FACES -- #
    ###################

    "Tetrahedron_all_faces": {
        "t": "Tetrahedron", "c3": "c3", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "l3": 4},
        "allowed_indices": {"c3": list(range(4)), "l3": list(range(4, 8))},
        "html_creation": {
            "name": "Tetrahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Tetrahemihexahedron_all_faces": {
        "t": "Tetrahemihexahedron", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c2": 6, "l3": 4},
        "allowed_indices": {"c2": list(range(6)), "l3": list(range(6, 10))},
        "html_creation": {
            "name": "Tetrahemihexahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Square_Pyramid_all_faces": {
        "t": "SquarePyramid", "c4": "c4", "c3": "c3", "l3": "l3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 1, "l3": 4, "l4": 1, "c3": 4},
        "allowed_indices": {"c3": list(range(4)), "c4": list(range(4, 5)), "l4": list(range(5, 6)), "l3": list(range(6, 10))},
        "html_creation": {
            "name": "SquarePyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Triangular_Prism_all_faces": {
        "t": "TriangularPrism", "c3": "c3", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 6, "l4": 3, "l3": 2},
        "allowed_indices": {"c3": list(range(6)), "l4": list(range(6, 9)), "l3": list(range(9, 11))},
        "html_creation": {
            "name": "TriangularPrism",
            "face_filter": lambda i, face: True
        }
    },
    "Triangular_Dipyramid_all_faces": {
        "t": "TriangularDipyramid", "c3": "c3", "c4": "c4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "l3": 6, "c4": 3},
        "allowed_indices": {"c3": list(range(2)), "c4": list(range(2, 5)), "l3": list(range(5, 11))},
        "html_creation": {
            "name": "TriangularDipyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Cube_all_faces": {
        "t": "Cube", "c3": "c3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "l4": 6},
        "allowed_indices": {"c3": list(range(8)), "l4": list(range(8, 14))},
        "html_creation": {
            "name": "Cube",
            "face_filter": lambda i, face: True
        }
    },
    "Octahedron_all_faces": {
        "t": "Octahedron", "c4": "c4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "l3": 8},
        "allowed_indices": {"c4": list(range(6)), "l3": list(range(6, 14))},
        "html_creation": {
            "name": "Octahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Open_Triaugmented_Triangular_Prism_all_faces": {
        "t": "OpenTriaugmentedTriangularPrism", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c2": 9, "l3": 6},
        "allowed_indices": {"c2": list(range(9)), "l3": list(range(9, 15))},
        "html_creation": {
            "name": "OpenTriaugmentedTriangularPrism",
            "face_filter": lambda i, face: True
        }
    },
    "Gyrobifastigium_all_faces": {
        "t": "Gyrobifastigium", "c3": "c3", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 4, "l3": 4, "l4": 4},
        "allowed_indices": {"c3": list(range(4)), "c4": list(range(4, 8)), "l4": list(range(8, 12)), "l3": list(range(12, 16))},
        "html_creation": {
            "name": "Gyrobifastigium",
            "face_filter": lambda i, face: True
        }
    },
    "Elongated_Triangular_Dipyramid_all_faces": {
        "t": "ElongatedTriangularDipyramid", "c3": "c3", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 6, "l3": 6, "l4": 3},
        "allowed_indices": {"c4": list(range(6)), "c3": list(range(6, 8)), "l4": list(range(8, 11)), "l3": list(range(11, 17))},
        "html_creation": {
            "name": "ElongatedTriangularDipyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Pentagonal_Prism_all_faces": {
        "t": "PentagonalPrism", "c3": "c3", "l5": "l5", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 10, "l5": 2, "l4": 5},
        "allowed_indices": {"c3": list(range(10)), "l5": list(range(10, 12)), "l4": list(range(12, 17))},
        "html_creation": {
            "name": "PentagonalPrism",
            "face_filter": lambda i, face: True
        }
    },
    "Pentagonal_Dipyramid_all_faces": {
        "t": "PentagonalDipyramid", "c5": "c5", "c4": "c4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 2, "c4": 5, "l3": 10},
        "allowed_indices": {"c5": list(range(2)), "c4": list(range(2, 7)), "l3": list(range(7, 17))},
        "html_creation": {
            "name": "PentagonalDipyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Square_Antiprism_all_faces": {
        "t": "SquareAntiprism", "c4": "c4", "l3": "l3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 8, "l4": 2, "l3": 8},
        "allowed_indices": {"c4": list(range(8)), "l4": list(range(8, 10)), "l3": list(range(10, 18))},
        "html_creation": {
            "name": "SquareAntiprism",
            "face_filter": lambda i, face: True
        }
    },
    "Cubohemioctahedron_all_faces": {
        "t": "Cuboctahedron", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 12, "l4": 6},
        "allowed_indices": {"c2": list(range(12)), "l4": list(range(12, 18))},
        "html_creation": {
            "name": "Cuboctahedron",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Octahemioctahedron_all_faces": {
        "t": "Cuboctahedron", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c2": 12, "l3": 8},
        "allowed_indices": {"c2": list(range(12)), "l3": list(range(12, 20))},
        "html_creation": {
            "name": "Cuboctahedron",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Hexagonal_Prism_all_faces": {
        "t": "HexagonalPrism", "c3": "c3", "l6": "l6", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "l6": 2, "l4": 6},
        "allowed_indices": {"c3": list(range(12)), "l6": list(range(12, 14)), "l4": list(range(14, 20))},
        "html_creation": {
            "name": "HexagonalPrism",
            "face_filter": lambda i, face: True
        }
    },
    "Truncated_Tetrahedron_all_faces": {
        "t": "TruncatedTetrahedron", "c3": "c3", "l6": "l6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "l6": 4, "l3": 4},
        "allowed_indices": {"c3": list(range(12)), "l6": list(range(12, 16)), "l3": list(range(16, 20))},
        "html_creation": {
            "name": "TruncatedTetrahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Snub_Disphenoid_all_faces": {
        "t": "SnubDisphenoid", "c4": "c4", "c5": "c5", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 4, "l3": 12, "c5": 4},
        "allowed_indices": {"c4": list(range(4)), "c5": list(range(4, 8)), "l3": list(range(8, 20))},
        "html_creation": {
            "name": "SnubDisphenoid",
            "face_filter": lambda i, face: True
        }
    },
    "Pentagonal_Antiprism_all_faces": {
        "t": "PentagonalAntiprism", "c4": "c4", "l3": "l3", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 10, "l5": 2, "l3": 10},
        "allowed_indices": {"c4": list(range(10)), "l5": list(range(10, 12)), "l3": list(range(12, 22))},
        "html_creation": {
            "name": "PentagonalAntiprism",
            "face_filter": lambda i, face: True
        }
    },
    "Elongated_Square_Dipyramid_all_faces": {
        "t": "ElongatedSquareDipyramid", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 10, "l3": 8, "l4": 4},
        "allowed_indices": {"c4": list(range(10)), "l4": list(range(10, 14)), "l3": list(range(14, 22))},
        "html_creation": {
            "name": "ElongatedSquareDipyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Associahedron_all_faces": {
        "t": "Associahedron", "c3": "c3", "l4": "l4", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 14, "l5": 6, "l4": 3},
        "allowed_indices": {"c3": list(range(14)), "l5": list(range(14, 20)), "l4": list(range(20, 23))},
        "html_creation": {
            "name": "Associahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Triaugmented_Triangular_Prism_all_faces": {
        "t": "TriaugmentedTriangularPrism", "c4": "c4", "c5": "c5", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 3, "l3": 14, "c5": 6},
        "allowed_indices": {"c5": list(range(6)), "c4": list(range(6, 9)), "l3": list(range(9, 23))},
        "html_creation": {
            "name": "TriaugmentedTriangularPrism",
            "face_filter": lambda i, face: True
        }
    },
    "Hexagonal_Antiprism_all_faces": {
        "t": "HexagonalAntiprism", "c4": "c4", "l3": "l3", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l6": 2, "l3": 12},
        "allowed_indices": {"c4": list(range(12)), "l6": list(range(12, 14)), "l3": list(range(14, 26))},
        "html_creation": {
            "name": "HexagonalAntiprism",
            "face_filter": lambda i, face: True
        }
    },
    "Cuboctahedron_all_faces": {
        "t": "Cuboctahedron", "c4": "c4", "l3": "l3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l4": 6, "l3": 8},
        "allowed_indices": {"c4": list(range(12)), "l4": list(range(12, 18)), "l3": list(range(18, 26))},
        "html_creation": {
            "name": "Cuboctahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Triangular_Orthobicupola_all_faces": {
        "t": "TriangularOrthobicupola", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l3": 8, "l4": 6},
        "allowed_indices": {"c4": list(range(12)), "l4": list(range(12, 18)), "l3": list(range(18, 26))},
        "html_creation": {
            "name": "TriangularOrthobicupola",
            "face_filter": lambda i, face: True
        }
    },
    "Elongated_Pentagonal_Dipyramid_all_faces": {
        "t": "ElongatedPentagonalDipyramid", "c5": "c5", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 2, "c4": 10, "l3": 10, "l4": 5},
        "allowed_indices": {"c4": list(range(10)), "c5": list(range(10, 12)), "l4": list(range(12, 17)), "l3": list(range(17, 27))},
        "html_creation": {
            "name": "ElongatedPentagonalDipyramid",
            "face_filter": lambda i, face: True
        }
    },
    "Dodecahedron_all_faces": {
        "t": "Dodecahedron", "c3": "c3", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 20, "l5": 12},
        "allowed_indices": {"c3": list(range(20)), "l5": list(range(20, 32))},
        "html_creation": {
            "name": "Dodecahedron",
            "face_filter": lambda i, face:True
        }
    },
    "Icosahedron_all_faces": {
        "t": "Icosahedron", "c5": "c5", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "l3": 20},
        "allowed_indices": {"c5": list(range(12)), "l3": list(range(12, 32))},
        "html_creation": {
            "name": "Icosahedron",
            "face_filter": lambda i, face:True
        }
    },
    "Square_Orthobicupola_all_faces": {
        "t": "SquareOrthobicupola", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 16, "l3": 8, "l4": 10},
        "allowed_indices": {"c4": list(range(16)), "l4": list(range(16, 26)), "l3": list(range(26, 34))},
        "html_creation": {
            "name": "SquareOrthobicupola",
            "face_filter": lambda i, face: True
        }
    },
    "Square_Gyrobicupola_all_faces": {
        "t": "SquareGyrobicupola", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 16, "l3": 8, "l4": 10},
        "allowed_indices": {"c4": list(range(16)), "l4": list(range(16, 26)), "l3": list(range(26, 34))},
        "html_creation": {
            "name": "SquareGyrobicupola",
            "face_filter": lambda i, face: True
        }
    },
    "Truncated_Octahedron_all_faces": {
        "t": "TruncatedOctahedron", "c3": "c3", "l4": "l4", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "l4": 6, "l6": 8},
        "allowed_indices": {"c3": list(range(24)), "l6": list(range(24, 32)), "l4": list(range(32, 38))},
        "html_creation": {
            "name": "TruncatedOctahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Tetrakis_Hexahedron_all_faces": {
        "t": "TetrakisHexahedron", "c4": "c4", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "l3": 24, "c6": 8},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 14)), "l3": list(range(14, 38))},
        "html_creation": {
            "name": "TetrakisHexahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Biscribed_Tetrakis_Hexahedron_all_faces": {
        "t": "BiscribedTetrakisHexahedron", "c4": "c4", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 8, "l3": 24},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 14)), "l3": list(range(14, 38))},
        "html_creation": {
            "name": "BiscribedTetrakisHexahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Pentagonal_Orthobicupola_all_faces": {
        "t": "PentagonalOrthobicupola", "c4": "c4", "l5": "l5", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 20, "l3": 10, "l4": 10, "l5": 2},
        "allowed_indices": {"c4": list(range(20)), "l5": list(range(20, 22)), "l4": list(range(22, 32)), "l3": list(range(32, 42))},
        "html_creation": {
            "name": "PentagonalOrthobicupola",
            "face_filter": lambda i, face: True
        }
    },
    "Pentagonal_Gyrobicupola_all_faces": {
        "t": "PentagonalGyrobicupola", "c4": "c4", "l5": "l5", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 20, "l3": 10, "l4": 10, "l5": 2},
        "allowed_indices": {"c4": list(range(20)), "l5": list(range(20, 22)), "l4": list(range(22, 32)), "l3": list(range(32, 42))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": lambda i, face: True
        }
    },
    "Small_Rhombihexahedron_all_faces": {
        "t": "SmallRhombihexahedron", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c2": 24, "l4": 12},
        "allowed_indices": {"c2": list(range(24)), "l4": list(range(24, 36))},
        "html_creation": {
            "name": "SmallRhombihexahedron",
            "face_filter": lambda i, face: True
        }
    },
    "GeodesicOctahedron_20GP_all_faces": {
        "t": "GeodesicOctahedron20GP", "c4": "c4", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 12, "l3": 32},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 18)), "l3": list(range(18, 50))},
        "html_creation": {
            "name": "GeodesicOctahedron20GP",
            "face_filter": lambda i, face: True
        }
    },
    "Rhombicuboctahedron_TetravalentGoldbergtet20TP_all_faces": {
        "t": "TetravalentGoldbergtet20TP", "c4": "c4", "l4": "l4", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 24, "l4": 18, "l3": 8},
        "allowed_indices": {"c4": list(range(24)), "l4": list(range(24, 42)), "l3": list(range(42, 50))},
        "html_creation": {
            "name": "TetravalentGoldbergtet20TP",
            "face_filter": lambda i, face: True
        }
    },
    "Chamfered_Cube_all_faces": {
        "t": "ChamferedCube", "c3": "c3", "l4": "l4", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 32, "l6": 12, "l4": 6},
        "allowed_indices": {"c3": list(range(32)), "l6": list(range(32, 44)), "l4": list(range(44, 50))},
        "html_creation": {
            "name": "ChamferedCube",
            "face_filter": lambda i, face: True
        }
    },
    "Truncated_Joined_Truncated_Tetrahedron_all_faces": {
        "t": "TruncatedJoinedTruncatedTetrahedron", "c3": "c3", "l6": "l6", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 40, "l6": 10, "l5": 12},
        "allowed_indices": {"c3": list(range(40)), "l6": list(range(40, 50)), "l5": list(range(50, 62))},
        "html_creation": {
            "name": "TruncatedJoinedTruncatedTetrahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Icosidodecahedron_all_faces": {
        "t": "Icosidodecahedron", "c4": "c4", "l5": "l5", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l3": 20, "l5": 12},
        "allowed_indices": {"c4": list(range(30)), "l5": list(range(30, 42)), "l3": list(range(42, 62))},
        "html_creation": {
            "name": "Icosidodecahedron",
            "face_filter": lambda i, face: True
        }
    },
    "Goldberg_Ambo10GP_all_faces": {
        "t": "GoldbergAmbo10GP", "c4": "c4", "l3": "l3", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l5": 12, "l3": 20},
        "allowed_indices": {"c4": list(range(30)), "l5": list(range(30, 42)), "l3": list(range(42, 62))},
        "html_creation": {
            "name": "GoldbergAmbo10GP",
            "face_filter": lambda i, face: True
        }
    },
    "Tetrakis_Snub_Cube_all_faces": {
        "t": "TetrakisSnubCube", "c4": "c4", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "l3": 56, "c6": 24},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 30)), "l3": list(range(30, 86))},
        "html_creation": {
            "name": "TetrakisSnubCube",
            "face_filter": lambda i, face: True
        }
    },
    "Small_Rhombidodecahedron_all_faces": {
        "t": "SmallRhombidodecahedron", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c2": 60, "l4": 30},
        "allowed_indices": {"c2": list(range(60)), "l4": list(range(60, 90))},
        "html_creation": {
            "name": "SmallRhombidodecahedron",
            "face_filter": lambda i, face: True
        }
    },
    "TruncatedIcosahedron_Goldberg_11GP_all_faces": {
        "t": "Goldberg11GP", "c3": "c3", "l5": "l5", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 60, "l5": 12, "l6": 20},
        "allowed_indices": {"c3": list(range(60)), "l6": list(range(60, 80)), "l5": list(range(80, 92))},
        "html_creation": {
            "name": "Goldberg11GP",
            "face_filter": lambda i, face: True
        }
    },
    "Biscribed_Pentakis_Dodecahedron_all_faces": {
        "t": "BiscribedPentakisDodecahedron", "c5": "c5", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 20, "l3": 60},
        "allowed_indices": {"c6": list(range(12)) + list(range(24, 32)), "c5": list(range(12, 24)), "l3": list(range(32, 92))},
        "html_creation": {
            "name": "BiscribedPentakisDodecahedron",
            "face_filter": lambda i, face: True   
        }
    },
    "Pentakis_Dodecahedron_all_faces": {
        "t": "PentakisDodecahedron", "c5": "c5", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",  
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 20, "l3": 60},
        "allowed_indices": {"c6": list(range(12)) + list(range(24, 32)), "c5": list(range(12, 24)), "l3": list(range(32, 92))},
        "html_creation": {
            "name": "PentakisDodecahedron",
            "face_filter": lambda i, face: True
        }
    },
    "GeodesicOctahedron_30GP_all_faces": {
        "t": "GeodesicOctahedron30GP", "c4": "c4", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 32, "l3": 72},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 38)), "l3": list(range(38, 110))},
        "html_creation": {
            "name": "GeodesicOctahedron30GP",
            "face_filter": lambda i, face: True
        }
    },
    "Chamfered_Dodecahedron_all_faces": {
        "t": "ChamferedDodecahedron", "c3": "c3", "l5": "l5", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c3": 80, "l6": 30, "l5": 12},
        "allowed_indices": {"c3": list(range(80)), "l6": list(range(80, 110)), "l5": list(range(110, 122))},
        "html_creation": {
            "name": "ChamferedDodecahedron",
            "face_filter": lambda i, face: True
        }
    },
    "GeodesicIcosahedron_20GP_all_faces": {
        "t": "GeodesicIcosahedron20GP", "c5": "c5", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 30, "l3": 80},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 42)), "l3": list(range(42, 122))},
        "html_creation": {
            "name": "GeodesicIcosahedron20GP",
            "face_filter": lambda i, face: True
        }
    },
    "GeodesicIcosahedron_30GP_all_faces": {
        "t": "GeodesicIcosahedron30GP", "c5": "c5", "c6": "c6", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 80, "l3": 180},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 92)), "l3": list(range(92, 272))},
        "html_creation": {
            "name": "GeodesicIcosahedron30GP",
            "face_filter": lambda i, face: True
        }
    }, 
    
    #########################
    # -- Face-connection -- #
    #########################

    "Triangular_Prism_square_faces": {
        "t": "TriangularPrism", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 6, "l4": 3},
        "allowed_indices": {"c2": list(range(6)), "l4": list(range(6, 9))},
        "html_creation": {
            "name": "TriangularPrism",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Pentagonal_Pyramid_triangular_faces": {
        "t": "PentagonalPyramid", "c5": "c5", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",  
        "exclude_faces": [5],
        "max_components": {"c5": 1, "c2": 5, "l3": 5},
        "allowed_indices": {"c2": list(range(5)), "c5": list(range(5, 6)), "l3": list(range(6, 11))},
        "html_creation": {
            "name": "PentagonalPyramid",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Gyrobifastigium_square_faces": {
        "t": "Gyrobifastigium", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 8, "l4": 4},
        "allowed_indices": {"c2": list(range(8)), "l4": list(range(8, 12))},
        "html_creation": {
            "name": "Gyrobifastigium",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Associahedron_pentagonal_faces": {
        "t": "Associahedron", "c2": "c2", "c3": "c3", "l5": "l5", "topology_type": "Face-connection",  
        "exclude_faces": [4],
        "max_components": {"c3": 2, "c2": 12, "l5": 6},
        "allowed_indices": {"c3": list(range(2)), "c2": list(range(2, 14)), "l5": list(range(14, 20))},
        "html_creation": {
            "name": "Associahedron",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Pentagonal_Prism_square_faces": {
        "t": "PentagonalPrism", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c2": 10, "l4": 5},
        "allowed_indices": {"c2": list(range(10)), "l4": list(range(10, 15))},
        "html_creation": {
            "name": "PentagonalPrism",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Square_Antiprism_triangular_faces": {
        "t": "SquareAntiprism", "c3": "c3", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c3": 8, "l3": 8},
        "allowed_indices": {"c3": list(range(8)), "l3": list(range(8, 16))},
        "html_creation": {
            "name": "SquareAntiprism",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Truncated_Tetrahedron_hexagonal_faces": {
        "t": "TruncatedTetrahedron", "c2": "c2", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 12, "l6": 4},
        "allowed_indices": {"c2": list(range(12)), "l6": list(range(12, 16))},
        "html_creation": {
            "name": "TruncatedTetrahedron",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Triangular_Orthobicupola_square_faces": {
        "t": "TriangularOrthobicupola", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 12, "l4": 6},
        "allowed_indices": {"c2": list(range(12)), "l4": list(range(12, 18))},
        "html_creation": {
            "name": "TriangularOrthobicupola",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Triangular_Orthobicupola_triangular_faces": {
        "t": "TriangularOrthobicupola", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c2": 12, "l3": 8},
        "allowed_indices": {"c2": list(range(12)), "l3": list(range(12, 20))},
        "html_creation": {
            "name": "TriangularOrthobicupola",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Hexagonal_Prism_square_faces": {
        "t": "HexagonalPrism", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [6],
        "max_components": {"c2": 12, "l4": 6},
        "allowed_indices": {"c2": list(range(12)), "l4": list(range(12, 18))},
        "html_creation": {
            "name": "HexagonalPrism",
            "face_filter": lambda i, face, ef=[6]: len(face) not in ef
        }
    },
    "Pentagonal_Antiprism_triangular_faces": {
        "t": "PentagonalAntiprism", "c3": "c3", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c3": 10, "l3": 10},
        "allowed_indices": {"c3": list(range(10)), "l3": list(range(10, 20))},
        "html_creation": {
            "name": "PentagonalAntiprism",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Hexagonal_Antiprism_triangular_faces": {
        "t": "HexagonalAntiprism", "c3": "c3", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [6],
        "max_components": {"c3": 12, "l3": 12},
        "allowed_indices": {"c3": list(range(12)), "l3": list(range(12, 24))},
        "html_creation": {
            "name": "HexagonalAntiprism",
            "face_filter": lambda i, face, ef=[6]: len(face) not in ef
        }
    },
    "Square_Orthobicupola_square_faces": {
        "t": "SquareOrthobicupola", "c3": "c3", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c3": 8, "c2": 8, "l4": 10},
        "allowed_indices": {"c2": list(range(8)), "c3": list(range(8, 16)), "l4": list(range(16, 26))},
        "html_creation": {
            "name": "SquareOrthobicupola",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Square_Gyrobicupola_square_faces": {
        "t": "SquareGyrobicupola", "c3": "c3", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c3": 8, "c2": 8, "l4": 10},
        "allowed_indices": {"c2": list(range(8)), "c3": list(range(8, 16)), "l4": list(range(16, 26))},
        "html_creation": {
            "name": "SquareGyrobicupola",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Pentagonal_Gyrobicupola_square_faces": {
        "t": "PentagonalGyrobicupola", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3,5],
        "max_components": {"c2": 20, "l4": 10},
        "allowed_indices": {"c2": list(range(20)), "l4": list(range(20, 30))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": lambda i, face, ef=[3,5]: len(face) not in ef
        }
    },
    "Truncated_Octahedron_hexagonal_faces": {
        "t": "TruncatedOctahedron", "c2": "c2", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c2": 24, "l6": 8},
        "allowed_indices": {"c2": list(range(24)), "l6": list(range(24, 32))},
        "html_creation": {
            "name": "TruncatedOctahedron",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Pentagonal_Gyrobicupola_square_and_pentagonal_faces": {
        "t": "PentagonalGyrobicupola", "c3": "c3", "c2": "c2", "l4": "l4", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 10, "c3": 10, "l5": 2, "l4": 10},
        "allowed_indices": {"c2": list(range(10)), "c3": list(range(10, 20)), "l5": list(range(20, 22)), "l4": list(range(22, 32))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Pentagonal_Gyrobicupola_triangular_and_pentagonal_faces": {
        "t": "PentagonalGyrobicupola", "c2": "c2", "l3": "l3", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c2": 20, "l5": 2, "l3": 10},
        "allowed_indices": {"c2": list(range(20)), "l5": list(range(20, 22)), "l3": list(range(22, 32))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Rhombicuboctahedron_TetravalentGoldbergtet20TP_square_faces": {
        "t": "TetravalentGoldbergtet20TP", "c3": "c3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c3": 24, "l4": 18},
        "allowed_indices": {"c3": list(range(24)), "l4": list(range(24, 42))},
        "html_creation": {
            "name": "TetravalentGoldbergtet20TP",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Small_Dodecahemidodecahedron_Goldberg_Ambo10GP_pentagonal_faces": {
        "t": "Icosidodecahedron", "c2": "c2", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c2": 30, "l5": 12},
        "allowed_indices": {"c2": list(range(30)), "l5": list(range(30, 42))},
        "html_creation": {
            "name": "Icosidodecahedron",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Chamfered_Cube_hexagonal_faces": {
        "t": "ChamferedCube", "c2": "c2", "c3": "c3", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c3": 8, "c2": 24, "l6": 12},
        "allowed_indices": {"c2": list(range(24)), "c3": list(range(24, 32)), "l6": list(range(32, 44))},
        "html_creation": {
            "name": "ChamferedCube",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Small_Icosihemidodecahedron_Goldberg_Ambo10GP_triangular_faces": {
        "t": "Icosidodecahedron", "c2": "c2", "l3": "l3", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c2": 30, "l3": 20},
        "allowed_indices": {"c2": list(range(30)), "l3": list(range(30, 50))},
        "html_creation": {
            "name": "Icosidodecahedron",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Truncated_Cuboctahedron_square_and_hexagonal_faces": {
        "t": "TruncatedCuboctahedron", "c2": "c2", "l6": "l6", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [8],
        "max_components": {"c2": 48, "l4": 12, "l6": 8},
        "allowed_indices": {"c2": list(range(48)), "l6": list(range(48, 56)), "l4": list(range(56, 68))},
        "html_creation": {
            "name": "TruncatedCuboctahedron",
            "face_filter": lambda i, face, ef=[8]: len(face) not in ef
        }
    },
    "TruncatedIcosahedron_Goldberg_11GP_hexagonal_faces": {
        "t": "Goldberg11GP", "c2": "c2", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c2": 60, "l6": 20},
        "allowed_indices": {"c2": list(range(60)), "l6": list(range(60, 80))},
        "html_creation": {
            "name": "Goldberg11GP",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Rhombicosidodecahedron_square_faces": {
        "t": "Rhombicosidodecahedron", "c2": "c2", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [3,5],
        "max_components": {"c2": 60, "l4": 30},
        "allowed_indices": {"c2": list(range(60)),"l4": list(range(60, 90))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": lambda i, face, ef=[3,5]: len(face) not in ef
        }
    },
    "Rhombicosidodecahedron_pentagonal_and_triangular_faces": {
        "t": "Rhombicosidodecahedron", "c2": "c2", "l3": "l3", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": [4],
        "max_components": {"c2": 60, "l5": 12, "l3": 20},
        "allowed_indices": {"c2": list(range(60)), "l5": list(range(60, 72)), "l3": list(range(72, 92))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": lambda i, face, ef=[4]: len(face) not in ef
        }
    },
    "Rhombicosidodecahedron_pentagonal_and_square_faces": {
        "t": "Rhombicosidodecahedron", "c3": "c3", "l4": "l4", "l5": "l5", "topology_type": "Face-connection",
        "exclude_faces": [3],
        "max_components": {"c3": 60, "l5": 12, "l4": 30},
        "allowed_indices": {"c3": list(range(60)), "l5": list(range(60, 72)), "l4": list(range(72, 102))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": lambda i, face, ef=[3]: len(face) not in ef
        }
    },
    "Rhombicosidodecahedron_triangular_and_square_faces": {
        "t": "Rhombicosidodecahedron", "c3": "c3", "l3": "l3", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c3": 60, "l4": 30, "l3": 20},
        "allowed_indices": {"c3": list(range(60)), "l4": list(range(60, 90)), "l3": list(range(90, 110))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
    "Chamfered_Dodecahedron_hexagonal_faces": {
        "t": "ChamferedDodecahedron", "c2": "c2", "c3": "c3", "l6": "l6", "topology_type": "Face-connection",
        "exclude_faces": [5],
        "max_components": {"c3": 20, "c2": 60, "l6": 30},
        "allowed_indices": {"c3": list(range(12)) + list(range(72, 80)), "c2": list(range(12, 72)), "l6": list(range(80, 110))},
        "html_creation": {
            "name": "ChamferedDodecahedron",
            "face_filter": lambda i, face, ef=[5]: len(face) not in ef
        }
    },
   "Truncated_Icosidodecahedron_square_and_hexagonal_faces": {
        "t": "TruncatedIcosidodecahedron", "c2": "c2", "l6": "l6", "l4": "l4", "topology_type": "Face-connection",
        "exclude_faces": [10],
        "max_components": {"c2": 120, "l4": 30, "l6": 20},
        "allowed_indices": {"c2": list(range(120)), "l6": list(range(120, 140)), "l4": list(range(140, 170))},
        "html_creation": {
            "name": "TruncatedIcosidodecahedron",
            "face_filter": lambda i, face, ef=[10]: len(face) not in ef
        }
    },
    
    ################
    # -- HYBRID -- #
    ################   

    "Triangular_Prism_trigonal_faces": {
        "t": "TriangularPrism", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c2": 6, "l3": 2, "l2": 3},
        "allowed_indices": {"c2": list(range(6)),"l3": list(range(6, 8)),"l2": list(range(8, 11))},
        "html_creation": {
            "name": "TriangularPrism",
            "face_filter": None
        }
    },
    "Gyrobifastigium_triangular_faces": {
        "t": "Gyrobifastigium", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 8, "l3": 4, "l2": 2},
        "allowed_indices": {"c2": list(range(8)), "l3": list(range(8, 12)), "l2": list(range(12, 14))},
        "html_creation": {
            "name": "Gyrobifastigium",
            "face_filter": None
        }
    },
    "Pentagonal_Prism_pentagonal_faces": {
        "t": "PentagonalPrism", "c2": "c2", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},
        "exclude_faces": [],
        "max_components": {"c2": 10, "l5": 2, "l2": 5},
        "allowed_indices": {"c2": list(range(10)),"l5": list(range(10, 12)),"l2": list(range(12, 17))},
        "html_creation": {
            "name": "PentagonalPrism",
            "face_filter": None
        }
    },
    "Elongated_Triangular_Dipyramid_triangular_faces": {
        "t": "ElongatedTriangularDipyramid", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c3": 8, "l3": 6, "l2": 3},
        "allowed_indices": {"c3": list(range(8)), "l3": list(range(8, 14)), "l2": list(range(14, 17))},
        "html_creation": {
            "name": "ElongatedTriangularDipyramid",
            "face_filter": None
        }
    },
    "Square_Antiprism_square_faces": {
        "t": "SquareAntiprism", "c3": "c3", "l4": "l4", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {4},  
        "exclude_faces": [],
        "max_components": {"c3": 8, "l4": 2, "l2": 8},
        "allowed_indices": {"c3": list(range(8)),"l4": list(range(8, 10)),"l2": list(range(10, 18))},
        "html_creation": {
            "name": "SquareAntiprism",
            "face_filter": None
        }
    },
    "Hexagonal_Prism_hexagonal_faces": {
        "t": "HexagonalPrism", "c2": "c2", "l6": "l6", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {6},
        "exclude_faces": [],
        "max_components": {"c2": 12, "l6": 2, "l2": 6},
        "allowed_indices": {"c2": list(range(12)),"l6": list(range(12, 14)),"l2": list(range(14, 20))},
        "html_creation": {
            "name": "HexagonalPrism",
            "face_filter": None
        }
    },
    "Pentagonal_Antiprism_pentagonal_faces": {
        "t": "PentagonalAntiprism", "c3": "c3", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},
        "exclude_faces": [],
        "max_components": {"c3": 10, "l5": 2, "l2": 10},
        "allowed_indices": {"c3": list(range(10)),"l5": list(range(10, 12)),"l2": list(range(12, 22))},
        "html_creation": {
            "name": "PentagonalAntiprism",
            "face_filter": None
        }
    },
    "Truncated_Tetrahedron_trigonal_faces": {
        "t": "TruncatedTetrahedron", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 12, "l3": 4, "l2": 6},
        "allowed_indices": {"c2": list(range(12)),"l3": list(range(12, 16)),"l2": list(range(16, 22))},
        "html_creation": {
            "name": "TruncatedTetrahedron",
            "face_filter": None
        }
    },
    "Elongated_Square_Dipyramid_triangular_faces": {
        "t": "ElongatedSquareDipyramid", "c4": "c4", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c4": 2, "c3": 8, "l3": 8, "l2": 4},
        "allowed_indices": {"c3": list(range(8)), "c4": list(range(8, 10)), "l3": list(range(10, 18)), "l2": list(range(18, 22))},
        "html_creation": {
            "name": "ElongatedSquareDipyramid",
            "face_filter": None
        }
    },
    "Dürer_Solid_triangular_faces": {
        "t": "DürerSolid", "c2": "c2", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c2": 6, "c3": 6, "l3": 2, "l2": 12},
        "allowed_indices": {"c3": list(range(6)), "c2": list(range(6, 12)), "l3": list(range(12, 14)),"l2": list(range(14, 26))},
        "html_creation": {
            "name": "DürerSolid",
            "face_filter": None
        }
    },
    "Hexagonal_Antiprism_hexagonal_faces": {
        "t": "HexagonalAntiprism", "c3": "c3", "l6": "l6", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {6},
        "exclude_faces": [],
        "max_components": {"c3": 12, "l6": 2, "l2": 12},
        "allowed_indices": {"c3": list(range(12)),"l6": list(range(12, 14)),"l2": list(range(14, 26))},
        "html_creation": {
            "name": "HexagonalAntiprism",
            "face_filter": None
        }
    },
    "Associahedron_square_faces": {
        "t": "Associahedron", "c2": "c2", "c3": "c3", "l4": "l4", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {4},  
        "exclude_faces": [],
        "max_components": {"c2": 12, "c3": 2, "l4": 3, "l2": 9},
        "allowed_indices": {"c3": list(range(2)), "c2": list(range(2, 14)), "l4": list(range(14, 17)),"l2": list(range(17, 26))},
        "html_creation": {
            "name": "Associahedron",
            "face_filter": None
        }
    },
    "Elongated_Pentagonal_Dipyramid_triangular_faces": {
        "t": "ElongatedPentagonalDipyramid", "c5": "c5", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c5": 2, "c3": 10, "l3": 10, "l2": 5},
        "allowed_indices": {"c3": list(range(10)), "c5": list(range(10, 12)), "l3": list(range(12, 22)), "l2": list(range(22, 27))},
        "html_creation": {
            "name": "ElongatedPentagonalDipyramid",
            "face_filter": None
        }
    },
    "Chamfered_Tetrahedron_triangular_faces": {
        "t": "ChamferedTetrahedron", "c3": "c3", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 12, "c3": 4, "l3": 4, "l2": 12},
        "allowed_indices": {"c3": list(range(4)), "c2": list(range(4, 16)), "l3": list(range(16, 20)),"l2": list(range(20, 32))},
        "html_creation": {
            "name": "ChamferedTetrahedron",
            "face_filter": None
        }
    },
    "Square_Gyrobicupola_triangular_faces": {
        "t": "SquareGyrobicupola", "c3": "c3", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c3": 8, "c2": 8, "l3": 8, "l2": 8},
        "allowed_indices": {"c2": list(range(8)), "c3": list(range(8, 16)), "l3": list(range(16, 24)), "l2": list(range(24, 32))},
        "html_creation": {
            "name": "SquareGyrobicupola",
            "face_filter": None
        }
    },
    "Pentagonal_Orthobicupola_square_faces": {
        "t": "PentagonalOrthobicupola", "c3": "c3", "c2": "c2", "l2": "l2", "l4": "l4", "topology_type": "Hybrid",
        "included_face_sizes": {4},  
        "exclude_faces": [],
        "max_components": {"c3": 10, "c2": 10, "l4": 10, "l2": 5},
        "allowed_indices": {"c3": list(range(10)), "c2": list(range(10, 20)), "l4": list(range(20, 30)), "l2": list(range(30, 35))},
        "html_creation": {
            "name": "PentagonalOrthobicupola",
            "face_filter": None
        }
    },
    "Square_Orthobicupola_triangular_faces": {
        "t": "SquareOrthobicupola", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c3": 16, "l3": 8, "l2": 12},
        "allowed_indices": {"c3": list(range(16)), "l3": list(range(16, 24)),"l2": list(range(24, 36))},
        "html_creation": {
            "name": "SquareOrthobicupola",
            "face_filter": None
        }
    },
    "Pentagonal_Gyrobicupola_triangular_faces": {
        "t": "PentagonalGyrobicupola", "c3": "c3", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c3": 10, "c2": 10, "l3": 10, "l2": 10},
        "allowed_indices": {"c2": list(range(10)), "c3": list(range(10, 20)), "l3": list(range(20, 30)), "l2": list(range(30, 40))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": None
        }
    },
    "Truncated_Octahedron_square_faces": {
        "t": "TruncatedOctahedron", "c2": "c2", "l2": "l2", "l4": "l4", "topology_type": "Hybrid",
        "included_face_sizes": {4},  
        "exclude_faces": [],
        "max_components": {"c2": 24, "l4": 6, "l2": 12},
        "allowed_indices": {"c2": list(range(24)), "l4": list(range(24, 30)), "l2": list(range(30, 42))},
        "html_creation": {
            "name": "TruncatedOctahedron",
            "face_filter": None
        }
    },
    "Truncated_Cube_trigonal_faces": {
        "t": "TruncatedCube", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3}, 
        "exclude_faces": [],
        "max_components": {"c2": 24, "l3": 8, "l2": 12},
        "allowed_indices": {"c2": list(range(24)),"l3": list(range(24, 32)),"l2": list(range(32, 44))},
        "html_creation": {
            "name": "TruncatedCube",
            "face_filter": None
        }
    },
    "Pentagonal_Orthobicupola_triangular_faces": {
        "t": "PentagonalOrthobicupola", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},  
        "exclude_faces": [],
        "max_components": {"c3": 20, "l3": 10, "l2": 15},
        "allowed_indices": {"c3": list(range(20)), "l3": list(range(20, 30)),"l2": list(range(30, 45))},
        "html_creation": {
            "name": "PentagonalOrthobicupola",
            "face_filter": None
        }
    },
    "Rhombicuboctahedron_TetravalentGoldbergtet20TP_trigonal_faces": {
        "t": "TetravalentGoldbergtet20TP", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c3": 24, "l3": 8, "l2": 24},
        "allowed_indices": {"c3": list(range(24)),"l3": list(range(24, 32)),"l2": list(range(32, 56))},
        "html_creation": {
            "name": "TetravalentGoldbergtet20TP",
            "face_filter": None
        }
    },
    "Chamfered_Octahedron_triangular_faces": {
        "t": "ChamferedOctahedron", "c2": "c2", "c4": "c4", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 24, "c4": 6, "l3": 8, "l2": 24},
        "allowed_indices": {"c4": list(range(6)),"c2": list(range(6, 30)), "l3": list(range(30, 38)), "l2": list(range(38, 62))},
        "html_creation": {
            "name": "ChamferedOctahedron",
            "face_filter": None
        }
    },
    "Chamfered_Cube_square_faces": {
        "t": "ChamferedCube", "c2": "c2", "c3": "c3", "l4": "l4", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {4},
        "exclude_faces": [],
        "max_components": {"c2": 24, "c3": 8, "l4": 6, "l2": 24},
        "allowed_indices": {"c2": list(range(24)),"c3": list(range(24, 32)), "l4": list(range(32, 38)), "l2": list(range(38, 62))},
        "html_creation": {
            "name": "ChamferedCube",
            "face_filter": None
        }
    },
    "Truncated_Joined_Truncated_Tetrahedron_pentagonal_faces": {
        "t": "TruncatedJoinedTruncatedTetrahedron", "c2": "c2", "c3": "c3", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},  
        "exclude_faces": [],
        "max_components": {"c2": 36, "c3": 4, "l5": 12, "l2": 12},
        "allowed_indices": {"c2": list(range(36)), "c3": list(range(36, 40)), "l5": list(range(40, 52)),"l2": list(range(52, 64))},
        "html_creation": {
            "name": "TruncatedJoinedTruncatedTetrahedron",
            "face_filter": None
        }
    },
    "Truncated_Cuboctahedron_hexagonal_faces": {
        "t": "TruncatedCuboctahedron", "c2": "c2", "l6": "l6", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {6},
        "exclude_faces": [],
        "max_components": {"c2": 48, "l6": 8, "l2": 24},
        "allowed_indices": {"c2": list(range(48)),"l6": list(range(48, 56)),"l2": list(range(56, 80))},
        "html_creation": {
            "name": "TruncatedCuboctahedron",
            "face_filter": None
        }
    },
    "Truncated_Cuboctahedron_square_faces": {
        "t": "TruncatedCuboctahedron", "c2": "c2", "l4": "l4", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {4},
        "exclude_faces": [],
        "max_components": {"c2": 48, "l4": 12, "l2": 24},
        "allowed_indices": {"c2": list(range(48)),"l4": list(range(48, 60)),"l2": list(range(60, 84))},
        "html_creation": {
            "name": "TruncatedCuboctahedron",
            "face_filter": None
        }
    },
    "TruncatedIcosahedron_Goldberg_11GP_pentagonal_faces": {
        "t": "Goldberg11GP", "c2": "c2", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},
        "exclude_faces": [],
        "max_components": {"c2": 60, "l5": 12, "l2": 30},
        "allowed_indices": {"c2": list(range(60)),"l5": list(range(60, 72)),"l2": list(range(72, 102))},
        "html_creation": {
            "name": "Goldberg11GP",
            "face_filter": None
        }
    },
    "Truncated_Dodecahedron_triangular_faces": {
        "t": "TruncatedDodecahedron", "c2": "c2", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 60, "l3": 20, "l2": 30},
        "allowed_indices": {"c2": list(range(60)),"l3": list(range(60, 80)),"l2": list(range(80, 110))},
        "html_creation": {
            "name": "TruncatedDodecahedron",
            "face_filter": None
        }
    },
    "Rhombicosidodecahedron_pentagonal_faces": {
        "t": "Rhombicosidodecahedron", "c3": "c3", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},
        "exclude_faces": [],
        "max_components": {"c3": 60, "l5": 12, "l2": 60},
        "allowed_indices": {"c3": list(range(60)),"l5": list(range(60, 72)),"l2": list(range(72, 132))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": None
        }
    },
    "Rhombicosidodecahedron_triangular_faces": {
        "t": "Rhombicosidodecahedron", "c3": "c3", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c3": 60, "l3": 20, "l2": 60},
        "allowed_indices": {"c3": list(range(60)),"l3": list(range(60, 80)),"l2": list(range(80, 140))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": None
        }
    },
    "Chamfered_Icosahedron_triangular_faces": {
        "t": "ChamferedIcosahedron", "c2": "c2", "c5": "c5", "l3": "l3", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {3},
        "exclude_faces": [],
        "max_components": {"c2": 60, "c5": 12, "l3": 20, "l2": 60},
        "allowed_indices": {"c5": list(range(12)),"c2": list(range(12, 72)), "l3": list(range(72, 92)), "l2": list(range(92, 152))},
        "html_creation": {
            "name": "ChamferedIcosahedron",
            "face_filter": None
        }
    },
    "Chamfered_Dodecahedron_Goldberg_20GP_pentagonal_faces": {
        "t": "ChamferedDodecahedron", "c2": "c2", "c3": "c3", "l5": "l5", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {5},
        "exclude_faces": [],
        "max_components": {"c2": 60, "c3": 20, "l5": 12, "l2": 60},
        "allowed_indices": {"c3": list(range(0, 12)) + list(range(72, 80)), "c2": list(range(12, 72)), "l5": list(range(80, 92)), "l2": list(range(92, 152))},
        "html_creation": {
            "name": "ChamferedDodecahedron",
            "face_filter": None
        }
    },
    "Truncated_Icosidodecahedron_hexagonal_faces": {
        "t": "TruncatedIcosidodecahedron", "c2": "c2", "l6": "l6", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {6},
        "exclude_faces": [],
        "max_components": {"c2": 120, "l6": 20, "l2": 60},
        "allowed_indices": {"c2": list(range(120)),"l6": list(range(120, 140)),"l2": list(range(140, 200))},
        "html_creation": {
            "name": "TruncatedIcosidodecahedron",
            "face_filter": None
        }
    },
    "Truncated_Icosidodecahedron_square_faces": {
        "t": "TruncatedIcosidodecahedron", "c2": "c2", "l4": "l4", "l2": "l2", "topology_type": "Hybrid",
        "included_face_sizes": {4},
        "exclude_faces": [],
        "max_components": {"c2": 120, "l4": 30, "l2": 60},
        "allowed_indices": {"c2": list(range(120)),"l4": list(range(120, 150)),"l2": list(range(150, 210))},
        "html_creation": {
            "name": "TruncatedIcosidodecahedron",
            "face_filter": None
        }
    },

    #########################
    # -- Edge-connection -- #
    #########################

    "Lanternshape_triangular": {
        "t": "Lanternshape_triangular", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "l2": 3},
        "allowed_indices": {"c3": [0, 1], "l2": [2, 3, 4]},
        "html_creation": {
            "name": "Lanternshape_triangular",
            "face_filter": lambda i, face: False
        }
    },
    "Tetrahedron": {
        "t": "Tetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "l2": 6},
        "allowed_indices": {"c3": list(range(4)), "l2": list(range(4, 10))},
        "html_creation": {
            "name": "Tetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Triangular_Prism": {
        "t": "TriangularPrism", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 6, "l2": 9},
        "allowed_indices": {"c3": list(range(6)), "l2": list(range(6, 15))},
        "html_creation": {
            "name": "TriangularPrism",
            "face_filter": lambda i, face: False
        }
    },
    "Cube": {
        "t": "Cube", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "l2": 12},
        "allowed_indices": {"c3": list(range(8)), "l2": list(range(8, 20))},
        "html_creation": {
            "name": "Cube",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Prism": {
        "t": "PentagonalPrism", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 10, "l2": 15},
        "allowed_indices": {"c3": list(range(10)), "l2": list(range(10, 25))},
        "html_creation": {
            "name": "PentagonalPrism",
            "face_filter": lambda i, face: False
        }
    },
    "Hexagonal_Prism": {
        "t": "HexagonalPrism", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "l2": 18},
        "allowed_indices": {"c3": list(range(12)), "l2": list(range(12, 30))},
        "html_creation": {
            "name": "HexagonalPrism",
            "face_filter": lambda i, face: False
        }
    },
    "Dürer_Solid": {
        "t": "DürerSolid", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "l2": 18},
        "allowed_indices": {"c3": list(range(12)), "l2": list(range(12, 30))},
        "html_creation": {
            "name": "DürerSolid",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Tetrahedron": {
        "t": "TruncatedTetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "l2": 18},
        "allowed_indices": {"c3": list(range(12)), "l2": list(range(12, 30))},
        "html_creation": {
            "name": "TruncatedTetrahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Associahedron": {
        "t": "Associahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 14, "l2": 21},
        "allowed_indices": {"c3": list(range(14)), "l2": list(range(14, 35))},
        "html_creation": {
            "name": "Associahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Chamfered_Tetrahedron": {
        "t": "ChamferedTetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 16, "l2": 24},
        "allowed_indices": {"c3": list(range(16)), "l2": list(range(16, 40))},
        "html_creation": {
            "name": "ChamferedTetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Dodecahedron": {
        "t": "Dodecahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 20, "l2": 30},
        "allowed_indices": {"c3": list(range(20)), "l2": list(range(20, 50))},
        "html_creation": {
            "name": "Dodecahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Truncated_Octahedron": {
        "t": "TruncatedOctahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "l2": 36},
        "allowed_indices": {"c3": list(range(24)), "l2": list(range(24, 60))},
        "html_creation": {
            "name": "TruncatedOctahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Truncated_Cube": {
        "t": "TruncatedCube", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "l2": 36},
        "allowed_indices": {"c3": list(range(24)), "l2": list(range(24, 60))},
        "html_creation": {
            "name": "TruncatedCube",
            "face_filter": lambda i, face:False
        }
    },
    "Truncated_Triakis_Tetrahedron": {
        "t": "TruncatedTriakisTetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 28, "l2": 42},
        "allowed_indices": {"c3": list(range(28)), "l2": list(range(28, 70))},
        "html_creation": {
            "name": "TruncatedTriakisTetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Chamfered_Cube": {
        "t": "ChamferedCube", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 32, "l2": 48},
        "allowed_indices": {"c3": list(range(32)), "l2": list(range(32, 80))},
        "html_creation": {
            "name": "ChamferedCube",
            "face_filter": lambda i, face: False
        }
    },   
    "Truncated_Joined_Truncated_Tetrahedron": {
        "t": "TruncatedJoinedTruncatedTetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 40, "l2": 60},
        "allowed_indices": {"c3": list(range(40)), "l2": list(range(40, 100))},
        "html_creation": {
            "name": "TruncatedJoinedTruncatedTetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Cuboctahedron": {
        "t": "TruncatedCuboctahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 48, "l2": 72},
        "allowed_indices": {"c3": list(range(48)), "l2": list(range(48, 120))},
        "html_creation": {
            "name": "TruncatedCuboctahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Truncated_Triakis_Octahedron": {
        "t": "TruncatedTriakisOctahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 56, "l2": 84},
        "allowed_indices": {"c3": list(range(56)), "l2": list(range(56, 140))},
        "html_creation": {
            "name": "TruncatedTriakisOctahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Hexpropello_Cube": {
        "t": "HexpropelloCube", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 56, "l2": 84},
        "allowed_indices": {"c3": list(range(56)), "l2": list(range(56, 140))},
        "html_creation": {
            "name": "HexpropelloCube",
            "face_filter": lambda i, face: False
        }
    },
    "TruncatedIcosahedron_Goldberg_11GP": {
        "t": "Goldberg11GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 60, "l2": 90},
        "allowed_indices": {"c3": list(range(60)), "l2": list(range(60, 150))},
        "html_creation": {
            "name": "Goldberg11GP",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Dodecahedron": {
        "t": "TruncatedDodecahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 60, "l2": 90},
        "allowed_indices": {"c3": list(range(60)), "l2": list(range(60, 150))},
        "html_creation": {
            "name": "TruncatedDodecahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Triakis_Hexahedron": {
        "t": "TruncatedTriakisHexahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "l2": 108},
        "allowed_indices": {"c3": list(range(72)), "l2": list(range(72, 180))},
        "html_creation": {
            "name": "TruncatedTriakisHexahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Goldberg_20GP": {
        "t": "Goldberg20GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 80, "l2": 120},
        "allowed_indices": {"c3": list(range(80)), "l2": list(range(80, 200))},
        "html_creation": {
            "name": "Goldberg20GP",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Deltoidal_Icositetrahedron": {
        "t": "TruncatedDeltoidalIcositetrahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 80, "l2": 120},
        "allowed_indices": {"c3": list(range(80)), "l2": list(range(80, 200))},
        "html_creation": {
            "name": "TruncatedDeltoidalIcositetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Chamfered_Dodecahedron": {
        "t": "ChamferedDodecahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 80, "l2": 120},
        "allowed_indices": {"c3": list(range(80)), "l2": list(range(80, 200))},
        "html_creation": {
            "name": "ChamferedDodecahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Truncated_Icosidodecahedron": {
        "t": "TruncatedIcosidodecahedron", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 120, "l2": 180},
        "allowed_indices": {"c3": list(range(120)), "l2": list(range(120, 300))},
        "html_creation": {
            "name": "TruncatedIcosidodecahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Goldberg_30GP": {
        "t": "Goldberg30GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 180, "l2": 270},
        "allowed_indices": {"c3": list(range(180)), "l2": list(range(180, 450))},
        "html_creation": {
            "name": "Goldberg30GP",
            "face_filter": lambda i, face: False
        }
    },
    "Goldberg_22GP": {
        "t": "Goldberg22GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 240, "l2": 360},
        "allowed_indices": {"c3": list(range(240)), "l2": list(range(240, 600))},
        "html_creation": {
            "name": "Goldberg22GP",
            "face_filter": lambda i, face: False
        }
    },
    "Goldberg_40GP": {
        "t": "Goldberg40GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 320, "l2": 480},
        "allowed_indices": {"c3": list(range(320)), "l2": list(range(320, 800))},
        "html_creation": {
            "name": "Goldberg40GP",
            "face_filter": lambda i, face: False
        }
    },
    "Goldberg_33GP": {
        "t": "Goldberg33GP", "c3": "c3", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 540, "l2": 810},
        "allowed_indices": {"c3": list(range(540)), "l2": list(range(540, 1350))},
        "html_creation": {
            "name": "Goldberg33GP",
            "face_filter": lambda i, face: False
        }
    },
    

    ############
    # -- C4 -- #
    ############

    # L2
    "Lanternshape_square": {
        "t": "Lanternshape_square", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 2, "l2": 4},
        "allowed_indices": {"c4": [0, 1], "l2": [2, 3, 4, 5]},
        "html_creation": {
            "name": "Lanternshape_square",
            "face_filter": lambda i, face: False
        }
    },
    "Octahedron": {
        "t": "Octahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "l2": 12},
        "allowed_indices": {"c4": list(range(6)), "l2": list(range(6, 18))},
        "html_creation": {
            "name": "Octahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Square_Antiprism": {
        "t": "SquareAntiprism", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 8, "l2": 16},
        "allowed_indices": {"c4": list(range(8)), "l2": list(range(8, 24))},
        "html_creation": {
            "name": "SquareAntiprism",
            "face_filter": lambda i, face: False
        }
    },
    "Open_Triaugmented_Triangular_Prism": {
        "t": "OpenTriaugmentedTriangularPrism", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 9, "l2": 18},
        "allowed_indices": {"c4": list(range(9)), "l2": list(range(9, 27))},
        "html_creation": {
            "name": "OpenTriaugmentedTriangularPrism",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Antiprism": {
        "t": "PentagonalAntiprism", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 10, "l2": 20},
        "allowed_indices": {"c4": list(range(10)), "l2": list(range(10, 30))},
        "html_creation": {
            "name": "PentagonalAntiprism",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Square_Dipyramid": {
        "t": "ElongatedSquareDipyramid", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 10, "l2": 20},
        "allowed_indices": {"c4": list(range(10)), "l2": list(range(10, 30))},
        "html_creation": {
            "name": "ElongatedSquareDipyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Hexagonal_Antiprism": {
        "t": "HexagonalAntiprism", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l2": 24},
        "allowed_indices": {"c4": list(range(12)), "l2": list(range(12, 36))},
        "html_creation": {
            "name": "HexagonalAntiprism",
            "face_filter": lambda i, face: False
        }
    },
    "Triangular_Orthobicupola": {
        "t": "TriangularOrthobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l2": 24},
        "allowed_indices": {"c4": list(range(12)), "l2": list(range(12, 36))},
        "html_creation": {
            "name": "TriangularOrthobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Cuboctahedron": {
        "t": "Cuboctahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 12, "l2": 24},
        "allowed_indices": {"c4": list(range(12)), "l2": list(range(12, 36))},
        "html_creation": {
            "name": "Cuboctahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Square_Orthobicupola": {
        "t": "SquareOrthobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 16, "l2": 32},
        "allowed_indices": {"c4": list(range(16)), "l2": list(range(16, 48))},
        "html_creation": {
            "name": "SquareOrthobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Square_Gyrobicupola": {
        "t": "SquareGyrobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 16, "l2": 32},
        "allowed_indices": {"c4": list(range(16)), "l2": list(range(16, 48))},
        "html_creation": {
            "name": "SquareGyrobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Triangular_Orthobicupola": {
        "t": "ElongatedTriangularOrthobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 18, "l2": 36},
        "allowed_indices": {"c4": list(range(18)), "l2": list(range(18, 54))},
        "html_creation": {
            "name": "ElongatedTriangularOrthobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Triangular_Gyrobicupola": {
        "t": "ElongatedTriangularGyrobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 18, "l2": 36},
        "allowed_indices": {"c4": list(range(18)), "l2": list(range(18, 54))},
        "html_creation": {
            "name": "ElongatedTriangularGyrobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Orthobicupola": {
        "t": "PentagonalOrthobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 20, "l2": 40},
        "allowed_indices": {"c4": list(range(20)), "l2": list(range(20, 60))},
        "html_creation": {
            "name": "PentagonalOrthobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Gyrobicupola": {
        "t": "PentagonalGyrobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 20, "l2": 40},
        "allowed_indices": {"c4": list(range(20)), "l2": list(range(20, 60))},
        "html_creation": {
            "name": "PentagonalGyrobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Square_Gyrobicupola": {
        "t": "ElongatedSquareGyrobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 24, "l2": 48},
        "allowed_indices": {"c4": list(range(24)), "l2": list(range(24, 72))},
        "html_creation": {
            "name": "ElongatedSquareGyrobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Rhombicuboctahedron_TetravalentGoldberg_tet20TP": {
        "t": "TetravalentGoldbergtet20TP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 24, "l2": 48},
        "allowed_indices": {"c4": list(range(24)), "l2": list(range(24, 72))},
        "html_creation": {
            "name": "TetravalentGoldbergtet20TP",
            "face_filter": lambda i, face: False
        }
    },
    "Icosidodecahedron": {
        "t": "Icosidodecahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "Icosidodecahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Elongated_Pentagonal_Orthobicupola": {
        "t": "ElongatedPentagonalOrthobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "ElongatedPentagonalOrthobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Pentagonal_Gyrobicupola": {
        "t": "ElongatedPentagonalGyrobicupola", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "ElongatedPentagonalGyrobicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Propello_Octahedron": {
        "t": "PropelloOctahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "PropelloOctahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Goldberg_Ambo10GP": {
        "t": "GoldbergAmbo10GP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "GoldbergAmbo10GP",
            "face_filter": lambda i, face: False
        }
    }, 
    "Expanded_Cuboctahedron_TetravalentGoldberg_tet22TP": {
        "t": "TetravalentGoldbergtet22TP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 48, "l2": 96},
        "allowed_indices": {"c4": list(range(48)), "l2": list(range(48, 144))},
        "html_creation": {
            "name": "TetravalentGoldbergtet22TP",
            "face_filter": lambda i, face: False
        }
    },
    "TetravalentGoldberg_tet30TP": {
        "t": "TetravalentGoldbergtet30TP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 54, "l2": 108},
        "allowed_indices": {"c4": list(range(54)), "l2": list(range(54, 162))},
        "html_creation": {
            "name": "TetravalentGoldbergtet30TP",
            "face_filter": lambda i, face: False
        }
    },
    "Rhombicosidodecahedron": {
        "t": "Rhombicosidodecahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 60, "l2": 120},
        "allowed_indices": {"c4": list(range(60)), "l2": list(range(60, 180))},
        "html_creation": {
            "name": "Rhombicosidodecahedron",
            "face_filter": lambda i, face:False
        }
    },
    "TetravalentGoldberg_tet40TP": {
        "t": "TetravalentGoldbergtet40TP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 96, "l2": 192},
        "allowed_indices": {"c4": list(range(96)), "l2": list(range(96, 288))},
        "html_creation": {
            "name": "TetravalentGoldbergtet40TP",
            "face_filter": lambda i, face: False
        }
    },
    "TetravalentGoldberg_tet33TP": {
        "t": "TetravalentGoldbergtet33TP", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 108, "l2": 216},
        "allowed_indices": {"c4": list(range(108)), "l2": list(range(108, 324))},
        "html_creation": {
            "name": "TetravalentGoldbergtet33TP",
            "face_filter": lambda i, face: False
        }
    },
    "Expanded_Icosidodecahedron": {
        "t": "ExpandedIcosidodecahedron", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 120, "l2": 240},
        "allowed_indices": {"c4": list(range(120)), "l2": list(range(120, 360))},
        "html_creation": {
            "name": "ExpandedIcosidodecahedron",
            "face_filter": lambda i, face: False
        }
    },

    ############
    # -- C5 -- #
    ############

    # L2
    "Lanternshape_pentagonal": {
        "t": "Lanternshape_pentagonal", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 2, "l2": 5},
        "allowed_indices": {"c5": [0, 1], "l2": [2, 3, 4, 5, 6]},
        "html_creation": {
            "name": "Lanternshape_pentagonal",
            "face_filter": lambda i, face: False
        }
    },
    "Icosahedron": {
        "t": "Icosahedron", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "l2": 30},
        "allowed_indices": {"c5": list(range(12)), "l2": list(range(12, 42))},
        "html_creation": {
            "name": "Icosahedron",
            "face_filter": lambda i, face:False
        }
    },
    "Pyritohedrally_Expanded_Dodecahedron": {
        "t": "PyritohedrallyExpandedDodecahedron", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 48, "l2": 114},
        "allowed_indices": {"c5": list(range(48)), "l2": list(range(48, 162))},
        "html_creation": {
            "name": "PyritohedrallyExpandedDodecahedron",
            "face_filter": lambda i, face: False
        }
    },

    ############
    # -- C6 -- #
    ############

    # L2
    "Lanternshape_hexagonal": {
        "t": "Lanternshape_hexagonal", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c6": 2, "l2": 6},
        "allowed_indices": {"c6": [0, 1], "l2": [2, 3, 4, 5, 6, 7]},
        "html_creation": {
            "name": "Lanternshape_hexagonal",
            "face_filter": lambda i, face: False
        }
    },

    ############################################
    # -- MIXED VERTEX TYPES (C3+C4, C3+C5...) #
    ############################################

    "Square_Pyramid": {
        "t": "SquarePyramid", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 1, "l2": 8},
        "allowed_indices": {"c3": list(range(4)), "c4": list(range(4, 5)), "l2": list(range(5, 13))},
        "html_creation": {
            "name": "SquarePyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Triangular_Dipyramid": {
        "t": "TriangularDipyramid", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 3, "l2": 9},
        "allowed_indices": {"c3": list(range(2)), "c4": list(range(2, 5)), "l2": list(range(5, 14))},
        "html_creation": {
            "name": "TriangularDipyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Pyramid": {
        "t": "PentagonalPyramid", "c3": "c3", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 5, "c5": 1, "l2": 10},
        "allowed_indices": {"c3": list(range(5)), "c5": list(range(5, 6)), "l2": list(range(6, 16))},
        "html_creation": {
            "name": "PentagonalPyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Gyrobifastigium": {
        "t": "Gyrobifastigium", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 4, "l2": 14},
        "allowed_indices": {"c3": list(range(4)), "c4": list(range(4, 8)), "l2": list(range(8, 22))},
        "html_creation": {
            "name": "Gyrobifastigium",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Dipyramid": {
        "t": "PentagonalDipyramid", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 5, "c5": 2, "l2": 15},
        "allowed_indices": {"c5": list(range(2)), "c4": list(range(2, 7)), "l2": list(range(7, 22))},
        "html_creation": {
            "name": "PentagonalDipyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Triangular_Dipyramid": {
        "t": "ElongatedTriangularDipyramid", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 6, "l2": 15},
        "allowed_indices": {"c4": list(range(6)), "c3": list(range(6, 8)), "l2": list(range(8, 23))},
        "html_creation": {
            "name": "ElongatedTriangularDipyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Tetragonal_Trapezohedron": {
        "t": "TetragonalTrapezohedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 2, "l2": 16},
        "allowed_indices": {"c4": list(range(2)), "c3": list(range(2, 10)), "l2": list(range(10, 26))},
        "html_creation": {
            "name": "TetragonalTrapezohedron",
            "face_filter": lambda i, face: False
        }
    },
    "Snub_Disphenoid": {
        "t": "SnubDisphenoid", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 4, "c5": 4, "l2": 18},
        "allowed_indices": {"c4": list(range(4)), "c5": list(range(4, 8)), "l2": list(range(8, 26))},
        "html_creation": {
            "name": "SnubDisphenoid",
            "face_filter": lambda i, face: False
        }
    },
    "Triaugmented_Triangular_Prism2": {
        "t": "TriaugmentedTriangularPrism", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 3, "c5": 6, "l2": 21},
        "allowed_indices": {"c5": list(range(6)), "c4": list(range(6, 9)), "l2": list(range(9, 30))},
        "html_creation": {
            "name": "TriaugmentedTriangularPrism",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Trapezohedron": {
        "t": "PentagonalTrapezohedron", "c3": "c3", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 10, "c5": 2, "l2": 20},
        "allowed_indices": {"c3": list(range(0, 8)) + list(range(10, 12)), "c5": list(range(8, 10)), "l2": list(range(12, 32))},
        "html_creation": {
            "name": "PentagonalTrapezohedron",
            "face_filter": lambda i, face: False
        }
    },
    "Elongated_Pentagonal_Dipyramid": {
        "t": "ElongatedPentagonalDipyramid", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 10, "c5": 2, "l2": 25},
        "allowed_indices": {"c4": list(range(10)), "c5": list(range(10, 12)), "l2": list(range(12, 37))},
        "html_creation": {
            "name": "ElongatedPentagonalDipyramid",
            "face_filter": lambda i, face: False
        }
    },
    "Rhombic_Dodecahedron": {
        "t": "RhombicDodecahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 6, "l2": 24},
        "allowed_indices": {"c4": list(range(6)), "c3": list(range(6, 14)), "l2": list(range(14, 38))},
        "html_creation": {
            "name": "RhombicDodecahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Hexagonal_Trapezohedron": {
        "t": "HexagonalTrapezohedron", "c3": "c3", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c6": 2, "l2": 24},
        "allowed_indices": {"c6": list(range(2)), "c3": list(range(2, 14)), "l2": list(range(14, 38))},
        "html_creation": {
            "name": "HexagonalTrapezohedron",
            "face_filter": lambda i, face: False
        }
    },
    "Propello_Tetrahedron": {
        "t": "PropelloTetrahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 12, "l2": 30},
        "allowed_indices": {"c4": list(range(12)), "c3": list(range(12, 16)), "l2": list(range(16, 46))},
        "html_creation": {
            "name": "PropelloTetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Tetrakis_Hexahedron": {
        "t": "TetrakisHexahedron", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 8, "l2": 36},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 14)), "l2": list(range(14, 50))},
        "html_creation": {
            "name": "TetrakisHexahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Biscribed_Tetrakis_Hexahedron": {
        "t": "BiscribedTetrakisHexahedron", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 8, "l2": 36},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 14)), "l2": list(range(14, 50))},
        "html_creation": {
            "name": "BiscribedTetrakisHexahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Gyroelongated_Triangular_Bicupola": {
        "t": "GyroelongatedTriangularBicupola", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c5": 12, "l2": 42},
        "allowed_indices": {"c5": list(range(12)), "c4": list(range(12, 18)), "l2": list(range(18, 60))},
        "html_creation": {
            "name": "GyroelongatedTriangularBicupola",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicOctahedron_20GP": {
        "t": "GeodesicOctahedron20GP", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 12, "l2": 48},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 18)), "l2": list(range(18, 66))},
        "html_creation": {
            "name": "GeodesicOctahedron20GP",
            "face_filter": lambda i, face: False
        }
    },
    "Deltoidal_Icositetrahedron": {
        "t": "DeltoidalIcositetrahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 18, "l2": 48},
        "allowed_indices": {"c4": list(range(18)), "c3": list(range(18, 26)), "l2": list(range(18, 74))},
        "html_creation": {
            "name": "DeltoidalIcositetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Chamfered_Octahedron": {
        "t": "ChamferedOctahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 6, "l2": 48},
        "allowed_indices": {"c4": list(range(6)), "c3": list(range(6, 30)), "l2": list(range(30, 78))},
        "html_creation": {
            "name": "ChamferedOctahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Gyroelongated_Square_Bicupola": {
        "t": "GyroelongatedSquareBicupola", "c4": "c4", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 8, "c5": 16, "l2": 56},
        "allowed_indices": {"c5": list(range(16)), "c4": list(range(16, 24)), "l2": list(range(24, 80))},
        "html_creation": {
            "name": "GyroelongatedSquareBicupola",
            "face_filter": lambda i, face: False
        }
    },
    "Tetrated_Dodecahedron": {
        "t": "TetratedDodecahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 24, "l2": 54},
        "allowed_indices": {"c4": list(range(24)), "c3": list(range(24, 28)), "l2": list(range(28, 82))},
        "html_creation": {
            "name": "TetratedDodecahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Propello_Cube": {
        "t": "PropelloCube", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 24, "l2": 60},
        "allowed_indices": {"c4": list(range(24)), "c3": list(range(24, 32)), "l2": list(range(32, 92))},
        "html_creation": {
            "name": "PropelloCube",
            "face_filter": lambda i, face: False
        }
    },
    "Rhombic_Triacontahedron": {
        "t": "RhombicTriacontahedron", "c3": "c3", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 20, "c5": 12, "l2": 60},
        "allowed_indices": {"c5": list(range(12)), "c3": list(range(12, 32)), "l2": list(range(32, 92))},
        "html_creation": {
            "name": "RhombicTriacontahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Pentagonal_Icositetrahedron": {
        "t": "PentagonalIcositetrahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 32, "c4": 6, "l2": 60},
        "allowed_indices": {"c4": list(range(6)), "c3": list(range(6, 38)), "l2": list(range(38, 98))},
        "html_creation": {
            "name": "PentagonalIcositetrahedron",
            "face_filter": lambda i, face: False
        }
    },
    "Tetrakis_Snub_Cube": {
        "t": "TetrakisSnubCube", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 24, "l2": 84},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 30)), "l2": list(range(30, 114))},
        "html_creation": {
            "name": "TetrakisSnubCube",
            "face_filter": lambda i, face: False
        }
    },
    "Pentakis_Dodecahedron": {
        "t": "PentakisDodecahedron", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 20, "l2": 90},
        "allowed_indices": {"c6": list(range(12)) + list(range(24, 32)), "c5": list(range(12, 24)), "l2": list(range(32, 122))},
        "html_creation": {
            "name": "PentakisDodecahedron",
            "face_filter": lambda i, face: False 
        }
    },
    "Biscribed_Pentakis_Dodecahedron": {
        "t": "BiscribedPentakisDodecahedron", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 20, "l2": 90},
        "allowed_indices": {"c6": list(range(12)) + list(range(24, 32)), "c5": list(range(12, 24)), "l2": list(range(32, 122))},
        "html_creation": {
            "name": "BiscribedPentakisDodecahedron",
            "face_filter": lambda i, face: False        
        }
    },
    "Orthotruncated_Propello_Octahedron": {
        "t": "OrthotruncatedPropelloOctahedron", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 24, "l2": 84},
        "allowed_indices": {"c3": list(range(24)), "c4": list(range(24, 48)), "l2": list(range(48, 132))},
        "html_creation": {
            "name": "OrthotruncatedPropelloOctahedron",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicOctahedron_30GP": {
        "t": "GeodesicOctahedron30GP", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 32, "l2": 108},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 38)), "l2": list(range(38, 146))},
        "html_creation": {
            "name": "GeodesicOctahedron30GP",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicOctahedron_40GP": {
        "t": "GeodesicOctahedron40GP", "c4": "c4", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 6, "c6": 60, "l2": 192},
        "allowed_indices": {"c4": list(range(6)), "c6": list(range(6, 66)), "l2": list(range(66, 158))},
        "html_creation": {
            "name": "GeodesicOctahedron40GP",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicIcosahedron_20GP": {
        "t": "GeodesicIcosahedron20GP", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 30, "l2": 120},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 42)), "l2": list(range(42, 162))},
        "html_creation": {
            "name": "GeodesicIcosahedron20GP",
            "face_filter": lambda i, face: False
        }
    },
    "Chamfered_Icosahedron": {
        "t": "ChamferedIcosahedron", "c3": "c3", "c5": "c5", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 60, "c5": 12, "l2": 120},
        "allowed_indices": {"c5": list(range(12)), "c3": list(range(12, 72)), "l2": list(range(72, 192))},
        "html_creation": {
            "name": "ChamferedIcosahedron",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicIcosahedron_30GP": {
        "t": "GeodesicIcosahedron30GP", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 80, "l2": 270},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 92)), "l2": list(range(92, 362))},
        "html_creation": {
            "name": "GeodesicIcosahedron30GP",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicIcosahedron_22GP": {
        "t": "GeodesicIcosahedron22GP", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 110, "l2": 360},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 122)), "l2": list(range(122, 482))},
        "html_creation": {
            "name": "GeodesicIcosahedron22GP",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicIcosahedron_40GP": {
        "t": "GeodesicIcosahedron40GP", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 150, "l2": 480},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 162)), "l2": list(range(162, 542))},
        "html_creation": {
            "name": "GeodesicIcosahedron40GP",
            "face_filter": lambda i, face: False
        }
    },
    "GeodesicIcosahedron_33GP": {
        "t": "GeodesicIcosahedron33GP", "c5": "c5", "c6": "c6", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c5": 12, "c6": 260, "l2": 810},
        "allowed_indices": {"c5": list(range(12)), "c6": list(range(12, 272)), "l2": list(range(272, 1082))},
        "html_creation": {
            "name": "GeodesicIcosahedron33GP",
            "face_filter": lambda i, face: False
        }
    },
    
    #############################
    # -- CUSTOM -- CORE-SHELL --#
    ############################# 

    "coreshellCoreSquarePyramidShellTriangularPrismsql4merged": {
        "t": "coreshellCoreSquarePyramidShellTriangularPrismsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 5, "l2": 13},
        "allowed_indices": {"c3": list(range(0, 2)), "c4": list(range(2, 7)), "l2": list(range(7, 20))},
        "html_creation": {
            "name": "coreshellCoreSquarePyramidShellTriangularPrismsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTetrahedrontric3merged": {
        "t": "coreshellCoreTriangularPrismShellTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 6, "l2": 15},
        "allowed_indices": {"c3": list(range(0, 2)), "c4": list(range(2, 8)), "l2": list(range(8, 23))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreSquarePyramidShellCubesql4merged": {
        "t": "coreshellCoreSquarePyramidShellCubesql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 5, "l2": 16},
        "allowed_indices": {"c3": list(range(0, 4)), "c4": list(range(4, 9)), "l2": list(range(9, 25))},
        "html_creation": {
            "name": "coreshellCoreSquarePyramidShellCubesql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreSquarePyramidShellTriangularPrismsql4edges": {
        "t": "coreshellCoreSquarePyramidShellTriangularPrismsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 9, "l2": 21},
        "allowed_indices": {"c3": list(range(0, 2)), "c4": list(range(2, 11)), "l2": list(range(11, 32))},
        "html_creation": {
            "name": "coreshellCoreSquarePyramidShellTriangularPrismsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTriangularPrismtric3merged": {
        "t": "coreshellCoreTriangularPrismShellTriangularPrismtric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 6, "c4": 6, "l2": 21},
        "allowed_indices": {"c3": list(range(0, 6)), "c4": list(range(6, 12)), "l2": list(range(12, 33))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTriangularPrismtric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreSquarePyramidShellCubesql4edges": {
        "t": "coreshellCoreSquarePyramidShellCubesql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 9, "l2": 24},
        "allowed_indices": {"c3": list(range(0, 4)), "c4": list(range(4, 13)), "l2": list(range(13, 37))},
        "html_creation": {
            "name": "coreshellCoreSquarePyramidShellCubesql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTetrahedrontric3edges": {
        "t": "coreshellCoreTriangularPrismShellTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 2, "c4": 12, "l2": 27},
        "allowed_indices": {"c3": list(range(0, 2)), "c4": list(range(2, 14)), "l2": list(range(14, 41))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3merged": {
        "t": "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 12, "l2": 30},
        "allowed_indices": {"c3": list(range(0, 4)), "c4": list(range(4, 16)), "l2": list(range(16, 46))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTriangularPrismtric3edges": {
        "t": "coreshellCoreTriangularPrismShellTriangularPrismtric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 6, "c4": 12, "l2": 33},
        "allowed_indices": {"c3": list(range(0, 6)), "c4": list(range(6, 18)), "l2": list(range(18, 51))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTriangularPrismtric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCorePentagonalPrismShellPentagonalPrismpentl5merged": {
        "t": "coreshellCorePentagonalPrismShellPentagonalPrismpentl5merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 10, "c4": 10, "l2": 35},
        "allowed_indices": {"c3": list(range(0, 10)), "c4": list(range(10, 20)), "l2": list(range(20, 55))},
        "html_creation": {
            "name": "coreshellCorePentagonalPrismShellPentagonalPrismpentl5merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTetrahedrontric3merged": {
        "t": "coreshellCoreChamferedTetrahedronShellTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 12, "l2": 36},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 20)), "l2": list(range(20, 56))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3merged": {
        "t": "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 18, "c4": 6, "l2": 39},
        "allowed_indices": {"c3": list(range(0, 18)), "c4": list(range(18, 24)), "l2": list(range(24, 63))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6merged": {
        "t": "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 12, "l2": 42},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 24)), "l2": list(range(24, 66))},
        "html_creation": {
            "name": "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3merged": {
        "t": "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 12, "l2": 42},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 24)), "l2": list(range(24, 66))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3merged": {
        "t": "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 16, "c4": 12, "l2": 48},
        "allowed_indices": {"c3": list(range(0, 16)), "c4": list(range(16, 28)), "l2": list(range(28, 76))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3edges": {
        "t": "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 18, "c4": 12, "l2": 51},
        "allowed_indices": {"c3": list(range(0, 18)), "c4": list(range(18, 30)), "l2": list(range(30, 81))},
        "html_creation": {
            "name": "coreshellCoreTriangularPrismShellTruncatedTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3edges": {
        "t": "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 4, "c4": 24, "l2": 54},
        "allowed_indices": {"c3": list(range(0, 4)), "c4": list(range(4, 28)), "l2": list(range(28, 82))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCorePentagonalPrismShellPentagonalPrismpentl5edges": {
        "t": "coreshellCorePentagonalPrismShellPentagonalPrismpentl5edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 10, "c4": 20, "l2": 55},
        "allowed_indices": {"c3": list(range(0, 10)), "c4": list(range(10, 30)), "l2": list(range(30, 85))},
        "html_creation": {
            "name": "coreshellCorePentagonalPrismShellPentagonalPrismpentl5edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4merged": {
        "t": "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4merged", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 30, "l2": 60},
        "allowed_indices": {"c4": list(range(0, 30)), "l2": list(range(30, 90))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTetrahedrontric3edges": {
        "t": "coreshellCoreChamferedTetrahedronShellTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 24, "l2": 60},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 32)), "l2": list(range(32, 92))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTetrahedrontril3merged": {
        "t": "coreshellCoreTruncatedCubeShellTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 24, "l2": 60},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 32)), "l2": list(range(32, 92))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6edges": {
        "t": "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 24, "l2": 66},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 36)), "l2": list(range(36, 102))},
        "html_creation": {
            "name": "coreshellCoreHexagonalPrismShellHexagonalPrismhexl6edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4merged": {
        "t": "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 24, "l2": 66},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 36)), "l2": list(range(36, 102))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3edges": {
        "t": "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 24, "l2": 66},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 36)), "l2": list(range(36, 102))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTriangularPrismtric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedCubeShellSquarePyramidsql4merged": {
        "t": "coreshellCoreChamferedCubeShellSquarePyramidsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 30, "l2": 72},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 38)), "l2": list(range(38, 110))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellSquarePyramidsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTetrahedrontril3merged": {
        "t": "coreshellCoreChamferedOctahedronShellTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 30, "l2": 72},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 38)), "l2": list(range(38, 110))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3edges": {
        "t": "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 16, "c4": 24, "l2": 72},
        "allowed_indices": {"c3": list(range(0, 16)), "c4": list(range(16, 40)), "l2": list(range(40, 112))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTriangularPrismtric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6merged": {
        "t": "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 36, "c4": 12, "l2": 78},
        "allowed_indices": {"c3": list(range(0, 36)), "c4": list(range(36, 48)), "l2": list(range(48, 126))},
        "html_creation": {
            "name": "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3merged": {
        "t": "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 36, "c4": 12, "l2": 78},
        "allowed_indices": {"c3": list(range(0, 36)), "c4": list(range(36, 48)), "l2": list(range(48, 126))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTriangularPrismtril3merged": {
        "t": "coreshellCoreTruncatedCubeShellTriangularPrismtril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 24, "l2": 84},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 48)), "l2": list(range(48, 132))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTriangularPrismtril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellCubesql4merged": {
        "t": "coreshellCoreTruncatedOctahedronShellCubesql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 24, "l2": 84},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 48)), "l2": list(range(48, 132))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellCubesql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3merged": {
        "t": "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 40, "c4": 12, "l2": 84},
        "allowed_indices": {"c3": list(range(0, 40)), "c4": list(range(40, 52)), "l2": list(range(52, 136))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTriangularPrismtril3merged": {
        "t": "coreshellCoreChamferedOctahedronShellTriangularPrismtril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 30, "l2": 96},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 54)), "l2": list(range(54, 150))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTriangularPrismtril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6edges": {
        "t": "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 36, "c4": 24, "l2": 102},
        "allowed_indices": {"c3": list(range(0, 36)), "c4": list(range(36, 60)), "l2": list(range(60, 162))},
        "html_creation": {
            "name": "coreshellCoreHexagonalPrismShellTruncatedOctahedronhexl6edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4edges": {
        "t": "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4edges", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 54, "l2": 108},
        "allowed_indices": {"c4": list(range(0, 54)), "l2": list(range(54, 162))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellSquarePyramidsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3edges": {
        "t": "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 36, "c4": 24, "l2": 102},
        "allowed_indices": {"c3": list(range(0, 36)), "c4": list(range(36, 60)), "l2": list(range(60, 162))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTruncatedTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTetrahedrontril3edges": {
        "t": "coreshellCoreTruncatedCubeShellTetrahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 48, "l2": 108},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 56)), "l2": list(range(56, 164))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTetrahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3merged": {
        "t": "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 52, "c4": 12, "l2": 102},
        "allowed_indices": {"c3": list(range(0, 52)), "c4": list(range(52, 64)), "l2": list(range(64, 166))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3edges": {
        "t": "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 40, "c4": 24, "l2": 108},
        "allowed_indices": {"c3": list(range(0, 40)), "c4": list(range(40, 64)), "l2": list(range(64, 172))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellTruncatedTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4edges": {
        "t": "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 12, "c4": 48, "l2": 114},
        "allowed_indices": {"c3": list(range(0, 12)), "c4": list(range(12, 60)), "l2": list(range(60, 174))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellTriangularPrismsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellChamferedTetrahedrontric3merged": {
        "t": "coreshellCoreChamferedTetrahedronShellChamferedTetrahedrontric3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 56, "c4": 12, "l2": 108},
        "allowed_indices": {"c3": list(range(0, 56)), "c4": list(range(56, 68)), "l2": list(range(68, 176))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellChamferedTetrahedrontric3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4merged": {
        "t": "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4merged", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 60, "l2": 120},
        "allowed_indices": {"c4": list(range(0, 60)), "l2": list(range(60, 180))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedCubeShellSquarePyramidsql4edges": {
        "t": "coreshellCoreChamferedCubeShellSquarePyramidsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 8, "c4": 54, "l2": 120},
        "allowed_indices": {"c3": list(range(0, 8)), "c4": list(range(8, 62)), "l2": list(range(62, 182))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellSquarePyramidsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3edges": {
        "t": "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 52, "c4": 24, "l2": 126},
        "allowed_indices": {"c3": list(range(0, 52)), "c4": list(range(52, 76)), "l2": list(range(76, 202))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellChamferedTetrahedrontric3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTriangularPrismtril3edges": {
        "t": "coreshellCoreTruncatedCubeShellTriangularPrismtril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 48, "l2": 132},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 72)), "l2": list(range(72, 204))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTriangularPrismtril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4merged": {
        "t": "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 48, "l2": 132},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 72)), "l2": list(range(72, 204))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellCubesql4edges": {
        "t": "coreshellCoreTruncatedOctahedronShellCubesql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 48, "l2": 132},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 72)), "l2": list(range(72, 204))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellCubesql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTriangularPrismtril3edges": {
        "t": "coreshellCoreChamferedOctahedronShellTriangularPrismtril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 54, "l2": 144},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 78)), "l2": list(range(78, 222))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTriangularPrismtril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedDodecahedronShellTetrahedrontril3merged": {
        "t": "coreshellCoreTruncatedDodecahedronShellTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 20, "c4": 60, "l2": 150},
        "allowed_indices": {"c3": list(range(0, 20)), "c4": list(range(20, 80)), "l2": list(range(80, 230))},
        "html_creation": {
            "name": "coreshellCoreTruncatedDodecahedronShellTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3merged": {
        "t": "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 84, "c4": 12, "l2": 150},
        "allowed_indices": {"c3": list(range(0, 84)), "c4": list(range(84, 96)), "l2": list(range(96, 246))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3merged": {
        "t": "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "c4": 24, "l2": 156},
        "allowed_indices": {"c3": list(range(0, 72)), "c4": list(range(72, 96)), "l2": list(range(96, 252))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellCubesql4merged": {
        "t": "coreshellCoreTruncatedCuboctahedronShellCubesql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 48, "c4": 48, "l2": 168},
        "allowed_indices": {"c3": list(range(0, 48)), "c4": list(range(48, 96)), "l2": list(range(96, 264))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellCubesql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3merged": {
        "t": "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "c4": 30, "l2": 168},
        "allowed_indices": {"c3": list(range(0, 72)), "c4": list(range(72, 102)), "l2": list(range(102, 270))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3edges": {
        "t": "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 84, "c4": 24, "l2": 174},
        "allowed_indices": {"c3": list(range(0, 84)), "c4": list(range(84, 108)), "l2": list(range(108, 282))},
        "html_creation": {
            "name": "coreshellCoreTruncatedTetrahedronShellTruncatedCubetril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3edges": {
        "t": "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "c4": 48, "l2": 204},
        "allowed_indices": {"c3": list(range(0, 72)), "c4": list(range(72, 120)), "l2": list(range(120, 324))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellTruncatedTetrahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4edges": {
        "t": "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4edges", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c4": 108, "l2": 216},
        "allowed_indices": {"c4": list(range(0, 108)), "l2": list(range(108, 324))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellSquarePyramidsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3merged": {
        "t": "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 88, "c4": 36, "l2": 204},
        "allowed_indices": {"c3": list(range(0, 88)), "c4": list(range(88, 124)), "l2": list(range(124, 328))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3edges": {
        "t": "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "c4": 54, "l2": 216},
        "allowed_indices": {"c3": list(range(0, 72)), "c4": list(range(72, 126)), "l2": list(range(126, 342))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTruncatedTetrahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4edges": {
        "t": "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 24, "c4": 96, "l2": 228},
        "allowed_indices": {"c3": list(range(0, 24)), "c4": list(range(24, 120)), "l2": list(range(120, 348))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellTriangularPrismsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3merged": {
        "t": "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 104, "c4": 30, "l2": 216},
        "allowed_indices": {"c3": list(range(0, 104)), "c4": list(range(104, 134)), "l2": list(range(134, 350))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3edges": {
        "t": "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 88, "c4": 48, "l2": 228},
        "allowed_indices": {"c3": list(range(0, 88)), "c4": list(range(88, 136)), "l2": list(range(136, 364))},
        "html_creation": {
            "name": "coreshellCoreChamferedTetrahedronShellChamferedOctahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4merged": {
        "t": "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 120, "c4": 24, "l2": 228},
        "allowed_indices": {"c3": list(range(0, 120)), "c4": list(range(120, 144)), "l2": list(range(144, 372))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4merged": {
        "t": "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 128, "c4": 24, "l2": 240},
        "allowed_indices": {"c3": list(range(0, 128)), "c4": list(range(128, 152)), "l2": list(range(152, 392))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellCubesql4edges": {
        "t": "coreshellCoreTruncatedCuboctahedronShellCubesql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 48, "c4": 96, "l2": 264},
        "allowed_indices": {"c3": list(range(0, 48)), "c4": list(range(48, 144)), "l2": list(range(144, 408))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellCubesql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3edges": {
        "t": "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 104, "c4": 54, "l2": 264},
        "allowed_indices": {"c3": list(range(0, 104)), "c4": list(range(104, 158)), "l2": list(range(158, 422))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellChamferedTetrahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4edges": {
        "t": "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 120, "c4": 48, "l2": 276},
        "allowed_indices": {"c3": list(range(0, 120)), "c4": list(range(120, 168)), "l2": list(range(168, 444))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellTruncatedOctahedronsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4edges": {
        "t": "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 128, "c4": 48, "l2": 288},
        "allowed_indices": {"c3": list(range(0, 128)), "c4": list(range(128, 176)), "l2": list(range(176, 464))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellTruncatedOctahedronsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedOctahedronShellChamferedCubesql4merged": {
        "t": "coreshellCoreTruncatedOctahedronShellChamferedCubesql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 168, "c4": 24, "l2": 300},
        "allowed_indices": {"c3": list(range(0, 168)), "c4": list(range(168, 192)), "l2": list(range(192, 492))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellChamferedCubesql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6merged": {
        "t": "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 144, "c4": 48, "l2": 312},
        "allowed_indices": {"c3": list(range(0, 144)), "c4": list(range(144, 192)), "l2": list(range(192, 504))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTruncatedCubetril3merged": {
        "t": "coreshellCoreChamferedOctahedronShellTruncatedCubetril3merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 168, "c4": 30, "l2": 312},
        "allowed_indices": {"c3": list(range(0, 168)), "c4": list(range(168, 198)), "l2": list(range(198, 510))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTruncatedCubetril3merged",
            "face_filter": lambda i, face: True
        }
    },
    "coreshell_Core_ChamferedCube_Shell_ChamferedCube_merged": {
        "t": "coreshellCoreChamferedCubeShellChamferedCubemerged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 176, "c4": 24, "l2": 312},
        "allowed_indices": {"c3": list(range(176)), "c4": list(range(176, 200)), "l2": list(range(200, 512))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellChamferedCubemerged",
            "face_filter": lambda i, face: False
        }    
    },
    "coreshellCoreTruncatedOctahedronShellChamferedCubesql4edges": {
        "t": "coreshellCoreTruncatedOctahedronShellChamferedCubesql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 168, "c4": 48, "l2": 348},
        "allowed_indices": {"c3": list(range(0, 168)), "c4": list(range(168, 216)), "l2": list(range(216, 564))},
        "html_creation": {
            "name": "coreshellCoreTruncatedOctahedronShellChamferedCubesql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreChamferedOctahedronShellTruncatedCubetril3edges": {
        "t": "coreshellCoreChamferedOctahedronShellTruncatedCubetril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 168, "c4": 54, "l2": 360},
        "allowed_indices": {"c3": list(range(0, 168)), "c4": list(range(168, 222)), "l2": list(range(222, 582))},
        "html_creation": {
            "name": "coreshellCoreChamferedOctahedronShellTruncatedCubetril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshell_Core_ChamferedCube_Shell_ChamferedCube_edges": {
        "t": "coreshellCoreChamferedCubeShellChamferedCube", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 176, "c4": 48, "l2": 360},
        "allowed_indices": {"c3": list(range(176)), "c4": list(range(176, 224)), "l2": list(range(224, 584))},
        "html_creation": {
            "name": "coreshellCoreChamferedCubeShellChamferedCube",
            "face_filter": lambda i, face: False
        }    
    },
    "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6edges": {
        "t": "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 144, "c4": 96, "l2": 408},
        "allowed_indices": {"c3": list(range(0, 144)), "c4": list(range(144, 240)), "l2": list(range(240, 648))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCuboctahedronShellTruncatedOctahedronhexl6edges",
            "face_filter": lambda i, face: True
        }
    },
    "coreshellCoreTruncatedCubeShellChamferedOctahedrontril3edges": {
        "t": "coreshellCoreTruncatedCubeShellChamferedOctahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 168, "c4": 96, "l2": 444},
        "allowed_indices": {"c3": list(range(0, 168)), "c4": list(range(168, 264)), "l2": list(range(264, 708))},
        "html_creation": {
            "name": "coreshellCoreTruncatedCubeShellChamferedOctahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    
    ##############################
    # -- CUSTOM -- MACRO-MICRO --#
    ##############################
   
    "hollowMacroCubeMicroTruncatedOctahedronsql4merged": {
        "t": "hollowMacroCubeMicroTruncatedOctahedronsql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 96, "c4": 48, "l2": 240},
        "allowed_indices": {"c3": list(range(0, 96)), "c4": list(range(96, 144)), "l2": list(range(144, 384))},
        "html_creation": {
            "name": "hollowMacroCubeMicroTruncatedOctahedronsql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "hollowMacroOctahedronMicroChamferedOctahedrontril3edges": {
        "t": "hollowMacroOctahedronMicroChamferedOctahedrontril3edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 72, "c4": 108, "l2": 324},
        "allowed_indices": {"c3": list(range(0, 72)), "c4": list(range(72, 180)), "l2": list(range(180, 504))},
        "html_creation": {
            "name": "hollowMacroOctahedronMicroChamferedOctahedrontril3edges",
            "face_filter": lambda i, face: True
        }
    },
    "hollowMacroCubeMicroTruncatedOctahedronsql4edges": {
        "t": "hollowMacroCubeMicroTruncatedOctahedronsql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 96, "c4": 96, "l2": 336},
        "allowed_indices": {"c3": list(range(0, 96)), "c4": list(range(96, 192)), "l2": list(range(192, 528))},
        "html_creation": {
            "name": "hollowMacroCubeMicroTruncatedOctahedronsql4edges",
            "face_filter": lambda i, face: True
        }
    },
    "hollowMacroCubeMicroChamferedCubesql4merged": {
        "t": "hollowMacroCubeMicroChamferedCubesql4merged", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 160, "c4": 48, "l2": 336},
        "allowed_indices": {"c3": list(range(0, 160)), "c4": list(range(160, 208)), "l2": list(range(208, 544))},
        "html_creation": {
            "name": "hollowMacroCubeMicroChamferedCubesql4merged",
            "face_filter": lambda i, face: True
        }
    },
    "hollowMacroCubeMicroChamferedCubesql4edges": {
        "t": "hollowMacroCubeMicroChamferedCubesql4edges", "c3": "c3", "c4": "c4", "l2": "l2", "topology_type": "Edge-connection",
        "exclude_faces": None,
        "max_components": {"c3": 160, "c4": 96, "l2": 432},
        "allowed_indices": {"c3": list(range(0, 160)), "c4": list(range(160, 256)), "l2": list(range(256, 688))},
        "html_creation": {
            "name": "hollowMacroCubeMicroChamferedCubesql4edges",
            "face_filter": lambda i, face: True
        }
    }
}    
