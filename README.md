<div align="center">

<!-- Replace with actual header image path after uploading to repo -->
<img src="spectral_pro_plugin/header.png" alt="Spectral Indices Calculator" width="600"/>

# Spectral Indices Pro — QGIS Plugin

**52 Spectral Indices · 7 Categories · Auto Sensor Detection · No Coding Required**

[![QGIS](https://img.shields.io/badge/QGIS-3.0%2B-green?logo=qgis)](https://qgis.org)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-3.0.0-brightgreen)]()
[![Indices](https://img.shields.io/badge/Indices-52-orange)]()

**Developed by [Mr. Samir Bhandari](https://github.com/Samrbhandari)**  
Ph.D. Research Scholar · Department of Geography · University of Mumbai

</div>

---

## 🛰 Overview

**Spectral Indices Pro** is a comprehensive QGIS plugin that automatically calculates **52 spectral indices** across **7 categories** from any multi-band satellite or drone raster. It supports all major satellite sensors with one-click band assignment, auto sensor detection from filenames, and direct file browsing — no coding or manual band entry required.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🌿 **52 Indices** | Vegetation, Water, Soil, Stress, Crop, Burn, Built-up |
| 🔍 **Auto Sensor Detection** | Identifies sensor from filenames automatically |
| 📂 **Browse Bands** | Load rasters directly from disk — no pre-loading needed |
| ⚡ **Quick-fill** | One-click band assignment for each supported sensor |
| ☑ **Smart Skipping** | Indices with missing bands are skipped gracefully |
| 💾 **GeoTIFF Export** | All outputs saved as standard GeoTIFF + added to QGIS |
| 📊 **Formula Tooltips** | Hover over any index to see its formula and interpretation |
| 🖱 **Scrollable UI** | Buttons always visible — works on any screen size |

---

## 🛰 Supported Sensors

| Sensor | Blue | Green | Red | Red Edge | NIR | SWIR 1 | SWIR 2 |
|--------|------|-------|-----|----------|-----|--------|--------|
| **Landsat 5 TM** | 1 | 2 | 3 | — | 4 | 5 | 7 |
| **Landsat 7 ETM+** | 1 | 2 | 3 | — | 4 | 5 | 7 |
| **Landsat 8 OLI** | 2 | 3 | 4 | — | 5 | 6 | 7 |
| **Landsat 9 OLI-2** | 2 | 3 | 4 | — | 5 | 6 | 7 |
| **Sentinel-2 MSI** | 2 (B02) | 3 (B03) | 4 (B04) | 5 (B05) | 8 (B08) | 11 (B11) | 12 (B12) |
| **UAV/Drone** | Custom | Custom | Custom | Custom | Custom | Custom | Custom |

---

## 📋 Complete Index List

### 🌿 Vegetation (12)
| Index | Full Name | Key Bands |
|-------|-----------|-----------|
| NDVI | Normalized Difference Vegetation Index | NIR, Red |
| EVI | Enhanced Vegetation Index | NIR, Red, Blue |
| SAVI | Soil-Adjusted Vegetation Index | NIR, Red |
| GNDVI | Green Normalized Difference Vegetation Index | NIR, Green |
| NDRE | Normalized Difference Red Edge | NIR, RedEdge |
| MSAVI | Modified Soil Adjusted Vegetation Index | NIR, Red |
| OSAVI | Optimised Soil Adjusted Vegetation Index | NIR, Red |
| RDVI | Renormalized Difference Vegetation Index | NIR, Red |
| VARI | Visible Atmospherically Resistant Index | Green, Red, Blue |
| TGI | Triangular Greenness Index | Green, Red, Blue |
| GLI | Green Leaf Index | Green, Red, Blue |
| MTVI2 | Modified Triangular Vegetation Index 2 | NIR, Green, Red |

### 💧 Water (8)
NDWI · NDMI · LSWI · MSI · MNDWI · WRI · AWEI · SWI

### 🟤 Soil (8)
BSI · RI · NDTI · CI · GSAVI · TSAVI · EEVI · SOCI

### 🔴 Stress (8)
NDSI · PRI · CRI · ARI · SIPI · PSRI · DSWI · RVSI

### 🌾 Crop (8)
LAI · CCCI · GCVI · WDRVI · MCARI · TCARI · IRECI · S2REP

### 🔥 Burn (4)
NBR · NBR2 · BAI · MIRBI

### 🏙 Built-up (4)
NDBI · UI · IBI · EBBI

---

## 📥 Installation

### Option 1 — Manual (Recommended)

1. Download the ZIP from [Releases](../../releases) or click **Code → Download ZIP**
2. Extract the ZIP — you'll get a folder named `spectral_pro_plugin`
3. Open your QGIS plugin folder:
   - **Windows:** `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins`
   - **macOS:** `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins`
   - **Linux:** `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins`
4. Copy the `spectral_pro_plugin` folder into the plugins directory
5. Open QGIS → **Plugins → Manage and Install Plugins → search "Spectral Indices Pro" → tick → OK**

### Option 2 — Terminal

```bash
# macOS / Linux
unzip spectral_pro_plugin.zip -d ~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/

# Windows PowerShell
Expand-Archive spectral_pro_plugin.zip -DestinationPath "$env:APPDATA\QGIS\QGIS3\profiles\default\python\plugins"
```

> **Requirements:** QGIS 3.0 or newer · No extra Python packages · Works on Windows, macOS, Linux

---

## 🚀 How to Use

1. **Load your image** — drag and drop any `.tif` / `.img` into QGIS, or use **Browse Bands**
2. **Select layer** — choose it from the dropdown in the plugin
3. **Assign bands** — click a **Quick-fill** button, or assign manually
4. **Choose indices** — tick any of the 52 indices (or click **All**)
5. **Run** — click **▶ Calculate Selected Indices**

Results are added directly to your QGIS project as new layers.

---

## 📁 Repository Structure

```
spectral_pro_plugin/
├── __init__.py          # Plugin entry point
├── spectral_pro.py      # Plugin class
├── dialog.py            # Main UI + all logic
├── indices.py           # All 52 index formulas + sensor band presets
├── metadata.txt         # QGIS plugin metadata
├── icon.png             # Plugin icon (toolbar + About dialog)
├── header.png           # Header image shown in plugin window
└── README.txt           # Quick reference guide
```

---

## 🐛 Bug Reports & Feature Requests

Please open an issue on the [Issues page](../../issues).

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Developer

**Mr. Samir Bhandari**  
Ph.D. Research Scholar  
Department of Geography  
University of Mumbai  
GitHub: [@Samrbhandari](https://github.com/Samrbhandari)
