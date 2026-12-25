from __future__ import annotations
import json
from pathlib import Path
from qgis.core import QgsApplication, QgsProject, QgsRasterLayer
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction
from .core.batch_processor import BatchProcessor
from .core.formula_engine import FormulaEngine
from .core.output_manager import OutputManager
from .core.raster_calculator import RasterCalculator
from .core.raster_validator import RasterValidator
from .core.task_manager import SpectralBatchTask
from .ui.main_dialog import SpectralMainDialog

class SpectralProPlugin:
    def __init__(self, iface) -> None:
        self.iface = iface
        self.plugin_dir = Path(__file__).parent
        self.action: QAction | None = None
        self.dialog: SpectralMainDialog | None = None
        self.catalog = self._load_catalog()

    def _load_catalog(self) -> dict:
        db = self.plugin_dir / "database"
        return {
            "satellites": json.loads((db / "satellites.json").read_text(encoding="utf-8")),
            "sensors": json.loads((db / "sensors.json").read_text(encoding="utf-8")),
            "bands": json.loads((db / "band_definitions.json").read_text(encoding="utf-8")),
            "patterns": json.loads((db / "filename_patterns.json").read_text(encoding="utf-8")),
            "indices": json.loads((db / "spectral_indices.json").read_text(encoding="utf-8")),
        }

    def initGui(self) -> None:
        for cand in [self.plugin_dir / "icon.png", self.plugin_dir / "icon.svg", self.plugin_dir / "resources" / "icons" / "icon.svg"]:
            if cand.exists():
                icon = QIcon(str(cand))
                break
        else:
            icon = QIcon()
        self.action = QAction(icon, "Spectral Pro Indices Calculator", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        self.iface.addPluginToRasterMenu("&Spectral Pro", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self) -> None:
        if self.action:
            self.iface.removePluginRasterMenu("&Spectral Pro", self.action)
            self.iface.removeToolBarIcon(self.action)
            self.action = None
        if self.dialog:
            self.dialog.close()
            self.dialog = None

    def run(self) -> None:
        if self.dialog is None:
            self.dialog = SpectralMainDialog(self.catalog, self.iface.mainWindow())
            self.dialog.run_requested.connect(self._start_batch_task)
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()

    def _start_batch_task(self, payload: dict) -> None:
        out_mgr = OutputManager(Path(payload["output_dir"]))
        calc = RasterCalculator(FormulaEngine(), RasterValidator(), out_mgr)
        task = SpectralBatchTask("Spectral Pro Batch", BatchProcessor(calc), payload["indices"], payload["mapping"])
        task.taskCompleted.connect(lambda: self._on_task_finished(task, payload.get("load_layers", True)))
        QgsApplication.taskManager().addTask(task)

    def _on_task_finished(self, task: SpectralBatchTask, load_layers: bool) -> None:
        report = task.report
        if report is None or self.dialog is None:
            return
        out_dir = Path(self.dialog.output_dir())
        report.write_csv(out_dir / "Reports" / "Processing_Report.csv")
        report.write_json(out_dir / "Reports" / "Processing_Report.json")
        self.dialog.show_report(report)
        if load_layers:
            for rec in report.records:
                if rec.status in ("success", "warning") and rec.output_path:
                    layer = QgsRasterLayer(rec.output_path, rec.index_id)
                    if layer.isValid():
                        QgsProject.instance().addMapLayer(layer)
