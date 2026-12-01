"""Sample gallery and validated input image resolution service."""

from dataclasses import dataclass

from PIL import Image

from app.core.config import Settings
from app.core.exceptions import ValidationDomainError
from app.core.security import decode_base64_image, validate_image_bytes
from app.processing.postprocessing import pil_to_base64_data_uri
from app.repositories.sample_repository import SampleRepository


@dataclass(frozen=True)
class ResolvedInputImage:
    """Validated PIL Image plus metadata about its origin."""

    image: Image.Image
    source_type: str  # "upload" | "base64" | "sample"
    sample_id: str | None = None
    is_curated_clean_sample: bool = False


class SampleService:
    """Provides sample gallery previews and safe image input resolution."""

    def __init__(self, settings: Settings, repository: SampleRepository | None = None) -> None:
        self.settings = settings
        self.repository = repository or SampleRepository(settings.resolve_path(settings.SAMPLES_DIR))

    def list_samples(self) -> list[dict]:
        items: list[dict] = []
        for record in self.repository.list_samples():
            with Image.open(record.path) as img:
                img.load()
                preview = pil_to_base64_data_uri(img, max_dim=112)
            items.append(
                {
                    "id": record.id,
                    "label": record.label,
                    "source": record.source,
                    "test_index": record.test_index,
                    "preview_base64": preview,
                }
            )
        return items

    def resolve_input(
        self,
        *,
        file_bytes: bytes | None = None,
        sample_id: str | None = None,
        image_base64: str | None = None,
    ) -> ResolvedInputImage:
        provided = sum(
            [
                file_bytes is not None and len(file_bytes) > 0,
                bool(sample_id and sample_id.strip()),
                bool(image_base64 and image_base64.strip()),
            ]
        )
        if provided == 0:
            raise ValidationDomainError(
                "Provide exactly one input source: uploaded file, sample_id, or image_base64."
            )
        if provided > 1:
            raise ValidationDomainError(
                "Provide only one input source per request (file, sample_id, or image_base64)."
            )

        if file_bytes is not None:
            image = validate_image_bytes(
                file_bytes,
                max_bytes=self.settings.MAX_UPLOAD_BYTES,
                max_dimension=self.settings.MAX_IMAGE_DIMENSION,
                allowed_formats=self.settings.ALLOWED_IMAGE_FORMATS,
            )
            return ResolvedInputImage(image=image, source_type="upload")

        if sample_id is not None and sample_id.strip():
            record, image = self.repository.get_sample(sample_id.strip())
            return ResolvedInputImage(
                image=image,
                source_type="sample",
                sample_id=record.id,
                is_curated_clean_sample=True,
            )

        image = decode_base64_image(
            image_base64 or "",
            max_bytes=self.settings.MAX_UPLOAD_BYTES,
            max_dimension=self.settings.MAX_IMAGE_DIMENSION,
            allowed_formats=self.settings.ALLOWED_IMAGE_FORMATS,
        )
        return ResolvedInputImage(image=image, source_type="base64")
