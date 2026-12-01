"""Singleton lifecycle manager for the trusted Auto_digit_encoder.h5 model."""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import keras
import numpy as np

from app.core.exceptions import ModelNotReadyError
from app.core.logging import get_logger

logger = get_logger("reconstruct_ai.intelligence.model_manager")

EXPECTED_IMAGE_SHAPE = (28, 28, 1)

_LAYER_DESCRIPTIONS: dict[str, tuple[str, str]] = {
    "conv2d_5": ("encoder", "Extracts 32 spatial feature maps from the 28x28x1 grayscale digit."),
    "max_pooling2d_2": ("encoder", "Downsamples spatial resolution by 2x to 14x14x32."),
    "conv2d_6": ("encoder", "Compresses channel depth to 8 features at 14x14 resolution."),
    "max_pooling2d_3": ("bottleneck", "Latent representation (7x7x8 = 392 features) capturing core digit structure."),
    "conv2d_7": ("decoder", "Refines latent features at the 7x7x8 bottleneck resolution."),
    "up_sampling2d_2": ("decoder", "Nearest-neighbor upsampling from 7x7x8 back to 14x14x8."),
    "conv2d_8": ("decoder", "Expands reconstructed spatial details across 32 filters at 14x14."),
    "up_sampling2d_3": ("decoder", "Upsamples feature maps from 14x14x32 to full 28x28x32 resolution."),
    "conv2d_9": ("output", "Projects 32 feature maps into the final 28x28x1 reconstructed digit."),
}


def _compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalize_shape(shape: Any) -> list[int]:
    return [int(dim) for dim in shape[1:]]


@dataclass
class ModelManager:
    """Loads, validates, warms up, and exposes metadata for the Keras H5 model."""

    model_path: Path
    _model: keras.Model | None = field(default=None, init=False, repr=False)
    _checksum_sha256: str | None = field(default=None, init=False)
    _warmup_completed: bool = field(default=False, init=False)
    _load_error: str | None = field(default=None, init=False)
    _layers_meta: list[dict[str, Any]] = field(default_factory=list, init=False)
    _total_params: int = field(default=0, init=False)
    _trainable_params: int = field(default=0, init=False)

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def is_ready(self) -> bool:
        return self._model is not None and self._warmup_completed and self._load_error is None

    @property
    def model(self) -> keras.Model:
        if not self.is_ready or self._model is None:
            raise ModelNotReadyError(self._load_error or "Model has not been loaded.")
        return self._model

    @property
    def checksum_sha256(self) -> str | None:
        return self._checksum_sha256

    @property
    def model_version(self) -> str | None:
        if not self._checksum_sha256:
            return None
        return f"sha256:{self._checksum_sha256[:12]}"

    @property
    def load_error(self) -> str | None:
        return self._load_error

    def load_and_warmup(self) -> bool:
        """Load the configured H5 model once, validate I/O shapes, and run warmup."""
        self._model = None
        self._warmup_completed = False
        self._load_error = None
        self._layers_meta = []

        try:
            if not self.model_path.exists() or not self.model_path.is_file():
                self._load_error = f"Model file not found at configured path: {self.model_path.name}"
                logger.error("Model artifact missing", extra={"extra_fields": {"model_file": self.model_path.name}})
                return False

            self._checksum_sha256 = _compute_sha256(self.model_path)
            loaded = keras.models.load_model(str(self.model_path), compile=False)

            in_shape = tuple(int(d) for d in loaded.input_shape[1:])
            out_shape = tuple(int(d) for d in loaded.output_shape[1:])
            if in_shape != EXPECTED_IMAGE_SHAPE or out_shape != EXPECTED_IMAGE_SHAPE:
                self._load_error = (
                    f"Unexpected model shapes: input={in_shape}, output={out_shape}; "
                    f"expected {EXPECTED_IMAGE_SHAPE}."
                )
                logger.error(self._load_error)
                return False

            warmup_tensor = np.zeros((1, *EXPECTED_IMAGE_SHAPE), dtype=np.float32)
            warmup_output = np.asarray(loaded.predict(warmup_tensor, verbose=0))
            if warmup_output.shape != (1, *EXPECTED_IMAGE_SHAPE) or not np.isfinite(warmup_output).all():
                self._load_error = "Model warmup produced invalid shape or non-finite values."
                logger.error(self._load_error)
                return False

            self._extract_metadata(loaded)
            self._model = loaded
            self._warmup_completed = True
            logger.info(
                "Model loaded and warmed up successfully",
                extra={
                    "extra_fields": {
                        "model_name": self.model_path.name,
                        "model_version": self.model_version,
                        "total_params": self._total_params,
                    }
                },
            )
            return True
        except Exception as exc:
            self._load_error = f"Failed to load model: {type(exc).__name__}"
            logger.exception("Model startup loading failed", exc_info=exc)
            return False

    def _extract_metadata(self, loaded: keras.Model) -> None:
        layers_meta: list[dict[str, Any]] = []
        total_params = 0
        trainable_params = 0

        for idx, layer in enumerate(loaded.layers):
            layer_params = int(layer.count_params())
            layer_trainable = int(
                sum(int(np.prod(w.shape)) for w in layer.trainable_weights)
            )
            total_params += layer_params
            trainable_params += layer_trainable

            out_shape = getattr(layer, "output_shape", None)
            if out_shape is None:
                out_shape = tuple(layer.output.shape)

            default_stage = "encoder" if idx < 3 else ("bottleneck" if idx == 3 else "decoder")
            stage, desc = _LAYER_DESCRIPTIONS.get(
                layer.name,
                (default_stage, f"{layer.__class__.__name__} layer in autoencoder graph."),
            )
            layers_meta.append(
                {
                    "index": idx,
                    "name": layer.name,
                    "type": layer.__class__.__name__,
                    "stage": stage,
                    "output_shape": _normalize_shape(out_shape),
                    "params": layer_params,
                    "description": desc,
                }
            )

        self._layers_meta = layers_meta
        self._total_params = total_params
        self._trainable_params = trainable_params

    def get_readiness_info(self) -> dict[str, Any]:
        return {
            "status": "ready" if self.is_ready else "not_ready",
            "model_loaded": self.is_loaded,
            "warmup_completed": self._warmup_completed,
            "model_name": self.model_path.name,
            "model_version": self.model_version,
            "checksum_sha256": self._checksum_sha256,
            "input_shape": list(EXPECTED_IMAGE_SHAPE) if self.is_ready else None,
            "output_shape": list(EXPECTED_IMAGE_SHAPE) if self.is_ready else None,
            "error": self._load_error,
        }

    def get_metadata(self) -> dict[str, Any]:
        if not self.is_ready:
            raise ModelNotReadyError(self._load_error or "Model is not ready.")
        bottleneck = next((l for l in self._layers_meta if l["stage"] == "bottleneck"), None)
        return {
            "model_name": self.model_path.name,
            "model_version": self.model_version,
            "checksum_sha256": self._checksum_sha256,
            "framework": f"TensorFlow/Keras {keras.__version__}",
            "total_params": self._total_params,
            "trainable_params": self._trainable_params,
            "input_shape": list(EXPECTED_IMAGE_SHAPE),
            "output_shape": list(EXPECTED_IMAGE_SHAPE),
            "bottleneck_layer": bottleneck["name"] if bottleneck else None,
            "bottleneck_shape": bottleneck["output_shape"] if bottleneck else None,
            "layers": self._layers_meta,
        }
