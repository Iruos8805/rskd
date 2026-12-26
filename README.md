# RSKD CV-2 — Pedestrian Multi-Object Tracking

A CPU-only pedestrian tracking application that assigns persistent
identities to pedestrians in stationary and moving-camera videos.

The application accepts clips of up to 20 seconds, reports asynchronous
processing progress, and returns an annotated video with track IDs
and first/last observed timestamps.

## Quick Start

Requirements: Docker, Docker Compose and internet access for the
initial image build and model download.

```bash
docker compose up
```

Open http://localhost:8000.

The pretrained detector is downloaded automatically and its SHA-256
checksum is verified during the processing image build.

### Sample Inputs

With Python 3 and FFmpeg installed, run:

```bash
python3 scripts/prepare_samples.py
```

This downloads a public MOT17 preview and generates:

- `samples/valid_05.mp4` — valid 15-second clip.
- `samples/invalid_05.mp4` — invalid 25-second clip.

## API

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/track \
    -F "file=@samples/valid_05.mp4"

curl http://localhost:8000/track/<job_id>
```

The upload returns a job ID. Poll the job endpoint for progress,
track summaries and the result URL.

## Architecture

Browser → API Gateway → Processing Service → Background Worker

The worker performs pedestrian detection using SSD MobileNet V1
with ONNX Runtime, followed by custom tracking, annotation and
browser-compatible video encoding.

The tracker uses constant-velocity Kalman prediction, IoU-based
pairwise scoring, Hungarian assignment and explicit track lifecycle
management.

The improved configuration adds short-term prediction output and
observation-centric recovery using the last observed bounding box.

## Held-Out Evaluation

Both versions use identical MOT17 FRCNN detections and TrackEval
settings. MOT17-02 and MOT17-05 were used exclusively for tuning.
The improved configuration was frozen before held-out evaluation.

| Version | Sequence | Camera | HOTA | IDF1 | MOTA | ID switches |
|---|---|---|---:|---:|---:|---:|
| Baseline | MOT17-04 | Still | 51.953 | 59.818 | 54.421 | 52 |
| Baseline | MOT17-10 | Moving | 39.757 | 43.972 | 49.513 | 264 |
| Improved | MOT17-04 | Still | 52.070 | 59.905 | 54.688 | 52 |
| Improved | MOT17-10 | Moving | 39.332 | 43.095 | 47.683 | 260 |

HOTA, IDF1 and MOTA are reported as percentages.

The improvement reduces combined identity switches from 316 to 312
and fragmentation from 450 to 408. However, moving-camera precision,
HOTA, IDF1 and MOTA decrease. The improvement is therefore a trade-off,
not a universally better tracker.

## CPU Performance

Measured on an AMD Ryzen 5 5600H (6 cores, 12 threads), Ubuntu 22.04,
with 13.5 GiB host RAM and no GPU acceleration.

Three runs of a 640×480, 210-frame, 15-second clip:

- Median processing time: 5.945 seconds.
- Median throughput: 35.322 FPS.
- Combined container peak memory upper bound: 479.824 MiB.
- Combined container memory limit: 7,981,760,512 bytes.
- No out-of-memory events.

These measurements cover sequential processing of one sample,
not concurrent streams or arbitrary video resolutions.

## Limitations

- Missed detections, long occlusions and camera motion can cause ID swaps.
- Prediction output can introduce false positives.
- The deployed detector differs from the FRCNN detections used for
  controlled evaluation.
- Job metadata is stored in memory.
- The deployed detector returns at most 100 detections per frame.

## Documentation

- [Dataset split](docs/split.md)
- [Baseline methodology](docs/baseline.md)
- [Improvement and evaluation](docs/improvement.md)
- [Three ID-switch case studies](docs/case_studies.md)
- [Performance benchmark](docs/performance.md)
- [Scaling answers](docs/scaling.md)
- [Model provenance](docs/model.md)
- [Experimental results](experiments/results/)

## Development and Attribution

```bash
uv sync --group evaluation
uv run --group evaluation pytest -q
```

The project was developed with substantial ChatGPT assistance for
implementation, tests, debugging, experiment design and documentation.
Generated suggestions were checked through local execution, automated
tests, controlled experiments and manual inspection.

External components include MOT17, TrackEval, ONNX Model Zoo,
ONNX Runtime, NumPy, SciPy, OpenCV, FastAPI and FFmpeg.
The identity-switch diagnostic reproduces TrackEval's CLEAR
matching logic to verify individual switch events.
