from __future__ import annotations
from dataclasses import dataclass, field

@dataclass(frozen=True)
class BandSource:
    source_path: str
    band_index: int
    role: str
    mode: str = "manual"

@dataclass
class BandMappingTable:
    mappings: dict[str, BandSource] = field(default_factory=dict)

    def set_role(self, role: str, source_path: str, band_index: int, mode: str = "manual") -> None:
        if band_index < 1:
            raise ValueError(f"GDAL band index must be >= 1, got {band_index}")
        self.mappings[role.upper()] = BandSource(source_path, band_index, role.upper(), mode)

    def clear_role(self, role: str) -> None:
        self.mappings.pop(role.upper(), None)

    def reset(self) -> None:
        self.mappings.clear()

    def get(self, role: str) -> BandSource | None:
        return self.mappings.get(role.upper())

    def missing_roles(self, required_roles: list[str]) -> list[str]:
        return [r.upper() for r in required_roles if r.upper() not in self.mappings]
