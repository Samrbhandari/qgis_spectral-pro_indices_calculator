# Contributing to Spectral Indices Pro

Thank you for considering contributing!

## How to Contribute

### Reporting Bugs
1. Check existing [Issues](../../issues) to avoid duplicates
2. Open a new issue with:
   - QGIS version
   - Operating system
   - Satellite sensor and data source
   - Steps to reproduce
   - Screenshot if possible

### Requesting New Indices
Open an issue with:
- Index name and full name
- Scientific formula (using band aliases: blue, green, red, redge, nir, swir1, swir2)
- Reference paper or source
- Typical use case

### Adding New Indices (Pull Requests)
1. Fork the repository
2. Add your index to `indices.py` following the existing format:
```python
"INDEX_NAME": {
    "category":    "Category",
    "full_name":   "Full Index Name",
    "formula":     "formula using band@1 aliases",
    "bands":       ["band1", "band2"],
    "description": "What it measures.",
    "range":       "-1 to +1",
    "tip":         "Interpretation tip",
    "sensors":     ["L5","L7","L8","L9","S2"],
},
```
3. Test with at least one satellite image
4. Submit a pull request with a description

## Code Style
- Follow PEP 8 for Python
- Comment complex formulas with a reference
- Never modify existing formulas without scientific justification

## Developer
**Mr. Samir Bhandari** — Ph.D. Research Scholar, Department of Geography, University of Mumbai  
GitHub: https://github.com/Samrbhandari
