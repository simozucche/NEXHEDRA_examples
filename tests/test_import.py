"""Minimal smoke tests for NEXHEDRA packaging."""


def test_import():
    """NEXHEDRA should be importable after a normal pip/conda install."""
    import NEXHEDRA  # noqa: F401


def test_poly_forge_exists():
    """The public entry point should be importable and callable."""
    from NEXHEDRA.main import poly_forge
    assert callable(poly_forge)
