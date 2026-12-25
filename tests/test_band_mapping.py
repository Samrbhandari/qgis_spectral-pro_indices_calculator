from __future__ import annotations
import pytest
from spectral_pro_indices_calculator.core.band_mapping import BandMappingTable

def test_independent_roles():
    t = BandMappingTable()
    t.set_role("RED", "/tmp/r1.tif", 1)
    t.set_role("NIR", "/tmp/n1.tif", 1)
    t.set_role("RED", "/tmp/r2.tif", 2)
    assert t.get("RED").source_path == "/tmp/r2.tif"
    assert t.get("NIR").source_path == "/tmp/n1.tif"
    assert t.missing_roles(["RED", "NIR", "SWIR1"]) == ["SWIR1"]
