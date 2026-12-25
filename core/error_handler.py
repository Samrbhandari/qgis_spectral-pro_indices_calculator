from __future__ import annotations
class SpectralError(Exception): pass
class BandMappingError(SpectralError): pass
class AlignmentError(SpectralError): pass
class FormulaError(SpectralError): pass
class OutputValidationError(SpectralError): pass
