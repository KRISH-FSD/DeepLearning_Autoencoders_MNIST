"""Application service for verified training & test benchmark data."""

from typing import Any

from app.core.config import Settings
from app.repositories.benchmark_repository import BenchmarkRepository


class BenchmarkService:
    """Returns verified model benchmark history and noise-sweep metrics."""

    def __init__(self, settings: Settings, repository: BenchmarkRepository | None = None) -> None:
        self.settings = settings
        self.repository = repository or BenchmarkRepository(
            settings.resolve_path(settings.BENCHMARKS_DIR)
        )

    def get_benchmarks(self) -> dict[str, Any]:
        return self.repository.get_benchmarks()
