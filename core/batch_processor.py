from __future__ import annotations
from collections.abc import Callable
from typing import Any
from .band_mapping import BandMappingTable
from .processing_report import IndexRunRecord, ProcessingReport
from .raster_calculator import DatasetCache, RasterCalculator

class BatchProcessor:
    def __init__(self, calculator: RasterCalculator) -> None:
        self._calculator = calculator

    def run(self, index_defs: list[dict[str, Any]], mapping_table: BandMappingTable, is_cancelled: Callable[[], bool] | None = None, on_progress: Callable[[int, int, str], None] | None = None) -> ProcessingReport:
        report = ProcessingReport()
        cache = DatasetCache()
        total = len(index_defs)
        try:
            for idx, index_def in enumerate(index_defs, start=1):
                if is_cancelled and is_cancelled():
                    report.add(IndexRunRecord(index_id=index_def["id"], status="cancelled"))
                    continue
                if on_progress:
                    on_progress(idx - 1, total, index_def["id"])
                try:
                    res = self._calculator.run_index(index_def, mapping_table, cache)
                    status = "warning" if res.validation.warnings else "success"
                    report.add(IndexRunRecord(index_id=index_def["id"], status=status, output_path=str(res.output_path), warnings=list(res.validation.warnings)))
                except Exception as exc:  # noqa: BLE001
                    report.add(IndexRunRecord(index_id=index_def["id"], status="failed", error=str(exc)))
            if on_progress:
                on_progress(total, total, "Complete")
        finally:
            cache.close_all()
        return report
