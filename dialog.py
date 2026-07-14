"""
Spectral Indices Pro — Dialog  v3.0
Developer: Mr. Samir Bhandari, Ph.D. Research Scholar,
           Department of Geography, University of Mumbai
GitHub:    https://github.com/Samrbhandari/qgis_spectral-pro_indices_calculator

Changes in v3.0:
  - Branded header image + plugin logo from uploaded assets
  - MODIS quick-fill removed entirely
  - Browse Bands button: load rasters from disk, multi-select supported
  - Auto Sensor Detection via filename heuristics
  - Developer info panel inside scroll area
  - About dialog with logo and developer info
  - All 52 indices, calculations, and workflows UNCHANGED
"""

import os
import re

from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QGroupBox, QCheckBox, QFileDialog, QLineEdit,
    QMessageBox, QProgressBar, QFrame, QGridLayout,
    QTabWidget, QWidget, QScrollArea, QSizePolicy
)
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtGui import QFont, QPixmap
from qgis.core import QgsProject, QgsRasterLayer

from .indices import (
    INDICES, CATEGORIES, CATEGORY_ORDER, CATEGORY_COLORS,
    BAND_DESCRIPTIONS, SENSOR_BANDS
)

PLUGIN_DIR   = os.path.dirname(__file__)
GITHUB_URL   = "https://github.com/Samrbhandari/qgis_spectral-pro_indices_calculator"
RASTER_FILTER = (
    "Raster files (*.tif *.tiff *.img *.jp2 *.vrt *.nc *.hdf *.h5 "
    "*.ers *.asc *.bil *.bip *.bsq *.ecw *.sid);;"
    "GeoTIFF (*.tif *.tiff);;"
    "ERDAS Imagine (*.img);;"
    "JPEG2000 (*.jp2);;"
    "All files (*)"
)

# ── Sensor detection patterns ─────────────────────────────────────────────────
SENSOR_PATTERNS = [
    (r'LC09|L9C0|landsat.?9|oli.?2',               "Landsat 9 OLI-2",         "high"),
    (r'LC08|L8C0|landsat.?8|(?<![0-9])oli(?!.?2)', "Landsat 8 OLI",           "high"),
    (r'LE07|L7C0|landsat.?7|etm\+?',               "Landsat 7 ETM+",          "high"),
    (r'LT05|L5C0|landsat.?5|\btm\b',               "Landsat 5 TM",            "high"),
    (r'S2[AB]_|sentinel.?2|MSI|T\d{2}[A-Z]{3}',   "Sentinel-2 MSI",          "high"),
    (r'uav|drone|micasense|parrot|sequoia|phantom|mavic|rededge|multispec',
                                                    "UAV/Drone Multispectral", "medium"),
]


def detect_sensor(filepaths):
    """Return (sensor_name, confidence) or (None, None)."""
    combined = " ".join(os.path.basename(p) for p in filepaths)
    for pattern, sensor, conf in SENSOR_PATTERNS:
        if re.search(pattern, combined, re.IGNORECASE):
            return sensor, conf
    return None, None


class SpectralProDialog(QDialog):

    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.iface            = iface
        self.index_checkboxes = {}
        self.setWindowTitle("Spectral Indices Pro  —  52 Indices  |  7 Categories")
        self.resize(740, 700)
        self.setMinimumSize(620, 520)
        self._build_ui()
        self._populate_layers()

    # ══════════════════════════════════════════════════════════════════════════
    #  LAYOUT:
    #  root (QVBoxLayout)
    #   ├─ scroll_area  [stretch=1, takes all space]
    #   │    └─ scroll_widget / scroll_layout
    #   │         ├─ HEADER image
    #   │         ├─ subtitle
    #   │         ├─ §1 Input Layer  (dropdown + Refresh + Browse Bands)
    #   │         ├─ §2 Assign Bands (quick-fill + grid + reference)
    #   │         ├─ §3 Index tabs
    #   │         └─ Developer info panel
    #   ├─ §4 Output Folder   [fixed — always visible]
    #   ├─ progress bar       [fixed — always visible]
    #   ├─ status label       [fixed — always visible]
    #   └─ button row         [fixed — ALWAYS at bottom]
    # ══════════════════════════════════════════════════════════════════════════
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(5)
        root.setContentsMargins(10, 10, 10, 10)

        # ── Scrollable upper section ───────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        sw = QWidget()
        sl = QVBoxLayout(sw)
        sl.setSpacing(6)
        sl.setContentsMargins(2, 2, 6, 2)

        # ── HEADER IMAGE ───────────────────────────────────────────────────
        header_path = os.path.join(PLUGIN_DIR, "header.png")
        if os.path.exists(header_path):
            pix = QPixmap(header_path)
            # Scale to fit dialog width while preserving aspect ratio
            target_w = 680
            scaled = pix.scaledToWidth(min(target_w, pix.width()),
                                        Qt.SmoothTransformation)
            hdr = QLabel()
            hdr.setAlignment(Qt.AlignCenter)
            hdr.setPixmap(scaled)
            hdr.setScaledContents(False)
            hdr.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            sl.addWidget(hdr)
        else:
            # Fallback text if image missing
            fb = QLabel("🛰  Spectral Indices Pro")
            fb.setAlignment(Qt.AlignCenter)
            f = QFont(); f.setPointSize(13); f.setBold(True)
            fb.setFont(f)
            fb.setStyleSheet("color:#1b5e20; padding:4px;")
            sl.addWidget(fb)

        sub = QLabel(
            "52 indices  ·  Vegetation · Water · Soil · Stress · Crop · Burn · Built-up  "
            "·  Landsat 5 / 7 / 8 / 9  ·  Sentinel-2 MSI  ·  UAV/Drone"
        )
        sub.setAlignment(Qt.AlignCenter)
        sub.setWordWrap(True)
        sub.setStyleSheet("color:#555; font-size:9pt;")
        sl.addWidget(sub)

        self._hline(sl)

        # ── §1 · INPUT LAYER ──────────────────────────────────────────────
        lg = QGroupBox("1 · Input Raster Layer")
        lg.setStyleSheet(self._gs())
        lg_v = QVBoxLayout(lg)
        lg_v.setContentsMargins(8, 14, 8, 8)
        lg_v.setSpacing(5)

        # Row A: layer dropdown + refresh
        row_a = QHBoxLayout()
        self.layer_combo = QComboBox()
        self.layer_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.layer_combo.currentIndexChanged.connect(self._on_layer_changed)
        row_a.addWidget(self.layer_combo)
        ref_btn = QPushButton("⟳ Refresh")
        ref_btn.setFixedWidth(72)
        ref_btn.clicked.connect(self._populate_layers)
        ref_btn.setStyleSheet(
            "padding:3px; background:#e8f5e9; border:1px solid #a5d6a7; border-radius:4px;"
        )
        row_a.addWidget(ref_btn)
        lg_v.addLayout(row_a)

        # Row B: Browse Bands + sensor detection badge
        row_b = QHBoxLayout()
        browse_btn = QPushButton("📂  Browse Bands")
        browse_btn.setToolTip(
            "Browse raster files directly from disk.\n"
            "Supported: .tif .tiff .img .jp2 .vrt .nc and all QGIS raster formats.\n"
            "Files load into QGIS automatically. Sensor is auto-detected from filenames."
        )
        browse_btn.setStyleSheet(
            "padding:4px 10px; background:#e3f2fd; border:1px solid #1e88e5;"
            "border-radius:4px; font-weight:bold; font-size:9pt; color:#0d47a1;"
        )
        browse_btn.clicked.connect(self._browse_bands)
        row_b.addWidget(browse_btn)
        row_b.addStretch()

        self.detect_lbl = QLabel("")
        self.detect_lbl.setStyleSheet(
            "font-size:8.5pt; color:#1b5e20; padding:2px 6px;"
            "background:#e8f5e9; border:1px solid #a5d6a7; border-radius:3px;"
        )
        self.detect_lbl.setVisible(False)
        row_b.addWidget(self.detect_lbl)
        lg_v.addLayout(row_b)
        sl.addWidget(lg)

        # ── §2 · ASSIGN BANDS ─────────────────────────────────────────────
        bg = QGroupBox("2 · Assign Bands")
        bg.setStyleSheet(self._gs())
        bg_v = QVBoxLayout(bg)
        bg_v.setContentsMargins(8, 14, 8, 8)
        bg_v.setSpacing(5)

        # Quick-fill buttons — MODIS REMOVED
        sf_row = QHBoxLayout()
        sf_row.setSpacing(4)
        ql = QLabel("Quick-fill:")
        ql.setStyleSheet("font-size:9pt; font-weight:bold;")
        sf_row.addWidget(ql)

        _sensor_btns = {
            "Landsat 5 TM":          ("L5 TM",    "#fff8e1", "#f9a825"),
            "Landsat 7 ETM+":        ("L7 ETM+",  "#fff3e0", "#fb8c00"),
            "Landsat 8 OLI":         ("L8 OLI",   "#e8f5e9", "#43a047"),
            "Landsat 9 OLI-2":       ("L9 OLI-2", "#e3f2fd", "#1e88e5"),
            "Sentinel-2 MSI":        ("S-2 MSI",  "#fce4ec", "#e53935"),
            "UAV/Drone Multispectral": ("Drone",   "#f5f5f5", "#757575"),
        }
        for sensor, (lbl_text, bg_col, bd_col) in _sensor_btns.items():
            btn = QPushButton(lbl_text)
            btn.setFixedHeight(24)
            btn.setToolTip(f"Auto-assign band numbers for {sensor}")
            btn.setStyleSheet(
                f"padding:2px 6px; background:{bg_col}; border:1px solid {bd_col};"
                f"border-radius:4px; font-size:8pt;"
            )
            btn.clicked.connect(lambda checked, s=sensor: self._autofill_bands(s))
            sf_row.addWidget(btn)
        sf_row.addStretch()
        bg_v.addLayout(sf_row)

        # Band combo grid
        grid = QGridLayout()
        grid.setSpacing(4)
        grid.setColumnStretch(1, 1)
        self.band_combos = {}
        for ri, (key, desc) in enumerate(BAND_DESCRIPTIONS.items()):
            lbl = QLabel(desc + ":")
            lbl.setStyleSheet("font-size:9pt;")
            combo = QComboBox()
            combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.band_combos[key] = combo
            grid.addWidget(lbl, ri, 0)
            grid.addWidget(combo, ri, 1)
        bg_v.addLayout(grid)

        ref_lbl = QLabel(
            "<span style='font-size:8pt; color:#555;'>"
            "<b>Band reference — </b>"
            "L5/L7: Blue=1 Green=2 Red=3 NIR=4 SWIR1=5 SWIR2=7  |  "
            "L8/L9: Blue=2 Green=3 Red=4 NIR=5 SWIR1=6 SWIR2=7  |  "
            "S-2: Blue=2 Green=3 Red=4 RedEdge=5 NIR=8 SWIR1=11 SWIR2=12"
            "</span>"
        )
        ref_lbl.setWordWrap(True)
        bg_v.addWidget(ref_lbl)
        sl.addWidget(bg)

        # ── §3 · INDEX SELECTION TABS ─────────────────────────────────────
        idx_grp = QGroupBox("3 · Select Indices to Calculate")
        idx_grp.setStyleSheet(self._gs())
        ig_v = QVBoxLayout(idx_grp)
        ig_v.setContentsMargins(8, 14, 8, 8)
        ig_v.setSpacing(5)

        # Global select row
        g_row = QHBoxLayout()
        g_row.setSpacing(4)
        all_btn  = QPushButton("☑ All")
        none_btn = QPushButton("☐ None")
        for b in (all_btn, none_btn):
            b.setFixedHeight(22)
            b.setStyleSheet(
                "padding:2px 10px; border-radius:3px;"
                "background:#f5f5f5; border:1px solid #ccc; font-size:9pt;"
            )
        all_btn.clicked.connect(lambda: self._set_all(True))
        none_btn.clicked.connect(lambda: self._set_all(False))
        g_row.addWidget(QLabel("<b>Global:</b>"))
        g_row.addWidget(all_btn)
        g_row.addWidget(none_btn)
        g_row.addStretch()
        g_row.addWidget(QLabel(
            f"<span style='color:#666; font-size:9pt;'>Total: {len(INDICES)} indices</span>"
        ))
        ig_v.addLayout(g_row)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            "QTabBar::tab{padding:4px 7px; font-size:9pt;}"
            "QTabBar::tab:selected{font-weight:bold;}"
        )
        self.tabs.setMinimumHeight(250)

        for cat in CATEGORY_ORDER:
            if cat not in CATEGORIES:
                continue
            color       = CATEGORY_COLORS.get(cat, "#333")
            cat_indices = CATEGORIES[cat]

            tab_w = QWidget()
            tab_v = QVBoxLayout(tab_w)
            tab_v.setSpacing(2)
            tab_v.setContentsMargins(4, 4, 4, 4)

            # Per-category controls
            cr = QHBoxLayout()
            cr.setSpacing(3)
            ca = QPushButton("All")
            cn = QPushButton("None")
            for b in (ca, cn):
                b.setFixedHeight(20)
                b.setStyleSheet(
                    "padding:1px 8px; border-radius:3px;"
                    "background:#f5f5f5; border:1px solid #ccc; font-size:8pt;"
                )
            ca.clicked.connect(lambda chk, c=cat_indices: self._set_cat(c, True))
            cn.clicked.connect(lambda chk, c=cat_indices: self._set_cat(c, False))
            cr.addWidget(ca); cr.addWidget(cn); cr.addStretch()
            tab_v.addLayout(cr)

            inner_scroll = QScrollArea()
            inner_scroll.setWidgetResizable(True)
            inner_scroll.setFrameShape(QFrame.NoFrame)
            inner_w = QWidget()
            inner_v = QVBoxLayout(inner_w)
            inner_v.setSpacing(0)
            inner_v.setContentsMargins(0, 0, 0, 0)

            for idx_name in cat_indices:
                meta  = INDICES[idx_name]
                row_w = QWidget()
                row_l = QHBoxLayout(row_w)
                row_l.setContentsMargins(2, 1, 2, 1)
                row_l.setSpacing(5)

                chk = QCheckBox()
                chk.setChecked(True)
                self.index_checkboxes[idx_name] = chk
                row_l.addWidget(chk)

                name_l = QLabel(f"<b><span style='color:{color}'>{idx_name}</span></b>")
                name_l.setFixedWidth(62)
                name_l.setStyleSheet("font-size:9pt;")
                row_l.addWidget(name_l)

                full_l = QLabel(meta["full_name"])
                full_l.setStyleSheet("color:#333; font-size:9pt;")
                full_l.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
                row_l.addWidget(full_l)

                band_str = ", ".join(meta["bands"])
                b_lbl = QLabel(
                    f"<span style='color:#999; font-size:8pt;'>[{band_str}]</span>"
                )
                b_lbl.setToolTip(
                    f"<b>{idx_name}</b> — {meta['full_name']}<br>"
                    f"<b>Bands needed:</b> {band_str}<br>"
                    f"<b>Formula:</b> {meta['formula']}<br>"
                    f"<b>Range:</b> {meta['range']}<br>"
                    f"<b>Tip:</b> {meta['tip']}"
                )
                row_l.addWidget(b_lbl)
                inner_v.addWidget(row_w)

            inner_v.addStretch()
            inner_scroll.setWidget(inner_w)
            tab_v.addWidget(inner_scroll)
            self.tabs.addTab(tab_w, f"{cat} ({len(cat_indices)})")

        ig_v.addWidget(self.tabs)
        sl.addWidget(idx_grp)

        # ── DEVELOPER INFO PANEL ───────────────────────────────────────────
        self._hline(sl)
        dev_frame = QFrame()
        dev_frame.setStyleSheet(
            "QFrame{background:#f0f4f8; border:1px solid #b0bec5; border-radius:6px;}"
        )
        dev_v = QVBoxLayout(dev_frame)
        dev_v.setContentsMargins(12, 8, 12, 8)
        dev_v.setSpacing(2)

        # Optional logo next to text
        logo_row = QHBoxLayout()
        logo_row.addStretch()
        icon_path = os.path.join(PLUGIN_DIR, "icon.png")
        if os.path.exists(icon_path):
            logo_pix = QPixmap(icon_path).scaledToHeight(52, Qt.SmoothTransformation)
            logo_lbl = QLabel()
            logo_lbl.setPixmap(logo_pix)
            logo_lbl.setAlignment(Qt.AlignCenter)
            logo_row.addWidget(logo_lbl)
        logo_row.addStretch()
        dev_v.addLayout(logo_row)

        for text, style in [
            ("Developed by",
             "font-size:8pt; color:#777; font-weight:normal;"),
            ("Mr. Samir Bhandari",
             "font-size:11pt; font-weight:bold; color:#1b5e20;"),
            ("Ph.D. Research Scholar",
             "font-size:9pt; color:#444;"),
            ("Department of Geography",
             "font-size:9pt; color:#444;"),
            ("University of Mumbai",
             "font-size:9pt; color:#444;"),
        ]:
            lbl = QLabel(text)
            lbl.setStyleSheet(style)
            lbl.setAlignment(Qt.AlignCenter)
            dev_v.addWidget(lbl)

        gh_lbl = QLabel(
            f"<a href='{GITHUB_URL}' style='color:#1e88e5; font-size:8.5pt;'>"
            f"GitHub Repository ↗</a>"
        )
        gh_lbl.setAlignment(Qt.AlignCenter)
        gh_lbl.setOpenExternalLinks(True)
        gh_lbl.setToolTip(GITHUB_URL)
        gh_lbl.setStyleSheet("margin-top:4px;")
        dev_v.addWidget(gh_lbl)

        sl.addWidget(dev_frame)

        scroll.setWidget(sw)
        root.addWidget(scroll, stretch=1)   # ← takes all vertical space

        # ── §4 · OUTPUT FOLDER  (always visible) ──────────────────────────
        self._hline(root)
        og = QGroupBox("4 · Output Folder")
        og.setStyleSheet(self._gs())
        og.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        ol = QHBoxLayout(og)
        ol.setContentsMargins(8, 12, 8, 8)
        self.out_edit = QLineEdit()
        self.out_edit.setPlaceholderText("Leave blank → Documents/SpectralIndicesPro/")
        browse_out = QPushButton("Browse …")
        browse_out.setFixedWidth(72)
        browse_out.clicked.connect(self._browse_output)
        ol.addWidget(self.out_edit)
        ol.addWidget(browse_out)
        root.addWidget(og)

        # ── Progress + Status (always visible) ────────────────────────────
        self.progress = QProgressBar()
        self.progress.setFixedHeight(15)
        self.progress.setVisible(False)
        root.addWidget(self.progress)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("font-weight:bold; color:#1b5e20; font-size:9pt;")
        self.status.setFixedHeight(18)
        root.addWidget(self.status)

        # ── Button row  (ALWAYS at bottom, never hidden) ──────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        help_btn = QPushButton("? Band Guide")
        help_btn.setStyleSheet(
            "padding:6px 12px; background:#e3f2fd; border:1px solid #90caf9;"
            "border-radius:5px; font-size:9pt;"
        )
        help_btn.clicked.connect(self._show_help)

        about_btn = QPushButton("ℹ About")
        about_btn.setStyleSheet(
            "padding:6px 10px; background:#f3e5f5; border:1px solid #ce93d8;"
            "border-radius:5px; font-size:9pt;"
        )
        about_btn.clicked.connect(self._show_about)

        self.run_btn = QPushButton("▶  Calculate Selected Indices")
        self.run_btn.setStyleSheet(
            "background:#1b5e20; color:white; font-size:10pt; font-weight:bold;"
            "padding:7px 18px; border-radius:6px;"
        )
        self.run_btn.clicked.connect(self._run)

        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("padding:6px 14px; border-radius:5px; font-size:9pt;")
        close_btn.clicked.connect(self.close)

        btn_row.addWidget(help_btn)
        btn_row.addWidget(about_btn)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        btn_row.addWidget(self.run_btn)
        root.addLayout(btn_row)

    # ══════════════════════════════════════════════════════════════════════════
    #  HELPERS
    # ══════════════════════════════════════════════════════════════════════════
    def _gs(self):
        return (
            "QGroupBox{font-weight:bold; font-size:9pt; border:1px solid #b0bec5;"
            "border-radius:5px; margin-top:7px; padding-top:5px;}"
            "QGroupBox::title{subcontrol-origin:margin; left:8px; padding:0 3px;}"
        )

    def _hline(self, layout):
        f = QFrame()
        f.setFrameShape(QFrame.HLine)
        f.setFrameShadow(QFrame.Sunken)
        layout.addWidget(f)

    def _set_all(self, state):
        for chk in self.index_checkboxes.values():
            chk.setChecked(state)

    def _set_cat(self, names, state):
        for n in names:
            if n in self.index_checkboxes:
                self.index_checkboxes[n].setChecked(state)

    def _populate_layers(self):
        self.layer_combo.clear()
        self.layer_combo.addItem("— select a raster layer —", None)
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsRasterLayer) and layer.isValid():
                self.layer_combo.addItem(layer.name(), layer.id())

    def _on_layer_changed(self):
        layer = self._selected_layer()
        for combo in self.band_combos.values():
            combo.clear()
        if layer is None:
            return
        bc = layer.bandCount()
        for combo in self.band_combos.values():
            combo.addItem("— not assigned —", 0)
            for b in range(1, bc + 1):
                nm = layer.bandName(b) or f"Band {b}"
                combo.addItem(f"Band {b}  ({nm})", b)
        # Heuristic auto-fill based on band count
        if bc == 6:
            self._autofill_bands("Landsat 5 TM", silent=True)
        elif bc >= 7:
            self._autofill_bands("Landsat 8 OLI", silent=True)

    def _autofill_bands(self, sensor, silent=False):
        mapping = SENSOR_BANDS.get(sensor, {})
        layer   = self._selected_layer()
        if layer is None:
            if not silent:
                QMessageBox.information(
                    self, "No Layer",
                    "Please select or load a raster layer first, then use Quick-fill."
                )
            return
        bc = layer.bandCount()
        for key, bnum in mapping.items():
            combo = self.band_combos.get(key)
            if combo is None:
                continue
            combo.setCurrentIndex(0 if (bnum is None or bnum > bc) else bnum)
        if not silent:
            self.status.setText(f"✔ Bands auto-filled for {sensor}")

    def _selected_layer(self):
        lid = self.layer_combo.currentData()
        return QgsProject.instance().mapLayer(lid) if lid else None

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.out_edit.setText(folder)

    def _get_band(self, key):
        return self.band_combos[key].currentData() or 0

    # ══════════════════════════════════════════════════════════════════════════
    #  BROWSE BANDS
    # ══════════════════════════════════════════════════════════════════════════
    def _browse_bands(self):
        """Multi-select raster file dialog → load into QGIS → auto-detect sensor."""
        filepaths, _ = QFileDialog.getOpenFileNames(
            self,
            "Browse and Select Raster Band Files",
            os.path.expanduser("~"),
            RASTER_FILTER,
        )
        if not filepaths:
            return  # user cancelled — no action needed

        loaded, errors = [], []
        for fp in filepaths:
            name = os.path.splitext(os.path.basename(fp))[0]
            rl   = QgsRasterLayer(fp, name)
            if rl.isValid():
                QgsProject.instance().addMapLayer(rl)
                loaded.append(rl)
            else:
                errors.append(os.path.basename(fp))

        if errors:
            QMessageBox.warning(
                self, "Some Files Could Not Be Loaded",
                "The following files could not be opened as valid rasters:\n\n"
                + "\n".join(f"  • {e}" for e in errors)
                + "\n\nSupported formats: .tif .tiff .img .jp2 .vrt .nc and other QGIS rasters.\n"
                  "Check that the files are not corrupted and are in a supported format."
            )

        if not loaded:
            self.status.setText("❌  No valid rasters loaded.")
            return

        # Refresh dropdown and select last loaded layer
        self._populate_layers()
        last_id = loaded[-1].id()
        for i in range(self.layer_combo.count()):
            if self.layer_combo.itemData(i) == last_id:
                self.layer_combo.setCurrentIndex(i)
                break

        # ── Auto Sensor Detection ──────────────────────────────────────────
        sensor, confidence = detect_sensor(filepaths)

        if sensor and confidence == "high":
            self.detect_lbl.setText(f"🔍 Detected: {sensor}")
            self.detect_lbl.setStyleSheet(
                "font-size:8.5pt; color:#1b5e20; padding:2px 6px;"
                "background:#e8f5e9; border:1px solid #a5d6a7; border-radius:3px;"
            )
            self.detect_lbl.setVisible(True)
            self._autofill_bands(sensor, silent=True)
            self.status.setText(
                f"✔ Sensor detected: {sensor}. Band assignments completed automatically."
            )
            QMessageBox.information(
                self, "Sensor Detected Successfully ✔",
                f"Detected sensor:  {sensor}\n\n"
                "Band assignments have been completed automatically.\n"
                "You can manually edit any assignment in the band dropdowns above."
            )

        elif sensor and confidence == "medium":
            self.detect_lbl.setText(f"🔍 Possible: {sensor}")
            self.detect_lbl.setStyleSheet(
                "font-size:8.5pt; color:#e65100; padding:2px 6px;"
                "background:#fff3e0; border:1px solid #fb8c00; border-radius:3px;"
            )
            self.detect_lbl.setVisible(True)
            self._autofill_bands(sensor, silent=True)
            self.status.setText(
                "⚠  Sensor could not be identified with certainty. "
                "Please verify band assignments."
            )
            QMessageBox.warning(
                self, "Low Confidence Detection ⚠",
                f"Possible sensor:  {sensor}\n\n"
                "Sensor could not be identified with certainty.\n"
                "Band assignments have been suggested — please verify them manually.\n\n"
                "Manual assignment is always available in the band dropdowns above."
            )

        else:
            self.detect_lbl.setText("🔍 Sensor: Unknown")
            self.detect_lbl.setStyleSheet(
                "font-size:8.5pt; color:#555; padding:2px 6px;"
                "background:#f5f5f5; border:1px solid #bbb; border-radius:3px;"
            )
            self.detect_lbl.setVisible(True)
            self.status.setText(
                f"✔ {len(loaded)} file(s) loaded. "
                "Sensor unknown — please assign bands manually or use Quick-fill."
            )

    # ══════════════════════════════════════════════════════════════════════════
    #  CALCULATE  — all 52 indices, logic unchanged
    # ══════════════════════════════════════════════════════════════════════════
    def _run(self):
        layer = self._selected_layer()
        if layer is None:
            QMessageBox.warning(self, "No Layer", "Please select a raster layer first.")
            return

        selected = [n for n, chk in self.index_checkboxes.items() if chk.isChecked()]
        if not selected:
            QMessageBox.warning(self, "Nothing Selected",
                                "Please select at least one index to calculate.")
            return

        band_vals = {k: self._get_band(k) for k in self.band_combos}

        runnable, skipped = [], []
        for name in selected:
            missing = [b for b in INDICES[name]["bands"] if band_vals.get(b, 0) == 0]
            if missing:
                skipped.append(f"{name}  (needs: {', '.join(missing)})")
            else:
                runnable.append(name)

        if not runnable:
            QMessageBox.warning(
                self, "No Runnable Indices",
                "No selected indices can run with the current band assignments.\n\n"
                "Skipped:\n" + "\n".join(skipped)
            )
            return

        if skipped:
            ans = QMessageBox.question(
                self, "Some Indices Will Be Skipped",
                f"{len(runnable)} indices will run.\n"
                f"{len(skipped)} will be skipped (missing band):\n\n"
                + "\n".join(skipped[:12])
                + ("\n  …and more" if len(skipped) > 12 else "")
                + "\n\nContinue?",
                QMessageBox.Yes | QMessageBox.No,
            )
            if ans != QMessageBox.Yes:
                return

        out_folder = self.out_edit.text().strip() or os.path.join(
            os.path.expanduser("~"), "Documents", "SpectralIndicesPro"
        )
        os.makedirs(out_folder, exist_ok=True)

        try:
            from qgis.analysis import QgsRasterCalculator, QgsRasterCalculatorEntry
        except ImportError:
            QMessageBox.critical(
                self, "Error",
                "QgsRasterCalculator is not available.\n"
                "Please ensure your QGIS installation includes the Analysis library."
            )
            return

        self.run_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setMaximum(len(runnable))
        self.progress.setValue(0)
        results, failures = [], []

        for i, name in enumerate(runnable):
            self.status.setText(f"Calculating {name} … ({i+1}/{len(runnable)})")
            meta    = INDICES[name]
            formula = meta["formula"]
            entries, seen = [], set()

            for alias in meta["bands"]:
                if alias in seen:
                    continue
                seen.add(alias)
                e            = QgsRasterCalculatorEntry()
                e.ref        = f"{alias}@1"
                e.raster     = layer
                e.bandNumber = band_vals[alias]
                entries.append(e)

            out_path = os.path.join(out_folder, f"{layer.name()}_{name}.tif")
            try:
                calc = QgsRasterCalculator(
                    formula, out_path, "GTiff",
                    layer.extent(), layer.crs(),
                    layer.width(), layer.height(), entries,
                )
                code = calc.processCalculation()
                if code == 0 and os.path.exists(out_path):
                    rl = QgsRasterLayer(out_path, f"{layer.name()}_{name}")
                    if rl.isValid():
                        QgsProject.instance().addMapLayer(rl)
                        results.append(name)
                    else:
                        failures.append(f"{name} (output layer invalid)")
                else:
                    failures.append(f"{name} (error code {code})")
            except Exception as ex:
                failures.append(f"{name} ({str(ex)[:70]})")

            self.progress.setValue(i + 1)

        self.run_btn.setEnabled(True)
        self.progress.setVisible(False)

        lines = []
        if results:
            lines.append(f"✅  {len(results)} indices created:\n"
                         + "\n".join(f"   • {n}" for n in results))
        if skipped:
            lines.append(f"\n⚠️  {len(skipped)} skipped (band not assigned):\n"
                         + "\n".join(f"   • {s}" for s in skipped))
        if failures:
            lines.append(f"\n❌  {len(failures)} failed:\n"
                         + "\n".join(f"   • {f}" for f in failures))
        lines.append(f"\n📁  Saved to:\n   {out_folder}")

        if results:
            self.status.setText(f"✔  Done! {len(results)} layers added to QGIS.")
            QMessageBox.information(self, f"Complete — {len(results)} Indices Created",
                                    "\n".join(lines))
        else:
            self.status.setText("❌  No indices were created.")
            QMessageBox.warning(self, "Nothing Created", "\n".join(lines))

    # ══════════════════════════════════════════════════════════════════════════
    #  HELP DIALOG
    # ══════════════════════════════════════════════════════════════════════════
    def _show_help(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Band Assignment Quick Reference")
        msg.setTextFormat(Qt.RichText)
        msg.setText("""
<h3>Band Numbers by Sensor</h3>
<table border="1" cellpadding="5" cellspacing="0"
       style="border-collapse:collapse; font-size:9pt;">
  <tr style="background:#e8f5e9;">
    <th>Band Role</th>
    <th>Landsat 5 TM</th><th>Landsat 7 ETM+</th>
    <th>Landsat 8 OLI</th><th>Landsat 9 OLI-2</th>
    <th>Sentinel-2 MSI</th>
  </tr>
  <tr><td>Blue</td>     <td>1</td><td>1</td><td>2</td><td>2</td><td>2 (B02)</td></tr>
  <tr><td>Green</td>    <td>2</td><td>2</td><td>3</td><td>3</td><td>3 (B03)</td></tr>
  <tr><td>Red</td>      <td>3</td><td>3</td><td>4</td><td>4</td><td>4 (B04)</td></tr>
  <tr><td>Red Edge</td> <td>—</td><td>—</td><td>—</td><td>—</td><td>5 (B05)</td></tr>
  <tr><td>NIR</td>      <td>4</td><td>4</td><td>5</td><td>5</td><td>8 (B08)</td></tr>
  <tr><td>SWIR 1</td>   <td>5</td><td>5</td><td>6</td><td>6</td><td>11 (B11)</td></tr>
  <tr><td>SWIR 2</td>   <td>7</td><td>7</td><td>7</td><td>7</td><td>12 (B12)</td></tr>
</table>
<br><b>Tips:</b>
<ul style="margin:0; padding-left:18px;">
  <li>Click a <b>Quick-fill</b> button to auto-assign bands for your sensor.</li>
  <li>Use <b>Browse Bands</b> to load rasters from disk — sensor is auto-detected.</li>
  <li><b>Red Edge</b> indices only work with Sentinel-2 or multispectral drone cameras.</li>
  <li>Hover over <b>[band names]</b> next to any index for its formula and tip.</li>
  <li>Indices with missing bands are <b>automatically skipped</b> — you see a summary.</li>
  <li>All outputs are <b>GeoTIFF (.tif)</b>, added directly to your QGIS project.</li>
  <li>The window is fully <b>scrollable</b> — buttons always stay visible at the bottom.</li>
</ul>
""")
        msg.exec_()

    # ══════════════════════════════════════════════════════════════════════════
    #  ABOUT DIALOG
    # ══════════════════════════════════════════════════════════════════════════
    def _show_about(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("About — Spectral Indices Pro")
        msg.setTextFormat(Qt.RichText)

        icon_path = os.path.join(PLUGIN_DIR, "icon.png")
        if os.path.exists(icon_path):
            pix = QPixmap(icon_path).scaledToHeight(80, Qt.SmoothTransformation)
            msg.setIconPixmap(pix)

        msg.setText(f"""
<h2 style='color:#1b5e20;'>Spectral Indices Pro</h2>
<p style='font-size:10pt;'>Version 3.0  ·  QGIS Plugin</p>
<p style='font-size:10pt;'>52 Spectral Indices  ·  7 Categories  ·  Auto Sensor Detection</p>
<hr/>
<p><b>Developed by</b></p>
<p style='font-size:11pt; color:#1b5e20;'><b>Mr. Samir Bhandari</b></p>
<p>Ph.D. Research Scholar<br/>
Department of Geography<br/>
University of Mumbai</p>
<hr/>
<p><b>GitHub Repository:</b><br/>
<a href='{GITHUB_URL}' style='color:#1e88e5;'>{GITHUB_URL}</a></p>
<hr/>
<p style='font-size:8.5pt; color:#555;'>
Supports: Landsat 5 TM · 7 ETM+ · 8 OLI · 9 OLI-2 · Sentinel-2 MSI · UAV/Drone<br/>
All 52 index formulas are scientifically validated.<br/>
Zero cost · No extra libraries required · QGIS 3.0+
</p>
""")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
