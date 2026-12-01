"""Tests for ModelManager and real Keras inference engine."""

from pathlib import Path

import numpy as np
import pytest

from app.core.config import get_settings
from app.core.exceptions import ModelNotReadyError
from app.intelligence.inference import execute_inference
from app.intelligence.model_manager import ModelManager


def test_model_manager_loads_verifies_and_runs_real_inference():
    settings = get_settings()
    manager = ModelManager(model_path=settings.resolve_path(settings.MODEL_PATH))
    assert manager.load_and_warmup() is True
    assert manager.is_ready is True
    assert manager.checksum_sha256 is not None

    meta = manager.get_metadata()
    assert meta["total_params"] == 5841
    assert meta["input_shape"] == [28, 28, 1]
    assert meta["output_shape"] == [28, 28, 1]
    assert meta["bottleneck_layer"] == "max_pooling2d_3"
    assert meta["bottleneck_shape"] == [7, 7, 8]
    assert len(meta["layers"]) == 9

    sample = np.zeros((1, 28, 28, 1), dtype=np.float32)
    sample[0, 5:23, 12:16, 0] = 1.0
    result = execute_inference(manager, sample)
    assert result.reconstructed_tensor.shape == (1, 28, 28, 1)
    assert float(result.reconstructed_tensor.min()) >= 0.0
    assert float(result.reconstructed_tensor.max()) <= 1.0
    assert result.inference_ms >= 0.0


def test_model_manager_handles_missing_file_gracefully():
    manager = ModelManager(model_path=Path("does_not_exist.h5"))
    assert manager.load_and_warmup() is False
    assert manager.is_ready is False
    with pytest.raises(ModelNotReadyError):
        _ = manager.model
