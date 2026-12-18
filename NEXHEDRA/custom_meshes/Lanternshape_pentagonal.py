"""
 --- POLYHEDRON DESCRIPTION ---

Polyhedron graph type: Lanternshape_pentagonal
Framework topology type: Edge-connection

Vertex Categories:
  ditopic vertices (c2): None (0 vertices)
  tritopic vertices (c3): None (0 vertices)
  tetratopic vertices (c4): None (0 vertices)
  pentatopic vertices (c5): [0, 1] (2 vertices)
  hexatopic vertices (c6): None (0 vertices)
    
Linker categories:
  ditopic linkers (l2): [2, 3, 4, 5, 6] (5 linkers)
  tritopic linkers (l3): None (0 vertices)
  tetratopic linkers (l4): None (0 vertices)
  pentatopic linkers (l5): None (0 vertices)
  hexatopic linkers (l6): None (0 vertices)
"""

import stk
from stk.molecular.topology_graphs.topology_graph import Edge
from stk.molecular.topology_graphs.cage import Cage
from stk.molecular.topology_graphs.cage.vertices import NonLinearVertex, LinearVertex

class Lanternshape_pentagonal_edgeconnection(Cage):

    _vertex_prototypes = (
        NonLinearVertex(
            id=0,
            position=[0, 0.5, 0]
        ),
        NonLinearVertex(
            id=1,
            position=[0, -0.5, 0]
        ),
        LinearVertex(
            id=2,
            position=[1, 0, 0]
        ),
        LinearVertex(
            id=3,
            position=[0.309, 0, 0.951]
        ),
        LinearVertex(
            id=4,
            position=[-0.809, 0, 0.588]
        ),
        LinearVertex(
            id=5,
            position=[-0.809, 0, -0.588]
        ),
        LinearVertex(
            id=6,
            position=[0.309, 0, -0.951]
        ),
    )
    _edge_prototypes = (
        stk.Edge(
            id=0,
            vertex1=_vertex_prototypes[0],
            vertex2=_vertex_prototypes[2],
        ),
        stk.Edge(
            id=1,
            vertex1=_vertex_prototypes[0],
            vertex2=_vertex_prototypes[3],
        ),
        stk.Edge(
            id=2,
            vertex1=_vertex_prototypes[0],
            vertex2=_vertex_prototypes[4],
        ),
        stk.Edge(
            id=3,
            vertex1=_vertex_prototypes[0],
            vertex2=_vertex_prototypes[5],
        ),
        stk.Edge(
            id=4,
            vertex1=_vertex_prototypes[1],
            vertex2=_vertex_prototypes[2],
        ),
        stk.Edge(
            id=5,
            vertex1=_vertex_prototypes[1],
            vertex2=_vertex_prototypes[3],
        ),
        stk.Edge(
            id=6,
            vertex1=_vertex_prototypes[1],
            vertex2=_vertex_prototypes[4],
        ),
        stk.Edge(
            id=7,
            vertex1=_vertex_prototypes[1],
            vertex2=_vertex_prototypes[5],
        ),
        stk.Edge(
            id=8,
            vertex1=_vertex_prototypes[0],
            vertex2=_vertex_prototypes[6],
        ),
        stk.Edge(
            id=9,
            vertex1=_vertex_prototypes[1],
            vertex2=_vertex_prototypes[6],
        ),
    )


def Lanternshape_pentagonal(cage_name, cage_folder, **kwargs):

    # Normalize kwargs: always extract just the BuildingBlock mol
    # and separately collect indices if present
    mols = {}
    user_indices = {}

    for _k, val in kwargs.items():
        if isinstance(val, stk.BuildingBlock):
            mols[_k] = val
        elif isinstance(val, str):
            mols[_k] = stk.BuildingBlock.init_from_file(val)
        elif isinstance(val, tuple):
            mol = val[0]
            second = val[1] if len(val) > 1 else None
            if isinstance(mol, str):
                mol = stk.BuildingBlock.init_from_file(mol)
            mols[_k] = mol
            # Only treat second element as indices if it's a list/tuple of ints
            if isinstance(second, (list, tuple)) and all(isinstance(x, int) for x in second):
                user_indices[_k] = tuple(second)
        else:
            raise ValueError(f'Unsupported input type for {_k}: {type(val)}')

    va = {num: 0 for num in range(7)}
    bb = {}

    c5_keys = sorted(k for k in mols if k.startswith('c5_'))
    l2_keys = sorted(k for k in mols if k.startswith('l2_'))

    c5_pool = [0, 1]
    l2_pool = [2, 3, 4, 5, 6]

    # Assign c5 fragments
    if c5_keys:
        per = len(c5_pool) // len(c5_keys)
        for i, key in enumerate(c5_keys):
            if key in user_indices:
                bb[mols[key]] = user_indices[key]
            else:
                bb[mols[key]] = tuple(c5_pool[i*per:(i+1)*per])

    # Assign l2 fragments
    if l2_keys:
        per = len(l2_pool) // len(l2_keys)
        for i, key in enumerate(l2_keys):
            if key in user_indices:
                bb[mols[key]] = user_indices[key]
            else:
                bb[mols[key]] = tuple(l2_pool[i*per:(i+1)*per])

    TOPOLOGY = stk.ConstructedMolecule(
        Lanternshape_pentagonal_edgeconnection(
            building_blocks=bb,
            vertex_alignments=va,
        )
    )
    return TOPOLOGY
