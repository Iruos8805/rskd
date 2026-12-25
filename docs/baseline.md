# Baseline Tracking Experiment

## Objective

Establish a reproducible baseline for civilian pedestrian multi-object tracking on MOT17 using supplied FRCNN detections.

## Experimental configuration

- Dataset: MOT17
- Detector: Supplied FRCNN detections
- Motion model: Constant-velocity Kalman filter
- Association: IoU-based Hungarian assignment
- Minimum IoU: 0.3
- Minimum hits: 3
- Maximum track age: 30 frames
- Evaluation framework: TrackEval 1.3.0
- Evaluation class: Pedestrian
- Benchmark preprocessing: Enabled

## Dataset split

| Split | Stationary camera | Moving camera |
|---|---|---|
| Tuning | MOT17-02-FRCNN | MOT17-05-FRCNN |
| Held-out testing | MOT17-04-FRCNN | MOT17-10-FRCNN |

Held-out sequences have not been evaluated during baseline development.

## Reproduction command

```bash
uv sync --group evaluation
uv run --group evaluation python -m rskd.experiments.run
```

## Baseline accuracy

| Metric | MOT17-02 | MOT17-05 | Combined |
|---|---:|---:|---:|
| HOTA (%) | 33.761 | 45.955 | 37.612 |
| IDF1 (%) | 38.172 | 58.309 | 44.076 |
| MOTA (%) | 32.280 | 47.940 | 36.528 |
| IDSW | 93 | 43 | 136 |
| DetA (%) | 30.395 | 41.642 | 33.444 |
| AssA (%) | 37.914 | 50.788 | 42.603 |
| CLEAR recall (%) | 34.390 | 50.051 | 38.638 |
| CLEAR precision (%) | 95.530 | 97.111 | 96.080 |
| False negatives | 12191 | 3455 | 15646 |
| False positives | 299 | 103 | 402 |
| Fragmentations | 142 | 81 | 223 |

## Tracking throughput

| Property | MOT17-02 | MOT17-05 |
|---|---:|---:|
| Frames | 600 | 837 |
| Input detections | 8186 | 3848 |
| IDs created | 196 | 151 |
| Output records | 7847 | 3570 |
| Tracking time (seconds) | 0.514 | 0.230 |
| Tracking FPS | 1167.60 | 3640.94 |

These are single-run tracking-only measurements. They exclude detection inference, video decoding, rendering, file loading, exporting and evaluation.

## Observations

- False negatives account for approximately 96.68% of the combined MOTA error count.
- CLEAR precision is high relative to recall.
- Supplied detection counts constrain the maximum achievable recall of the observed-only baseline.
- The moving-camera sequence achieves higher HOTA, IDF1 and MOTA than the stationary-camera sequence.
- Differences in crowd density, detection quality and visibility prevent attributing this performance difference solely to camera motion.

## Limitations

- Only two tuning sequences have been evaluated.
- Detector and tracker contributions to missed observations have not been isolated.
- Individual identity-switch cases have not yet been investigated.
- Runtime variability has not been quantified through repeated trials.
- Held-out generalisation has not yet been measured.

## Output locations

- Predictions: `outputs/predictions/tuning/baseline/`
- Detailed evaluation: `outputs/evaluation/tuning/baseline/pedestrian_detailed.csv`
- Combined evaluation: `outputs/evaluation/tuning/baseline/pedestrian_summary.txt`
- Tracker configuration: `configs/tracker/baseline.yaml`
- Dataset configuration: `configs/dataset/mot17.yaml`
- Experiment configuration: `configs/experiment/baseline.yaml`

## Detection availability and recall

| Property | MOT17-02 | MOT17-05 |
|---|---:|---:|
| Pedestrian annotations | 18581 | 6917 |
| Input detections | 8186 | 3848 |
| True positives | 6390 | 3462 |
| False negatives | 12191 | 3455 |
| Count-based recall ceiling (%) | 44.06 | 55.63 |
| Actual CLEAR recall (%) | 34.39 | 50.05 |
| Relative ceiling achievement (%) | 78.05 | 89.97 |

The count-based ceiling assumes every input detection
could correspond to a valid pedestrian annotation.

It is a loose upper bound for observed-only tracking,
not measured detector recall or an official TrackEval metric.

The difference between the ceiling and actual recall
cannot be attributed exclusively to association errors.
