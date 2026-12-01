"""Read-only repository for verified training & test benchmark artifacts."""

import json
from pathlib import Path
from typing import Any

from app.core.exceptions import ResourceNotFoundError


class BenchmarkRepository:
    """Loads verified benchmark_results.json from data/benchmarks/."""

    def __init__(self, benchmarks_dir: Path) -> None:
        self.benchmarks_dir = benchmarks_dir

    def get_benchmarks(self) -> dict[str, Any]:
        target = self.benchmarks_dir / "benchmark_results.json"
        if not target.exists() or not target.is_file():
            raise ResourceNotFoundError("Verified benchmark artifact not found.")
        return json.loads(target.read_text(encoding="utf-8"))
