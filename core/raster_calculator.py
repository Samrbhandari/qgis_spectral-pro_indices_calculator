from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import numpy as np
from osgeo import gdal
from .band_mapping import BandMappingTable
from .error_handler import BandMappingError
from .formula_engine import FormulaEngine
from .output_manager import OutputManager
from .raster_validator import RasterValidator, ValidationSummary

@dataclass(frozen=True)
class CalculationResult:
    index_id: str
    output_path: Path
    validation: ValidationSummary

class DatasetCache:
    def __init__(self) -> None:
        self._cache: dict[str, gdal.Dataset] = {}

    def get_band_array(self, path: str, band_index: int):
        ds = self._cache.get(path)
        if ds is None:
            ds = gdal.Open(path, gdal.GA_ReadOnly)
            if ds is None:
                raise FileNotFoundError(f"Cannot open raster: {path}")
            self._cache[path] = ds
        band = ds.GetRasterBand(band_index)
        arr = band.ReadAsArray().astype(np.float64)
        return arr, band.GetNoDataValue(), ds.GetGeoTransform(), ds.GetProjection() or ""

    def close_all(self) -> None:
        self._cache.clear()

class RasterCalculator:
    def __init__(self, formula_engine: FormulaEngine, validator: RasterValidator, output_manager: OutputManager) -> None:
        self._engine = formula_engine
        self._validator = validator
        self._output_manager = output_manager

    def run_index(self, index_def: dict[str, Any], mapping_table: BandMappingTable, cache: DatasetCache, nodata_value: float = -9999.0) -> CalculationResult:
        required = index_def.get("required_roles", [])
        missing = mapping_table.missing_roles(required)
        if missing:
            raise BandMappingError(f"{index_def['id']} missing required roles: {', '.join(missing)}")
        arrays: dict[str, np.ndarray] = {}
        invalid_mask: np.ndarray | None = None
        ref_gt = None
        ref_crs = ""
        for role in required:
            src = mapping_table.get(role)
            assert src is not None
            arr, src_nodata, gt, crs = cache.get_band_array(src.source_path, src.band_index)
            if ref_gt is None:
                ref_gt, ref_crs = gt, crs
            mask = ~np.isfinite(arr)
            if src_nodata is not None:
                mask |= np.isclose(arr, src_nodata)
            invalid_mask = mask if invalid_mask is None else (invalid_mask | mask)
            arrays[role] = np.where(mask, np.nan, arr)
        raw_out = self._engine.evaluate(index_def["expression"], arrays, index_def.get("constants", {}))
        final_mask = (invalid_mask if invalid_mask is not None else False) | ~np.isfinite(raw_out)
        output_arr = np.where(final_mask, nodata_value, raw_out)
        expected_range = tuple(index_def["expected_range"]) if index_def.get("expected_range") else None
        summary = self._validator.validate(output_arr, nodata_value=nodata_value, expected_range=expected_range)
        out_path = self._output_manager.write_geotiff(
            index_id=index_def["id"],
            category=index_def.get("category", "General"),
            array=output_arr,
            geotransform=ref_gt or (0.0, 1.0, 0.0, 0.0, 0.0, -1.0),
            crs_wkt=ref_crs,
            nodata_value=nodata_value,
            dtype_name=index_def.get("output_dtype", "Float32"),
            metadata_record={"formula": index_def["expression"], "validation": summary.__dict__},
        )
        return CalculationResult(index_id=index_def["id"], output_path=out_path, validation=summary)
