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
