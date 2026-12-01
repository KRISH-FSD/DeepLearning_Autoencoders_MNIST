"""Read-only repository for curated MNIST test samples in data/samples/."""

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from app.core.exceptions import ResourceNotFoundError


@dataclass(frozen=True)
class SampleRecord:
    """Metadata and file reference for a curated sample digit."""

    id: str
    label: str
    source: str
    test_index: int
    path: Path


class SampleRepository:
    """Loads curated MNIST test digit PNGs and manifest metadata."""

    def __init__(self, samples_dir: Path) -> None:
        self.samples_dir = samples_dir

    def _load_manifest(self) -> list[SampleRecord]:
        manifest_path = self.samples_dir / "manifest.json"
        if not manifest_path.exists():
            return []
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        records: list[SampleRecord] = []
        for item in raw:
            img_path = (self.samples_dir / item["filename"]).resolve()
            if img_path.exists() and img_path.is_file():
                records.append(
                    SampleRecord(
                        id=str(item["id"]),
                        label=str(item["label"]),
                        source=str(item.get("source", "mnist_test")),
                        test_index=int(item.get("test_index", -1)),
                        path=img_path,
                    )
                )
        return records

    def list_samples(self) -> list[SampleRecord]:
        return self._load_manifest()

    def get_sample(self, sample_id: str) -> tuple[SampleRecord, Image.Image]:
        for record in self._load_manifest():
            if record.id == sample_id:
                with Image.open(record.path) as img:
                    img.load()
                    return record, img.copy()
        raise ResourceNotFoundError(
            f"Sample '{sample_id}' was not found in curated gallery.",
            details={"sample_id": sample_id},
        )
