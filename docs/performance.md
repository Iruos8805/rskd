# CPU Performance Benchmark

## Environment

- CPU: AMD Ryzen 5 5600H
- Physical cores: 6
- Logical CPUs: 12
- Host memory: approximately 13.5 GiB
- Swap: disabled
- Inference: ONNX Runtime CPU execution provider
- Deployment: Docker Compose
- Resource accounting: Linux cgroup v2
- Tracker: frozen improved configuration
- Detector: SSD MobileNet V1

## Resource Constraints

The benchmark uses a separate Docker Compose override.

| Service | Memory limit |
|---|---:|
| Gateway | 512 MiB |
| Processing | 7100 MiB |
| Combined | 7612 MiB |

The combined enforced memory limit is 7,981,760,512
bytes, below 8 GB decimal.

Container swap is disabled.

These limits constrain the application containers,
not the entire host operating system.

## Input

The same moving-camera sample was used for three
sequential processing runs.

- Resolution: 640 x 480
- Frame rate: 14 FPS
- Duration: 15 seconds
- Frames: 210
- Input size: 1,310,355 bytes

## Results

| Metric | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| Processing time (s) | 7.777 | 5.928 | 5.945 |
| Processing FPS | 27.002 | 35.427 | 35.322 |
| Real-time factor | 0.518 | 0.395 | 0.396 |
| CPU time (s) | 80.908 | 64.718 | 66.568 |
| Average logical CPUs utilized | 10.403 | 10.918 | 11.197 |
| Combined memory upper bound (MiB) | 467.961 | 475.723 | 479.824 |
| Confirmed track IDs | 12 | 12 | 12 |
| OOM events | 0 | 0 | 0 |
| OOM kills | 0 | 0 | 0 |

## Summary

- Median processing time: 5.945 seconds
- Median throughput: 35.322 FPS
- Median real-time factor: 0.396
- Processing speed: approximately 2.52x real time
- Median CPU time: 66.568 seconds
- Median logical CPU utilization: 10.918 CPUs
- Combined memory peak upper bound: 479.824 MiB
- Median result download time: 0.008 seconds
- Output size: 1,675,263 bytes per run
- Out-of-memory events: zero

All three jobs completed successfully.

The application processed this sample faster than
real time while remaining within the enforced
application memory budget.

CPU utilization was high relative to memory usage.
Additional concurrent workloads would require
careful CPU scheduling and capacity planning.

## Measurement Methodology

Processing time is measured from HTTP upload initiation
until the client observes successful job completion.

It includes upload, validation, queueing, detection,
tracking, annotation, video encoding and polling delay.

Result download time is measured separately.

CPU consumption is calculated using differences in
cgroup CPU usage counters.

Memory is measured using kernel-maintained cgroup
memory.peak counters. These are cumulative over each
container's lifetime.

The sum of both container peaks is a conservative
upper bound, not an exact simultaneous memory peak.

Containers were recreated before the benchmark.
The three jobs were executed sequentially.

## Limitations

- Only one video resolution and sample were benchmarked.
- Results do not establish throughput for arbitrary
  resolutions, crowded scenes or concurrent streams.
- The first run was slower than subsequent runs.
  Warm-up effects are possible but were not isolated.
- CPU measurements include background container activity
  and resource-counter collection overhead.
- The application was memory-constrained on a larger host,
  rather than tested on a physical 8 GB machine.
- Track count is not a tracking accuracy metric.
- Production uses SSD MobileNet detections, whereas the
  controlled MOT17 experiments use public FRCNN detections.

## Reproduction

Prepare the valid sample using the repository's sample
preparation instructions.

Start the memory-constrained deployment:

    docker compose -f compose.yaml \
        -f compose.benchmark.yaml \
        up -d --build --force-recreate

Verify readiness:

    curl http://localhost:8000/health

Run the benchmark:

    uv run python scripts/benchmark.py

Generated measurements are stored in:

    outputs/benchmark/results.csv

Recorded benchmark measurements are available in:

    experiments/results/benchmark.csv
