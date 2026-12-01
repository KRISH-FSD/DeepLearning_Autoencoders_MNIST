"""Unit tests for reproducible noise generation."""

import numpy as np
import pytest

from app.core.exceptions import ValidationDomainError
from app.processing.noise_generator import apply_noise


def test_gaussian_noise_is_reproducible_with_seed_and_bounded():
    clean = np.full((1, 28, 28, 1), 0.5, dtype=np.float32)
    res1 = apply_noise(clean, noise_type="gaussian", intensity=0.2, seed=12345)
    res2 = apply_noise(clean, noise_type="gaussian", intensity=0.2, seed=12345)
    res3 = apply_noise(clean, noise_type="gaussian", intensity=0.2, seed=99999)

    assert np.array_equal(res1.corrupted_tensor, res2.corrupted_tensor)
    assert not np.array_equal(res1.corrupted_tensor, res3.corrupted_tensor)
    assert float(res1.corrupted_tensor.min()) >= 0.0
    assert float(res1.corrupted_tensor.max()) <= 1.0
    assert res1.experimental_mode is False


def test_zero_intensity_and_none_preserve_clean_tensor():
    clean = np.linspace(0.0, 1.0, 784, dtype=np.float32).reshape((1, 28, 28, 1))
    res_none = apply_noise(clean, noise_type="none", intensity=0.5, seed=1)
    res_zero = apply_noise(clean, noise_type="gaussian", intensity=0.0, seed=1)
    assert np.allclose(res_none.corrupted_tensor, clean)
    assert np.allclose(res_zero.corrupted_tensor, clean)


def test_experimental_modes_flagged_and_invalid_params_rejected():
    clean = np.zeros((1, 28, 28, 1), dtype=np.float32)
    sp = apply_noise(clean, noise_type="salt_pepper", intensity=0.4, seed=7)
    assert sp.experimental_mode is True

    with pytest.raises(ValidationDomainError):
        apply_noise(clean, noise_type="gaussian", intensity=1.5, seed=7)

    with pytest.raises(ValidationDomainError):
        apply_noise(clean, noise_type="unknown", intensity=0.2, seed=7)
