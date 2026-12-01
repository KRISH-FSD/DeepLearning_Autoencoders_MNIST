# Model Card — `Auto_digit_encoder.h5`

## Model Compatibility & Artifact Verification (Phase 0 Audit)
- **Artifact Path:** `models/Auto_digit_encoder.h5`
- **SHA-256 Checksum:** `ed683906df42a1d3641cdd2be99b06b20617928532eddced28529389abf1ad95`
- **Training Notebook:** `notebooks/Autoencoders.ipynb`
- **Verified Runtime Compatibility:** Python `3.10.11`, TensorFlow `2.21.0`, Keras `3.12.4` (`load_model(..., compile=False)`)
- **Minimal Real Inference Check:** Input `(1, 28, 28, 1)` `float32` → Output `(1, 28, 28, 1)`, `finite=True`, raw `relu` range observed `(0.0, 1.0714918375015259)` (confirming mandatory `[0.0, 1.0]` clipping in post-processing).
- **Architecture:** Keras `Sequential` Convolutional Denoising Autoencoder (9 layers, 5,841 trainable parameters, 0 non-trainable)
- **Dataset:** MNIST Handwritten Digits (`60,000` train / `10,000` test, `28×28×1` grayscale)

## Layer Topology
| # | Layer Name | Type | Output Shape | Params | Role |
|---:|---|---|---|---:|---|
| 1 | `conv2d_5` | `Conv2D` (32, 3×3, `same`, `relu`) | `(None, 28, 28, 32)` | 320 | Encoder |
| 2 | `max_pooling2d_2` | `MaxPooling2D` (2×2) | `(None, 14, 14, 32)` | 0 | Encoder |
| 3 | `conv2d_6` | `Conv2D` (8, 3×3, `same`, `relu`) | `(None, 14, 14, 8)` | 2,312 | Encoder |
| 4 | `max_pooling2d_3` | `MaxPooling2D` (2×2) | `(None, 7, 7, 8)` | 0 | **Bottleneck (Latent)** |
| 5 | `conv2d_7` | `Conv2D` (8, 3×3, `same`, `relu`) | `(None, 7, 7, 8)` | 584 | Decoder |
| 6 | `up_sampling2d_2` | `UpSampling2D` (2×2) | `(None, 14, 14, 8)` | 0 | Decoder |
| 7 | `conv2d_8` | `Conv2D` (32, 3×3, `same`, `relu`) | `(None, 14, 14, 32)` | 2,336 | Decoder |
| 8 | `up_sampling2d_3` | `UpSampling2D` (2×2) | `(None, 28, 28, 32)` | 0 | Decoder |
| 9 | `conv2d_9` | `Conv2D` (1, 3×3, `same`, `relu`) | `(None, 28, 28, 1)` | 289 | Output |

## Training Configuration & Notebook Outputs (`notebooks/Autoencoders.ipynb`)
- **Optimizer:** Adam
- **Loss:** `mean_squared_error`
- **Training Noise:** `np.clip(x + 0.2 * np.random.normal(loc=0.0, scale=1.0), 0.0, 1.0)`
- **Training Schedule:** 20 epochs, `batch_size=32`
- **Final Epoch (20/20):** `loss: 0.0043`, `accuracy: 0.8152`, `val_loss: 0.0042`, `val_accuracy: 0.8143`
- **Test Evaluation (`model.evaluate(x_test_clipped, x_test)`):** `loss: 0.004246788565069437`, `accuracy: 0.8142836093902588` *(Note: per `requirements.md` FR-08, classification/pixel accuracy must not be presented as image reconstruction accuracy.)*

## Known Limitations & Operational Guardrails
1. **Domain Specificity:** Trained strictly on centered `28×28` white-on-black handwritten MNIST digits. General photos, color imagery, or multi-object scenes are unsupported.
2. **Unbounded Output Activation:** Final layer uses `relu` (observed outputs > `1.0`). Post-processing must clamp values strictly to `[0.0, 1.0]`.
3. **Polarity Sensitivity:** Light-background images (dark ink on white paper) require intensity inversion (`1.0 - x`) to match MNIST distribution.
4. **Noise Regime:** Trained on additive Gaussian noise (`scale=0.2`); other corruption types are experimental stress tests only.
