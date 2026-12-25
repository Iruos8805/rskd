# Image Detection Model

## Model details

- Architecture: SSD MobileNet V1
- Format: ONNX
- Runtime: ONNX Runtime 1.32.0
- Execution provider: CPUExecutionProvider
- Local path: models/ssd_mobilenet_v1.onnx
- File size: approximately 28 MiB

## Source

https://huggingface.co/onnxmodelzoo/ssd_mobilenet_v1_10

## SHA-256

`1fbcf47654165f2e0b5f1bdf3f123b9e9e1128cd6463717767b76ab4b5246f9a`

## Input format

- RGB
- uint8
- NHWC
- Batch size: 1

## Verification

CPU inference has been successfully tested locally.

## Licensing

The Hugging Face repository declares Apache-2.0 licensing.
The README contains an MIT SPDX identifier, which may apply
specifically to the documentation.

A standalone LICENSE file was unavailable at the checked
upstream path. Model weight redistribution terms have not
been independently verified.

The model binary is excluded from version control.

## Automatic provisioning

The model is automatically provisioned during the Docker
processing image build using `scripts/download_model.py`.

The provisioning script:

- Downloads the model from the documented upstream source.
- Verifies the expected SHA-256 checksum.
- Uses a temporary file to avoid incomplete model files.
- Rejects downloads with an incorrect checksum.
- Reuses an existing model if its checksum is valid.

The Dockerfile defines three build stages:

- `base`: shared application environment and dependencies.
- `gateway`: API gateway and web interface.
- `processing`: detection and tracking service with the model.

The processing container uses:

`RSKD_MODEL_PATH=/app/models/ssd_mobilenet_v1.onnx`

The gateway image does not contain the model binary.

Internet access is required for the initial image build.
The model is available inside the processing image after
a successful build.

## Docker verification — December 25, 2026

- Processing container started successfully.
- Model checksum inside the container matched the expected value.
- Model absence from the gateway container was verified.
- The processing service reported readiness.
- End-to-end CPU inference and tracking succeeded.
- Repeated video uploads succeeded.
- Invalid video duration was correctly rejected.

Observed post-processing container memory usage:

| Container | Memory |
|---|---:|
| Gateway | 46.05 MiB |
| Processing | 316.10 MiB |
| Combined | 362.15 MiB |

These are post-processing observations, not peak memory
measurements or verification under an enforced 8 GB limit.

## Automatic provisioning

The model is automatically provisioned during the Docker
processing image build using `scripts/download_model.py`.

The provisioning script:

- Downloads the model from the documented upstream source.
- Verifies the expected SHA-256 checksum.
- Uses a temporary file to avoid incomplete model files.
- Rejects downloads with an incorrect checksum.
- Reuses an existing model if its checksum is valid.

The Dockerfile defines three build stages:

- `base`: shared application environment and dependencies.
- `gateway`: API gateway and web interface.
- `processing`: detection and tracking service with the model.

The processing container uses:

`RSKD_MODEL_PATH=/app/models/ssd_mobilenet_v1.onnx`

The gateway image does not contain the model binary.

Internet access is required for the initial image build.
The model is available inside the processing image after
a successful build.

## Docker verification — December 25, 2026

- Processing container started successfully.
- Model checksum inside the container matched the expected value.
- Model absence from the gateway container was verified.
- The processing service reported readiness.
- End-to-end CPU inference and tracking succeeded.
- Repeated video uploads succeeded.
- Invalid video duration was correctly rejected.

Observed post-processing container memory usage:

| Container | Memory |
|---|---:|
| Gateway | 46.05 MiB |
| Processing | 316.10 MiB |
| Combined | 362.15 MiB |

These are post-processing observations, not peak memory
measurements or verification under an enforced 8 GB limit.
