"""
Spectral Indices Pro — QGIS Plugin
50+ indices across Vegetation, Water, Soil, Stress, Crop, Burn, Built-up categories.
"""

def classFactory(iface):
    from .spectral_pro import SpectralProPlugin
    return SpectralProPlugin(iface)
