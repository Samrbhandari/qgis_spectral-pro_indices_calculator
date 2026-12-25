from __future__ import annotations
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class ValidationSummary:
    valid: bool
    total_pixels: int
    valid_pixels: int
    nodata_pixels: int
    nan_count: int
    inf_count: int
    all_zero: bool
    nodata_only: bool
    out_of_range_count: int
    warnings: tuple[str, ...]

class RasterValidator:
    def validate(self, array: np.ndarray, nodata_value: float = -9999.0, expected_range: tuple[float, float] | None = None) -> ValidationSummary:
        total = int(array.size)
        nodata_mask = np.isclose(array, nodata_value, equal_nan=False) | ~np.isfinite(array)
        nan_count = int(np.isnan(array).sum())
        inf_count = int(np.isinf(array).sum())
        nodata_pixels = int(nodata_mask.sum())
        valid_pixels = total - nodata_pixels
        warnings: list[str] = []
        if total == 0:
            warnings.append("Empty output raster.")
        if valid_pixels == 0:
            warnings.append("Output raster contains only NoData/invalid pixels.")
        valid_vals = array[~nodata_mask]
        all_zero = bool(valid_vals.size > 0 and np.all(valid_vals == 0.0))
        if all_zero:
            warnings.append("Output raster is all-zero.")
        oor = 0
        if expected_range and valid_vals.size > 0:
            low, high = expected_range
            oor = int(((valid_vals < low) | (valid_vals > high)).sum())
            if oor:
                warnings.append(f"{oor} pixels outside [{low}, {high}].")
        return ValidationSummary(total > 0 and valid_pixels > 0 and inf_count == 0, total, valid_pixels, nodata_pixels, nan_count, inf_count, all_zero, valid_pixels == 0, oor, tuple(warnings))
