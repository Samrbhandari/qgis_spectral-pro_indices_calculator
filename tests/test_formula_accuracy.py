from __future__ import annotations
import numpy as np
from spectral_pro_indices_calculator.core.formula_engine import FormulaEngine

def test_ndvi_and_zero_div():
    eng = FormulaEngine()
    out = eng.evaluate("(NIR - RED) / (NIR + RED)", {"NIR": np.array([[0.8, 0.0]]), "RED": np.array([[0.2, 0.0]])})
    assert np.isclose(out[0, 0], 0.6)
    assert np.isnan(out[0, 1])
