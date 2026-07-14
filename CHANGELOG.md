# Changelog — Spectral Indices Pro

## [3.0.0] — 2024

### Added
- **Branded UI** — header image and plugin logo integrated into the plugin window
- **Browse Bands** button — load rasters directly from disk (multi-select, all QGIS raster formats)
- **Auto Sensor Detection** — identifies Landsat 5/7/8/9, Sentinel-2, UAV/Drone from filenames
- **Developer Info Panel** — displayed in main window and About dialog with clickable GitHub link
- **About Dialog** — full developer information with logo
- **Drone/UAV support** — sensor preset and detection for multispectral drone imagery
- Error handling for invalid rasters, unsupported formats, and user cancellation in Browse Bands

### Changed
- MODIS quick-fill button removed (MODIS requires different workflow)
- UI uses fully scrollable layout — buttons always visible at bottom regardless of screen size
- Sensor auto-fill now triggers silently on layer selection based on band count
- Window title updated to reflect v3.0

### Fixed
- UI layout on small screens / low-resolution monitors
- Band combo indexes corrected for all sensor presets

### Preserved (Unchanged)
- All 52 spectral index formulas — not altered
- Category structure (Vegetation, Water, Soil, Stress, Crop, Burn, Built-up)
- Select All / None global and per-category controls
- Smart band skipping with summary
- Formula tooltips on index rows
- GeoTIFF export and automatic QGIS layer loading
- Output naming convention: `layername_INDEXNAME.tif`

---

## [2.1.0]
- Added Landsat 5 TM, 7 ETM+, 9 OLI-2 sensor presets
- Added MODIS preset (removed in v3.0)
- Fixed scrollable UI layout

## [2.0.0]
- Added all 52 indices across 7 categories
- Added category tabs

## [1.0.0]
- Initial release: NDVI, NDWI, SAVI, NDBI
