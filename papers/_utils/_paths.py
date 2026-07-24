"""NB_ROOT / DATA_DIR discovery (same walk-up pattern as notebooks)."""

from __future__ import annotations

from pathlib import Path


def find_nb_root(start: Path | None = None, *, max_up: int = 6) -> Path:
    """Walk up from ``start`` (default cwd) until both ``data/`` and ``papers/`` exist."""
    root = (start or Path.cwd()).resolve()
    for _ in range(max_up):
        if (root / "data").exists() and (root / "papers").exists():
            return root
        if root.parent == root:
            break
        root = root.parent
    # Fallback: treat start as root even if markers missing (caller may mkdir).
    return (start or Path.cwd()).resolve()


def get_data_dir(start: Path | None = None, *, mkdir: bool = True) -> Path:
    """Return ``{NB_ROOT}/data``, creating it when ``mkdir`` is True."""
    data = find_nb_root(start) / "data"
    if mkdir:
        data.mkdir(exist_ok=True)
    return data
