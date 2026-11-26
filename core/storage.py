"""JSON persistence with atomic file replacement.

Requirement:
    "All data must survive a restart of the app.
     Storage only keeps the data. All graph computations (suggestions,
     degrees, paths, feed) must run in your Python code on data structures
     held in memory, not through database queries."
"""

import json
import os
import time
from typing import Any


def save(path: str, data: dict[str, Any]) -> None:
    """Safely write data to a JSON file using atomic replacement.

    First writes to a .tmp file, then renames it over the target file.
    Includes a retry loop with exponential backoff to handle Windows
    file locks from OneDrive or indexing services.
    """
    tmp_path = path + ".tmp"

    # Ensure parent directory exists
    parent_dir = os.path.dirname(path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    for attempt in range(5):
        try:
            os.replace(tmp_path, path)
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(0.15 * (attempt + 1))


def load(path: str) -> dict[str, Any] | None:
    """Read data dictionary from JSON file. Returns None if file does not exist."""
    if not os.path.exists(path):
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


class Storage:
    """Atomic JSON storage wrapper."""
    save = staticmethod(save)
    load = staticmethod(load)
