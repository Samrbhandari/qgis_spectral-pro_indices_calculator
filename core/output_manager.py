from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import numpy as np
from osgeo import gdal
from .. import __version__

class OutputManager:
    def __init__(self, output_root: Path) -> None:
        self.output_root = Path(output_root)

    def write_geotiff(self, index_id: str, category: str, array: np.ndarray, geotransform, crs_wkt: str, nodata_value: float = -9999.0, dtype_name: str = "Float32", compress: str = "DEFLATE", metadata_record: dict[str, Any] | None = None) -> Path:
        safe_cat = category.replace("/", "_").replace("\\", "_")
        out_dir = self.output_root / safe_cat
        meta_dir = self.output_root / "Metadata"
        out_dir.mkdir(parents=True, exist_ok=True)
        meta_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{index_id}.tif"
        gdal_dtype = gdal.GDT_Float64 if dtype_name == "Float64" else gdal.GDT_Float32
        np_dtype = np.float64 if dtype_name == "Float64" else np.float32
        ds = gdal.GetDriverByName("GTiff").Create(str(out_path), array.shape[1], array.shape[0], 1, gdal_dtype, options=[f"COMPRESS={compress}", "TILED=YES"])
        if ds is None:
            raise IOError(f"Failed to create GeoTIFF: {out_path}")
        try:
            ds.SetGeoTransform(geotransform)
            if crs_wkt:
                ds.SetProjection(crs_wkt)
            band = ds.GetRasterBand(1)
            band.SetNoDataValue(float(nodata_value))
            band.WriteArray(np.asarray(array, dtype=np_dtype))
            band.FlushCache()
        finally:
            ds = None
        record = {
            "index_id": index_id,
            "category": category,
            "output_file": str(out_path),
            "dtype": dtype_name,
            "nodata": nodata_value,
            "plugin_version": __version__,
            "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            **(metadata_record or {}),
        }
        (meta_dir / f"{index_id}_metadata.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        return out_path
