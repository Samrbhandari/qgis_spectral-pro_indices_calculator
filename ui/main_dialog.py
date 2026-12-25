from __future__ import annotations
from pathlib import Path
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtGui import QPixmap
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QProgressBar, QPushButton, QTabWidget,
    QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)
from ..core.band_mapping import BandMappingTable

class SpectralMainDialog(QDialog):
    run_requested = pyqtSignal(dict)

    def __init__(self, catalog: dict, parent=None) -> None:
        super().__init__(parent)
        self.catalog = catalog
        self.setWindowTitle("Spectral Pro Indices Calculator")
        self.resize(960, 680)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        plugin_root = Path(__file__).resolve().parent.parent
        for cand in [
            plugin_root / "header.png",
            plugin_root / "banner.png",
            plugin_root / "resources" / "icons" / "banner.png",
        ]:
            if cand.exists():
                px = QPixmap(str(cand))
                if not px.isNull():
                    lbl = QLabel()
                    lbl.setPixmap(px.scaledToWidth(920, Qt.SmoothTransformation))
                    layout.addWidget(lbl)
                    break

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_data_tab(), "1. Input & Sensor")
        self.tabs.addTab(self._build_mapping_tab(), "2. Band Mapping")
        self.tabs.addTab(self._build_indices_tab(), "3. Index Library")
        self.tabs.addTab(self._build_output_tab(), "4. Output")
        self.tabs.addTab(self._build_report_tab(), "5. Report")
        layout.addWidget(self.tabs)

        footer = QHBoxLayout()
        self.progress = QProgressBar()
        self.run_btn = QPushButton("Run Batch")
        self.run_btn.clicked.connect(self._emit_run)
        footer.addWidget(self.progress)
        footer.addWidget(self.run_btn)
        layout.addLayout(footer)

    def _build_data_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.file_list = QListWidget()
        btn = QPushButton("Add Raster Files...")
        btn.clicked.connect(self._choose_files)
        self.sensor_combo = QComboBox()
        self.sensor_combo.addItems(list(self.catalog["sensors"]["presets"].keys()) + ["GENERIC_MULTISPECTRAL"])
        lay.addWidget(btn)
        lay.addWidget(self.file_list)
        lay.addWidget(QLabel("Sensor Preset:"))
        lay.addWidget(self.sensor_combo)
        return w

    def _build_mapping_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        roles = list(self.catalog["bands"]["roles"].keys())
        self.mapping_table = QTableWidget(len(roles), 3)
        self.mapping_table.setHorizontalHeaderLabels(["Spectral Role", "Source Raster", "Band #"])
        for i, role in enumerate(roles):
            self.mapping_table.setItem(i, 0, QTableWidgetItem(role))
            self.mapping_table.setItem(i, 1, QTableWidgetItem(""))
            self.mapping_table.setItem(i, 2, QTableWidgetItem(""))
        lay.addWidget(self.mapping_table)
        return w

    def _build_indices_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search indices...")
        self.index_list = QListWidget()
        self.index_list.setSelectionMode(QListWidget.MultiSelection)
        for item in self.catalog["indices"]["indices"]:
            self.index_list.addItem(f"{item['id']} — {item['name']} [{item['category']}]")
        lay.addWidget(self.search_edit)
        lay.addWidget(self.index_list)
        return w

    def _build_output_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.out_dir_edit = QLineEdit("Spectral_Pro_Output")
        btn = QPushButton("Browse...")
        btn.clicked.connect(self._choose_output_dir)
        self.load_layers_chk = QCheckBox("Load output GeoTIFFs into QGIS")
        self.load_layers_chk.setChecked(True)
        lay.addWidget(self.out_dir_edit)
        lay.addWidget(btn)
        lay.addWidget(self.load_layers_chk)
        return w

    def _build_report_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        lay.addWidget(self.report_text)
        return w

    def output_dir(self) -> str:
        return self.out_dir_edit.text().strip()

    def _choose_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Select Raster Files", "", "Rasters (*.tif *.tiff *.jp2 *.img)")
        for f in files:
            self.file_list.addItem(f)

    def _choose_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.out_dir_edit.setText(folder)

    def _emit_run(self) -> None:
        mapping = BandMappingTable()
        for r in range(self.mapping_table.rowCount()):
            role = self.mapping_table.item(r, 0).text()
            src = self.mapping_table.item(r, 1).text().strip()
            band_txt = self.mapping_table.item(r, 2).text().strip()
            if src and band_txt.isdigit():
                mapping.set_role(role, src, int(band_txt), mode="manual")
        selected = {
            self.index_list.item(i).text().split(" — ", 1)[0]
            for i in range(self.index_list.count())
            if self.index_list.item(i).isSelected()
        }
        chosen = [d for d in self.catalog["indices"]["indices"] if d["id"] in selected]
        self.run_requested.emit({"indices": chosen, "mapping": mapping, "output_dir": self.output_dir(), "load_layers": self.load_layers_chk.isChecked()})

    def show_report(self, report) -> None:
        self.report_text.setPlainText("\n".join(f"{r.index_id}: {r.status} {r.output_path} {r.error}" for r in report.records))
