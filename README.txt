========================================
  SPECTRAL INDICES PRO — QGIS PLUGIN v2.0
  50+ Indices | 7 Categories | No Coding
========================================

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FULL INDEX LIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌿 VEGETATION (12 indices)
  NDVI   Normalized Difference Vegetation Index
  EVI    Enhanced Vegetation Index
  SAVI   Soil-Adjusted Vegetation Index
  GNDVI  Green Normalized Difference Vegetation Index
  NDRE   Normalized Difference Red Edge
  MSAVI  Modified Soil Adjusted Vegetation Index
  OSAVI  Optimised Soil Adjusted Vegetation Index
  RDVI   Renormalized Difference Vegetation Index
  VARI   Visible Atmospherically Resistant Index
  TGI    Triangular Greenness Index
  GLI    Green Leaf Index
  MTVI2  Modified Triangular Vegetation Index 2

💧 WATER (8 indices)
  NDWI   Normalized Difference Water Index
  NDMI   Normalized Difference Moisture Index
  LSWI   Land Surface Water Index
  MSI    Moisture Stress Index
  MNDWI  Modified Normalized Difference Water Index
  WRI    Water Ratio Index
  AWEI   Automated Water Extraction Index
  SWI    Sentinel Water Index

🟤 SOIL (8 indices)
  BSI    Bare Soil Index
  RI     Redness Index
  NDTI   Normalized Difference Tillage Index
  CI     Clay Index
  GSAVI  Green Soil Adjusted Vegetation Index
  TSAVI  Transformed Soil Adjusted Vegetation Index
  EEVI   Enhanced Environmentally adjusted Vegetation Index
  SOCI   Soil Organic Carbon Index

🔴 STRESS (8 indices)
  NDSI   Normalized Difference Snow Index
  PRI    Photochemical Reflectance Index
  CRI    Carotenoid Reflectance Index
  ARI    Anthocyanin Reflectance Index
  SIPI   Structure Insensitive Pigment Index
  PSRI   Plant Senescence Reflectance Index
  DSWI   Disease-Water Stress Index
  RVSI   Red-Edge Vegetation Stress Index

🌾 CROP (8 indices)
  LAI    Leaf Area Index (proxy)
  CCCI   Canopy Chlorophyll Content Index
  GCVI   Green Chlorophyll Vegetation Index
  WDRVI  Wide Dynamic Range Vegetation Index
  MCARI  Modified Chlorophyll Absorption Ratio Index
  TCARI  Transformed Chlorophyll Absorption Ratio Index
  IRECI  Inverted Red-Edge Chlorophyll Index
  S2REP  Sentinel-2 Red-Edge Position

🔥 BURN (4 indices)
  NBR    Normalized Burn Ratio
  NBR2   Normalized Burn Ratio 2
  BAI    Burn Area Index
  MIRBI  Mid-Infrared Burn Index

🏙️ BUILT-UP (4 indices)
  NDBI   Normalized Difference Built-up Index
  UI     Urban Index
  IBI    Index-based Built-up Index
  EBBI   Enhanced Built-up and Bareness Index

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTALLATION (4 Simple Steps)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 1 — Find your QGIS plugin folder
  QGIS → Settings → User Profiles → Open Active Profile Folder
  Go into: python → plugins

STEP 2 — Copy the plugin folder
  Copy the entire "spectral_pro_plugin" folder into the plugins directory.
  Make sure this structure exists:
    plugins/spectral_pro_plugin/__init__.py
    plugins/spectral_pro_plugin/spectral_pro.py
    plugins/spectral_pro_plugin/dialog.py
    plugins/spectral_pro_plugin/indices.py
    plugins/spectral_pro_plugin/metadata.txt

STEP 3 — Enable the plugin
  QGIS → Plugins → Manage and Install Plugins
  Search "Spectral Indices Pro" → tick checkbox → OK

STEP 4 — Open it
  Plugins menu → "Spectral Indices Pro" → "Spectral Indices Pro (50+ Indices)"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BAND ASSIGNMENT GUIDE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Band Role   | Landsat 8/9 | Sentinel-2
  ------------|-------------|------------
  Blue        | Band 2      | Band 2 (B02)
  Green       | Band 3      | Band 3 (B03)
  Red         | Band 4      | Band 4 (B04)
  Red Edge    | N/A         | Band 5 (B05)
  NIR         | Band 5      | Band 8 (B08)
  SWIR 1      | Band 6      | Band 11 (B11)
  SWIR 2      | Band 7      | Band 12 (B12)

  ★ Use the "Quick-fill" buttons in the plugin to auto-assign these!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
NOTES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Red Edge band: Only Sentinel-2 and multispectral drone cameras have this.
  Indices requiring it (NDRE, ARI, CCCI, MCARI, TCARI, IRECI, S2REP, RVSI)
  will be automatically skipped if not assigned.

• RGB-only indices (VARI, TGI, GLI, PRI, CRI) work with standard cameras
  that only have Blue, Green, Red bands — no NIR needed!

• All output files are GeoTIFF (.tif) and are automatically added to QGIS.

• Outputs are saved in: Documents/SpectralIndicesPro/ by default.
  You can choose a custom folder in the plugin.

• QGIS 3.0 or newer required. No extra software installation needed.
