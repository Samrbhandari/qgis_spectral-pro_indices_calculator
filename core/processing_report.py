from __future__ import annotations
import csv, json
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class IndexRunRecord:
    index_id: str
    status: str
    output_path: str = ""
    warnings: list[str] = field(default_factory=list)
    error: str = ""

class ProcessingReport:
    def __init__(self) -> None:
        self.records: list[IndexRunRecord] = []

    def add(self, record: IndexRunRecord) -> None:
        self.records.append(record)

    def write_csv(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["index_id", "status", "output_path", "warnings", "error"])
            for r in self.records:
                w.writerow([r.index_id, r.status, r.output_path, " | ".join(r.warnings), r.error])
        return path

    def write_json(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([r.__dict__ for r in self.records], indent=2), encoding="utf-8")
        return path
