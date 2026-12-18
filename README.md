<p align="center">
  <img src="./docs/images/NEXHEDRA_logo.png" width="700" alt="NEXHEDRA polyhedra examples">
</p>

<p align="center">
  <a href="https://github.com/simozucche/NEXHEDRA/actions/workflows/Install_check.yml">
    <img src="https://github.com/simozucche/NEXHEDRA/actions/workflows/Install_check.yml/badge.svg" alt="Install check">
  </a>
  <img src="https://img.shields.io/badge/python-3.12-blue" alt="Python">
  <img src="https://img.shields.io/badge/license-LGPL--3.0-blue" alt="License">
</p>

<div align="center">

**NEXHEDRA** (Atomistic Polyhedra Forge) automates the generation, screening and optimisation of atomistic polyhedra.

</div>


Built on top of [stk](https://github.com/lukasturcani/stk), [RDKit](https://www.rdkit.org/), and [Open Babel](https://openbabel.org/), NEXHEDRA lets you construct discrete / composite / core-shell polyhedral structures starting from a library of over 200 convex polyhedral meshes — rising to over 290 when their associated framework topology types are included. You can also model and upload your own polyhedral meshes and associated framework topologies using the built-in functions. These meshes then serve as templates for building the polyhedral structure you're aiming to model, using atomistic .xyz building blocks of your choice as ingredients, with the entire process guided by a user-friendly interface.

## Features

- Automated construction and screening of atomistic polyhedra from building blocks
- Optimization pipeline for generated structures
- Interactive 3D visualization in Jupyter via `py3Dmol`
- Command-line and Python API access through a single entry point (`poly_forge`)

## Installation

### Option 1 — conda environment (recommended)

```bash
git clone https://github.com/simozucche/NEXHEDRA.git
cd NEXHEDRA
conda env create -f environment.yml
conda activate nexhedra
```

### Option 2 — plain pip, in your own environment

```bash
git clone https://github.com/simozucche/NEXHEDRA.git
cd NEXHEDRA
conda create -n nexhedra python=3.12 -y
conda activate nexhedra
pip install -e .
```

### Verify the install

```bash
python -c "from NEXHEDRA.main import poly_forge; poly_forge()"
```

If you see NEXHEDRA run without errors, the install is working. This same check runs automatically on every push via [GitHub Actions](.github/workflows/Install_check.yml).

## Quick start

```python
from NEXHEDRA.main import poly_forge

poly_forge()
```

## Tutorials - Examples

For full walkthroughs, see the notebooks in [`examples/`](./examples), which cover:

- [Quick Start - How to build capped_building_blocks](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/Capped_building_blocks.ipynb)
- [Adding new Polyhedral Meshes and associated Framework Topologies](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/adding_new_meshes_and_topologies.ipynb)
- [One single building block functionality - Carbon Fullerenes case study](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/Carbon_based_polyhedra.ipynb)
- [Vertex to index heterotopicity functionality - Boron-Nitride NanoCages case study](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/Boron_based_polyhedra.ipynb)
- [Ratio heterotopicity functionality - POCs (Porous Organic Cages) case study](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/fully_organic_polyhedra.ipynb)
- [Polyhedra of polyhedra - Silicon Zeolites case study](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/Silicon_based_polyhedra.ipynb)
- [The biggest discrete single polyhedral unit - MOCs (Metal Organic Cages) case study](https://colab.research.google.com/github/simozucche/NEXHEDRA/blob/main/examples/metal_organic_polyhedra.ipynb)

## Documentation

- Reference images/diagrams: [`docs/images/`](./docs/images)
  
## Testing

Run the test suite locally with:

​```bash
pytest tests/test_import.py
​```

Continuous integration is handled via GitHub Actions:
- **`.github/workflows/pytest.yml`** — runs the pytest suite on every push/PR
- **`.github/workflows/install_check.yml`** — verifies the package installs cleanly in a fresh environment

## Citation

If you use NEXHEDRA in your work, please cite it as described in [`CITATION.cff`](./CITATION.cff):

```bibtex
@software{zucchelli_nexhedra,
  author  = {Zucchelli, Simone},
  title   = {NEXHEDRA: Atomistic Polyhedra Forge},
  year    = {2026},
  url     = {https://github.com/simozucche/NEXHEDRA},
  version = {0.1.0}
}
```

## License

This project is licensed under the **GNU Lesser General Public License v3.0 (LGPL-3.0)** — see [LICENSE](./LICENSE) for details.

## Author

**Simone Zucchelli** — Department of Architecture & Engineering, University of Trieste
📧 simozucche97@gmail.com
