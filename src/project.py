"""
Project structure and provenance tracking.

Raw data is always read-only. Every processing step is recorded with provenance.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class ProvenanceEntry:
    """A single step in the processing provenance chain."""
    step: str
    input_files: List[str] = field(default_factory=list)
    output_files: List[str] = field(default_factory=list)
    parameters: Dict = field(default_factory=dict)
    timestamp: str = ""
    software_version: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp:
            self.timestamp = time.strftime("%Y-%m-%dT%H:%M:%S")


@dataclass
class Dataset:
    """A dataset imported into the project."""
    name: str
    source_file: str
    version: int = 1
    import_time: str = field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%S"))
    row_count: int = 0
    column_count: int = 0
    description: str = ""


class ExperimentProject:
    """
    Manages an experiment project directory.

    Structure:
        project/
            raw/          (read-only input data)
            processed/    (intermediate results)
            figures/      (generated charts)
            notes/        (user notes)
            reports/      (generated reports)
            project.json  (project metadata)
    """

    DIRS = ["raw", "processed", "figures", "notes", "reports"]

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.datasets: List[Dataset] = []
        self.provenance: List[ProvenanceEntry] = []
        self.report_counter: int = 0

    def create(self) -> None:
        """Create the project directory structure."""
        for d in self.DIRS:
            (self.root / d).mkdir(parents=True, exist_ok=True)
        self.save()

    def load(self) -> None:
        """Load project metadata from project.json."""
        meta_path = self.root / "project.json"
        if meta_path.exists():
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            self.datasets = [Dataset(**d) for d in data.get("datasets", [])]
            self.provenance = [ProvenanceEntry(**p) for p in data.get("provenance", [])]
            self.report_counter = data.get("report_counter", 0)

    def save(self) -> None:
        """Save project metadata to project.json."""
        meta = {
            "datasets": [asdict(d) for d in self.datasets],
            "provenance": [asdict(p) for p in self.provenance],
            "report_counter": self.report_counter,
        }
        (self.root / "project.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def import_data(self, file_path: Path, name: str = "") -> Dataset:
        """
        Import a data file into the project (copies to raw/, read-only).
        Returns a Dataset record.
        """
        import shutil
        raw_dir = self.root / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        dest = raw_dir / file_path.name
        shutil.copy2(file_path, dest)

        ds = Dataset(
            name=name or file_path.stem,
            source_file=str(dest),
            row_count=0,
            column_count=0,
        )

        # Try to count rows/columns
        try:
            import csv
            with open(dest, "r", encoding="utf-8", errors="replace") as fh:
                reader = csv.reader(fh)
                rows = list(reader)
                if rows:
                    ds.row_count = len(rows) - 1  # minus header
                    ds.column_count = len(rows[0])
        except Exception:
            pass

        self.datasets.append(ds)
        self._record_step(
            step="import_data",
            input_files=[str(file_path)],
            output_files=[str(dest)],
            parameters={"dataset_name": ds.name},
        )
        self.save()
        return ds

    def _record_step(
        self,
        step: str,
        input_files: List[str],
        output_files: List[str],
        parameters: Optional[Dict] = None,
    ) -> None:
        """Record a provenance step."""
        entry = ProvenanceEntry(
            step=step,
            input_files=input_files,
            output_files=output_files,
            parameters=parameters or {},
            software_version="BioSyn Report Generator v1.0.0",
        )
        self.provenance.append(entry)

    def next_report_name(self) -> str:
        """Get the next sequential report name."""
        self.report_counter += 1
        self.save()
        return f"report_{self.report_counter:03d}"
