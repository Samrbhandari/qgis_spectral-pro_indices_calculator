"""Spectral Pro Indices Calculator QGIS Plugin."""

from __future__ import annotations

__version__ = "2.0.0"
__author__ = "Samir Rajan Bhandari"


def classFactory(iface):  # noqa: N802
    """QGIS plugin entry point."""
    from .main_plugin import SpectralProPlugin

    return SpectralProPlugin(iface)
