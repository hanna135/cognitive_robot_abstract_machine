"""
The directories of the coraplex resources that the thesis scenes are built from.
"""

from __future__ import annotations

from pathlib import Path

import coraplex
from krrood.patterns.path_enumeration import PathEnumeration

# %% coraplex resource directories


class CoraplexResourceDirectory(PathEnumeration):
    """
    A directory under the resources of the coraplex source checkout.
    """

    OBJECTS = Path(coraplex.__file__).resolve().parents[2] / "resources" / "objects"
    """
    The meshes of the objects placed into a scene.
    """

    WORLDS = Path(coraplex.__file__).resolve().parents[2] / "resources" / "worlds"
    """
    The descriptions of the environments a robot is placed into.
    """
