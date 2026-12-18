# -*- coding: utf-8 -*-
# ============================== #
# PLACEMENT-ONLY DUMMY ATOMS     #
# ============================== #
#
# For fragments whose functional groups all share a single physical
# bonder atom (e.g. a bare multitopic metal vertex), stk's placer-atom
# geometry (get_plane_normal / fg_bonder_centroid) collapses to a
# single repeated point and the whole fragment gets an arbitrary
# rotation on placement.
#
# Fix: give each functional group its own persistent "Xe" placer atom,
# positioned along the real bonder->astatine vector in the source .mol
# file. Xe is never a bonder or deleter, so it survives construction
# and the whole optimizer pipeline; strip_dummy_atoms_from_mol2() must
# be called once, right before UFF, to remove it again.

import numpy as np
import stk
from NEXHEDRA.essentials import format_mol2_atom_line

######################################################################################################################################################

DUMMY_PLACER_ELEMENT = "Xe"
DUMMY_ORIENTATION_ELEMENT = "Kr"   # off-axis reference, breaks placer collinearity

_MOL_ELEMENT_COL = slice(31, 34)
_ELEMENT_ATOMIC_NUMBER = {"He": 2, "Ne": 10, "Ar": 18, "Kr": 36, "Xe": 54}


def read_mol_counts(lines):
    n_atoms = int(lines[3][0:3])
    n_bonds = int(lines[3][3:6])
    return n_atoms, n_bonds

######################################################################################################################################################
# One-time fragment prep: inject dummy placer atoms into a .mol file

def _fit_axis_and_residual(points):
    """
    PCA line-fit through `points`. Returns (unit_axis, mean_point,
    max_perpendicular_residual) -- the residual is 0 for perfectly
    collinear points and grows with how far off-line they are.
    """
    pts = np.array(points)
    mean = pts.mean(axis=0)
    centered = pts - mean
    _, _, vt = np.linalg.svd(centered)
    axis = vt[0]
    residual = centered - np.outer(centered @ axis, axis)
    max_perp = float(np.max(np.linalg.norm(residual, axis=1))) if len(pts) else 0.0
    return axis, mean, max_perp

def add_dummy_placer_atoms(
    mol_path,
    output_path,
    dummy_element=DUMMY_PLACER_ELEMENT,
    orientation_element=DUMMY_ORIENTATION_ELEMENT,
    position_fraction=0.3,
    collinearity_tol=1e-3,
):
    """
    Adds two kinds of placement-only dummy atoms:

    1. One `dummy_element` (Xe) per At, along its own bonder->At vector,
       exactly as before -- gives each functional group a distinct
       placer instead of a shared/repeated bonder point.

    2. If the resulting Xe placer set is still collinear -- which is
       ALWAYS true for a ditopic fragment (2 points trivially define a
       line) -- a pair of extra `orientation_element` (Kr) atoms is
       added, symmetric about the Xe-Xe axis (one at +orth_dir*radius,
       one at -orth_dir*radius from the axis midpoint). Using a mirrored
       pair rather than a single off-axis atom keeps the whole placer
       set balanced left/right across the axis, matching the physical
       symmetry of a ditopic linker's two ends, while still breaking
       collinearity so stk's twist about the axis is well-defined.
    """
    lines = open(mol_path).readlines()
    n_atoms, n_bonds = read_mol_counts(lines)
    atom_start = 4
    bond_start = atom_start + n_atoms

    positions, elements = [], []
    for i in range(n_atoms):
        line = lines[atom_start + i]
        x, y, z = float(line[0:10]), float(line[10:20]), float(line[20:30])
        positions.append((x, y, z))
        elements.append(line[_MOL_ELEMENT_COL].strip())

    bonded_to = {}
    for i in range(n_bonds):
        line = lines[bond_start + i]
        a1, a2 = int(line[0:3]), int(line[3:6])
        bonded_to.setdefault(a1, []).append(a2)
        bonded_to.setdefault(a2, []).append(a1)

    new_atom_lines = []
    dummy_positions = []
    added = 0

    for i in range(n_atoms):
        serial = i + 1
        if elements[i] != "At":
            continue
        neighbours = bonded_to.get(serial, [])
        if not neighbours:
            continue
        bonder_serial = neighbours[0]
        bx, by, bz = positions[bonder_serial - 1]
        ix, iy, iz = positions[i]
        dx = bx + position_fraction * (ix - bx)
        dy = by + position_fraction * (iy - by)
        dz = bz + position_fraction * (iz - bz)

        added += 1
        dummy_positions.append((dx, dy, dz))
        new_atom_lines.append(
            f"{dx:10.4f}{dy:10.4f}{dz:10.4f} {dummy_element:<3} "
            "0  0  0  0  0  0  0  0  0  0  0  0\n"
        )
        # deliberately no bond line: see module docstring

    # ---- break residual collinearity with one off-axis orientation atom ----
    if len(dummy_positions) >= 2:
        axis, mean_pt, max_perp = _fit_axis_and_residual(dummy_positions)
        xe_radius = float(np.mean(
            [np.linalg.norm(np.array(p) - mean_pt) for p in dummy_positions]
        ))
        scale = xe_radius if xe_radius > 1e-8 else 1.0

        if (max_perp / scale) < collinearity_tol:
            # --- real molecular centroid (everything except dummy/marker atoms) ---
            body_pts = [
                positions[j] for j in range(n_atoms)
                if elements[j] not in (dummy_element, orientation_element, "At")
            ]
            centroid = np.mean(np.array(body_pts), axis=0) if body_pts else mean_pt

            # --- in-plane radial direction: mean_pt -> centroid, projected      ---
            # --- perpendicular to axis (this is the OLD Kr direction, i.e. the  ---
            # --- vector that used to leave Kr coplanar with centroid/Xe1/Xe2)   ---
            to_centroid   = centroid - mean_pt
            axial_part    = np.dot(to_centroid, axis) * axis
            radial        = to_centroid - axial_part      # already ⊥ axis
            radial_len    = float(np.linalg.norm(radial))

            if radial_len > 1e-6:
                radial_dir = radial / radial_len

                # --- rotate that radial direction 90° about the Xe-Xe axis ---
                # cross(axis, radial_dir) is, by construction, orthogonal to
                # BOTH axis and radial_dir -- i.e. orthogonal to the plane
                # that used to contain centroid/Xe1/Xe2 -- while remaining
                # perpendicular to axis itself, which is what keeps the
                # result equidistant from both Xe atoms (symmetric) once
                # it's placed relative to mean_pt (a point ON the axis)
                # instead of relative to the centroid.
                orth_dir = np.cross(axis, radial_dir)
                orth_len = float(np.linalg.norm(orth_dir))
                if orth_len > 1e-8:
                    orth_dir = orth_dir / orth_len
                    out_radius = radial_len
                else:
                    orth_dir, out_radius = _deterministic_perp(axis), xe_radius
            else:
                # centroid lies exactly on the Xe-Xe axis -- no real-geometry
                # signal to rotate from (fully symmetric fragment); fall
                # back to a deterministic perpendicular
                orth_dir, out_radius = _deterministic_perp(axis), xe_radius

            ox1, oy1, oz1 = mean_pt + orth_dir * out_radius
            ox2, oy2, oz2 = mean_pt - orth_dir * out_radius   # specular twin

            added += 2
            new_atom_lines.append(
                f"{ox1:10.4f}{oy1:10.4f}{oz1:10.4f} {orientation_element:<3} "
                "0  0  0  0  0  0  0  0  0  0  0  0\n"
            )
            new_atom_lines.append(
                f"{ox2:10.4f}{oy2:10.4f}{oz2:10.4f} {orientation_element:<3} "
                "0  0  0  0  0  0  0  0  0  0  0  0\n"
            )

    counts_line = lines[3]
    new_counts_line = f"{n_atoms + added:>3}{n_bonds:>3}" + counts_line[6:]

    new_lines = (
        lines[:3]
        + [new_counts_line]
        + lines[atom_start:bond_start]
        + new_atom_lines
        + lines[bond_start:bond_start + n_bonds]
        + lines[bond_start + n_bonds:]
    )

    with open(output_path, "w") as fh:
        fh.writelines(new_lines)

    return added

######################################################################################################################################################

def deterministic_perp(axis):
    """Unit vector perpendicular to `axis`, chosen deterministically
    (same input -> same output) for fully symmetric fragments."""
    a = np.asarray(axis, dtype=float)
    n = np.linalg.norm(a)
    if n < 1e-12:
        return np.array([1.0, 0.0, 0.0])
    a = a / n
    ref = np.zeros(3)
    ref[np.argmin(np.abs(a))] = 1.0      # world axis least aligned with `a`
    p = np.cross(a, ref)
    return p / np.linalg.norm(p)

######################################################################################################################################################
    
def needs_dummy_placer_atoms(mol_path, collinearity_tol=1e-3):
    """
    True if this fragment's placer geometry is degenerate and needs dummy
    placer atoms: either (a) a bonder atom is shared by >1 astatine (the
    original single-atom multitopic-vertex case), or (b) all bonder atoms
    are collinear. (b) is *always* true for a ditopic fragment, since two
    points trivially define a line with no fixed rotation about it -- so
    every ditopic fragment gets an arbitrary, unvarying twist on
    placement, and every copy of it ends up bonded into the polyhedron
    with the same absolute orientation instead of one tailored to its own
    edge, which is what drives the steric clashes.
    """
    lines = open(mol_path).readlines()
    n_atoms, n_bonds = read_mol_counts(lines)
    atom_start = 4
    bond_start = atom_start + n_atoms

    positions, elements = [], []
    for i in range(n_atoms):
        line = lines[atom_start + i]
        positions.append((float(line[0:10]), float(line[10:20]), float(line[20:30])))
        elements.append(line[_MOL_ELEMENT_COL].strip())

    bonded_to = {}
    for i in range(n_bonds):
        line = lines[bond_start + i]
        a1, a2 = int(line[0:3]), int(line[3:6])
        bonded_to.setdefault(a1, []).append(a2)
        bonded_to.setdefault(a2, []).append(a1)

    bonder_serials, bonder_counts = [], {}
    for i, el in enumerate(elements):
        if el != "At":
            continue
        serial = i + 1
        neighbours = bonded_to.get(serial, [])
        if not neighbours:
            continue
        b = neighbours[0]
        bonder_serials.append(b)
        bonder_counts[b] = bonder_counts.get(b, 0) + 1

    # (a) original shared-atom case
    if any(c > 1 for c in bonder_counts.values()):
        return True

    unique_bonders = list(dict.fromkeys(bonder_serials))
    if len(unique_bonders) < 2:
        return False

    # (b) collinearity check -- catches ditopic (always) and any
    #     accidentally-linear higher-topicity vertex
    pts = np.array([positions[s - 1] for s in unique_bonders])
    diffs = pts[1:] - pts[0]
    norms = np.linalg.norm(diffs, axis=1)
    valid = norms > 1e-8
    if not np.any(valid):
        return False
    axis = diffs[valid][0] / norms[valid][0]
    residual = diffs - np.outer(diffs @ axis, axis)
    max_perp = np.max(np.linalg.norm(residual, axis=1))
    scale = np.max(norms)
    return (max_perp / scale) < collinearity_tol if scale > 1e-8 else True

######################################################################################################################################################
# One-time fragment prep: inject dummy placer atoms into a .mol file

def has_shared_bonder_atom(mol_path):
    """
    True if any bonder atom (the neighbour of an astatine marker) is
    shared by more than one astatine — i.e. this fragment needs dummy
    placer atoms to place correctly.
    """
    lines = open(mol_path).readlines()
    n_atoms, n_bonds = read_mol_counts(lines)
    atom_start = 4
    bond_start = atom_start + n_atoms

    elements = [lines[atom_start + i][_MOL_ELEMENT_COL].strip() for i in range(n_atoms)]

    bonded_to = {}
    for i in range(n_bonds):
        line = lines[bond_start + i]
        a1, a2 = int(line[0:3]), int(line[3:6])
        bonded_to.setdefault(a1, []).append(a2)
        bonded_to.setdefault(a2, []).append(a1)

    bonder_counts = {}
    for i, el in enumerate(elements):
        if el != "At":
            continue
        serial = i + 1
        for nb in bonded_to.get(serial, []):
            bonder_counts[nb] = bonder_counts.get(nb, 0) + 1

    return any(count > 1 for count in bonder_counts.values())
    
######################################################################################################################################################
# Custom functional group factory                                    

class SharedAtomAstatineFactory(stk.FunctionalGroupFactory):

    def __init__(
        self,
        dummy_element=DUMMY_PLACER_ELEMENT,
        orientation_element=DUMMY_ORIENTATION_ELEMENT,
        position_fraction=0.3,
        tolerance=0.3,
    ):
        self._dummy_symbol = dummy_element
        self._orientation_symbol = orientation_element
        self._position_fraction = position_fraction
        self._tolerance = tolerance

    def get_functional_groups(self, molecule):
        atoms = list(molecule.get_atoms())
        pos = molecule.get_position_matrix()

        bonded_to = {}
        for bond in molecule.get_bonds():
            a1, a2 = bond.get_atom1().get_id(), bond.get_atom2().get_id()
            bonded_to.setdefault(a1, []).append(a2)
            bonded_to.setdefault(a2, []).append(a1)

        dummy_number = _ELEMENT_ATOMIC_NUMBER[self._dummy_symbol]
        orient_number = _ELEMENT_ATOMIC_NUMBER[self._orientation_symbol]

        available_dummies = {
            a.get_id() for a in atoms if a.get_atomic_number() == dummy_number
        }
        orientation_dummies = [
            a.get_id() for a in atoms if a.get_atomic_number() == orient_number
        ]

        built = []  # mutable specs, patched below before yielding
        for atom in atoms:
            if atom.get_atomic_number() != 85:  # not astatine
                continue
            astatine_id = atom.get_id()
            neighbours = bonded_to.get(astatine_id, [])
            if not neighbours:
                continue
            bonder_id = neighbours[0]
            bonder_atom = atoms[bonder_id]
            astatine_atom = atoms[astatine_id]

            bx = pos[bonder_id]
            bond_vec = pos[astatine_id] - bx
            bond_len = np.linalg.norm(bond_vec)
            expected_dummy_pos = bx + self._position_fraction * bond_vec

            placer_id, best_d = None, self._tolerance * bond_len
            for d_id in available_dummies:
                d = float(np.linalg.norm(expected_dummy_pos - pos[d_id]))
                if d < best_d:
                    best_d, placer_id = d, d_id

            if placer_id is not None:
                available_dummies.discard(placer_id)
                dummy_atom = atoms[placer_id]
                built.append({
                    "atoms":    [bonder_atom, astatine_atom, dummy_atom],
                    "bonders":  [bonder_atom],
                    "deleters": [astatine_atom],
                    "placers":  [dummy_atom],
                })
            else:
                built.append({
                    "atoms":    [bonder_atom, astatine_atom],
                    "bonders":  [bonder_atom],
                    "deleters": [astatine_atom],
                    "placers":  [bonder_atom],
                })

        # Fold the orientation (Kr) atom(s) into one FG's placer set so
        # they enter stk's overall placer geometry and break the
        # collinearity that otherwise leaves the twist about the
        # linker's long axis arbitrary -- and identical across every
        # copy placed in the cage, which is what was causing the clashes.

        for fg in built:
            yield stk.GenericFunctionalGroup(
                atoms=tuple(fg["atoms"]),
                bonders=tuple(fg["bonders"]),
                deleters=tuple(fg["deleters"]),
                placers=tuple(fg["placers"]),
            )


######################################################################################################################################################
# Cleanup: strip dummy atoms before UFF                              

def strip_dummy_atoms_from_mol2(mol2_path, dummy_elements=(DUMMY_PLACER_ELEMENT, DUMMY_ORIENTATION_ELEMENT), output_path=None):
    """
    Remove every atom of `dummy_elements` from a .mol2 file (and any
    bonds referencing it), renumbering atoms/bonds in place. Meant to
    be called once, on the final structure, right before the
    mol2 -> pdb -> mol -> UFF chain in optimizer.finalize().

    Returns the number of dummy atoms removed.
    """
    if isinstance(dummy_elements, str):
        dummy_elements = (dummy_elements,)
        
    output_path = output_path or mol2_path
    lines = open(mol2_path).readlines()

    sections, order, cur = {}, [], None
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("@<TRIPOS>"):
            cur = stripped
            sections[cur] = []
            order.append(cur)
            continue
        if cur is not None:
            sections[cur].append(line)
        else:
            sections.setdefault("__HEADER__", []).append(line)
            if "__HEADER__" not in order:
                order.insert(0, "__HEADER__")

    atom_section = sections.get("@<TRIPOS>ATOM", [])
    bond_section = sections.get("@<TRIPOS>BOND", [])

    old_to_new, kept_atoms, new_serial = {}, [], 0
    for line in atom_section:
        parts = line.split()
        if len(parts) < 6:
            kept_atoms.append(line)
            continue
        serial = int(parts[0])
        element = parts[5].split(".")[0]
        if element in dummy_elements:
            continue
        new_serial += 1
        old_to_new[serial] = new_serial
        parts[0] = str(new_serial)
        kept_atoms.append(format_mol2_atom_line(parts) + "\n")

    n_removed = len(atom_section) - len(kept_atoms)

    kept_bonds, new_bond_serial = [], 0
    for line in bond_section:
        parts = line.split()
        if len(parts) < 4:
            continue
        a1, a2 = int(parts[1]), int(parts[2])
        if a1 not in old_to_new or a2 not in old_to_new:
            continue
        new_bond_serial += 1
        parts[0] = str(new_bond_serial)
        parts[1] = str(old_to_new[a1])
        parts[2] = str(old_to_new[a2])
        kept_bonds.append("    ".join(parts) + "\n")

    sections["@<TRIPOS>ATOM"] = kept_atoms
    sections["@<TRIPOS>BOND"] = kept_bonds

    if "@<TRIPOS>MOLECULE" in sections and len(sections["@<TRIPOS>MOLECULE"]) >= 2:
        count_parts = sections["@<TRIPOS>MOLECULE"][1].split()
        if len(count_parts) >= 2:
            count_parts[0] = str(len(kept_atoms))
            count_parts[1] = str(len(kept_bonds))
            sections["@<TRIPOS>MOLECULE"][1] = " ".join(count_parts) + "\n"

    out_lines = []
    for sec in order:
        if sec == "__HEADER__":
            out_lines.extend(sections[sec])
            continue
        out_lines.append(sec + "\n")
        out_lines.extend(sections[sec])

    with open(output_path, "w") as fh:
        fh.writelines(out_lines)

    return n_removed
