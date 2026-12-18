<p align="center">
  <img src="./docs/images/NEXHEDRA_logo.png" width="700" alt="NEXHEDRA polyhedra examples">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ChemRxiv-preprint-orange" alt="ChemRxiv preprint">
  <img src="https://img.shields.io/badge/notebooks-reference%20only-lightgrey" alt="Reference only">
  <img src="https://img.shields.io/badge/license-CC--BY--4.0-blue" alt="License">
</p>

<div align="center">

**NEXHEDRA** (Atomistic Polyhedra Forge) automates the generation, screening and optimisation of atomistic polyhedra.

**Reference notebooks accompanying the ChemRxiv preprint**

</div>

> Zucchelli, S. Posocco, P. *NEXHEDRA: A Python toolkit for automated face-, edge- and hybrid-connectivity construction of polyhedral molecular architectures*. ChemRxiv, 2026. DOI: [to be added]

This repository contains the example notebooks, input building blocks and
generated outputs discussed in the preprint. The notebooks are provided
**for reference only**, with pre-computed outputs, and are not meant to be
re-run. The NEXHEDRA source code is **not** included in this repository.
For software availability, see the preprint or contact the author.

## About NEXHEDRA

Built on top of [stk](https://github.com/lukasturcani/stk), [RDKit](https://www.rdkit.org/), and [Open Babel](https://openbabel.org/), NEXHEDRA constructs discrete / composite / core-shell polyhedral structures starting from a library of over 200 convex polyhedral meshes, rising to over 290 when their associated framework topology types are included. Users can also define their own polyhedral meshes and associated framework topologies. These meshes serve as templates for building the target polyhedral structure, using atomistic `.xyz` building blocks of your choice as ingredients.

## Capabilities illustrated

- Automated construction and screening of atomistic polyhedra from building blocks
- Optimisation pipeline for generated structures
- Interactive 3D visualisation in Jupyter via `py3Dmol`

## Notebooks

Walkthroughs and case studies in [`examples/`](./examples):

- [Quick Start - How to build capped_building_blocks](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/Capped_building_blocks.ipynb)
- [Adding new Polyhedral Meshes and associated Framework Topologies](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/adding_new_meshes_and_topologies.ipynb)
- [One single building block functionality - Carbon Fullerenes case study](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/Carbon_based_polyhedra.ipynb)
- [Vertex to index heterotopicity functionality - Boron-Nitride NanoCages case study](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/Boron_based_polyhedra.ipynb)
- [Ratio heterotopicity functionality - POCs (Porous Organic Cages) case study](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/fully_organic_polyhedra.ipynb)
- [Polyhedra of polyhedra - Silicon Zeolites case study](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/Silicon_based_polyhedra.ipynb)
- [The biggest discrete single polyhedral unit - MOCs (Metal Organic Cages) case study](https://colab.research.google.com/github/simozucche/NEXHEDRA_examples/blob/main/examples/metal_organic_polyhedra.ipynb)

## Citation

If you refer to this work, please cite the preprint:

> Zucchelli, S. Posocco, P. *NEXHEDRA: A Python toolkit for automated face-, edge- and hybrid-connectivity construction of polyhedral molecular architectures*. ChemRxiv, 2026. DOI: to be added

## License

The notebooks and example data in this repository are released under the
**MIT License**. This license does not cover the NEXHEDRA software, which is
distributed separately.

## Author

**Simone Zucchelli**, Department of Architecture & Engineering, University of Trieste
📧 simozucche97@gmail.com
