from __future__ import annotations
from typing import Any
from .band_mapping import BandMappingTable
from .batch_processor import BatchProcessor
from .processing_report import ProcessingReport
try:
    from qgis.core import QgsTask
except ImportError:  # pragma: no cover
    QgsTask = object

class SpectralBatchTask(QgsTask):  # type: ignore[misc]
    def __init__(self, description: str, processor: BatchProcessor, index_defs: list[dict[str, Any]], mapping_table: BandMappingTable) -> None:
        if QgsTask is not object:
            super().__init__(description, QgsTask.CanCancel)
        self.processor = processor
        self.index_defs = index_defs
        self.mapping_table = mapping_table
        self.report: ProcessingReport | None = None

    def run(self) -> bool:
        cancel_fn = self.isCanceled if hasattr(self, "isCanceled") else None
        progress_fn = (lambda done, total, _name: self.setProgress((done / max(total, 1)) * 100.0)) if hasattr(self, "setProgress") else None
        self.report = self.processor.run(self.index_defs, self.mapping_table, cancel_fn, progress_fn)
        return True
