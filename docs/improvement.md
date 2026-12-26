# Tracker Improvement

## Motivation

The baseline tracker suffers from missed detections,
fragmentation and identity switches, particularly when
motion and occlusion make association difficult.

## Implemented mechanisms

### Short-term prediction output

Confirmed tracks may continue emitting Kalman-predicted
bounding boxes during a limited number of missed frames.

This reduces interruptions in tracking but may introduce
false positives when predictions become inaccurate.

### Observation-centric recovery

After primary Hungarian association using predicted
bounding boxes, unmatched detections are compared with
the last observed bounding boxes of eligible unmatched
confirmed tracks.

A successful fallback association preserves the existing
track ID instead of creating a new track.

This is a simplified observation-centric recovery
mechanism, not a complete OC-SORT implementation.

## Experimental protocol

All parameter selection was performed exclusively on:

- MOT17-02-FRCNN: stationary camera
- MOT17-05-FRCNN: moving camera

The held-out testing sequences were not used for tuning.

## Parameter search

Prediction gaps: 0, 1, 2, 3, 5 frames.

Recovery gaps: 2, 5, 10 frames.

Recovery IoU thresholds: 0.3, 0.5, 0.7.

A targeted combined search evaluated prediction gaps
1, 2 and 3, recovery gaps 5 and 10, and recovery IoU
thresholds 0.3 and 0.5.

## Selected configuration

- Primary minimum IoU: 0.3
- Minimum hits: 3
- Maximum age: 30 frames
- Prediction gap: 1 frame
- Recovery gap: 10 frames
- Recovery minimum IoU: 0.5

The configuration was selected as a compromise between
moving-camera identity preservation, overall tracking
accuracy and precision.

## Tuning results

| Sequence | Tracker | HOTA | IDF1 | MOTA | IDSW |
|---|---|---:|---:|---:|---:|
| MOT17-02 | Baseline | 33.761 | 38.172 | 32.280 | 93 |
| MOT17-02 | Improved | 33.936 | 38.314 | 32.388 | 97 |
| MOT17-05 | Baseline | 45.955 | 58.309 | 47.940 | 43 |
| MOT17-05 | Improved | 46.360 | 58.590 | 48.460 | 39 |
| Combined | Baseline | 37.612 | 44.076 | 36.528 | 136 |
| Combined | Improved | 37.879 | 44.297 | 36.748 | 136 |

## Trade-offs

Moving-camera identity switches decreased by 9.30%.
Stationary-camera identity switches increased by four,
leaving the combined switch count unchanged.

Combined recall increased from 38.638% to 39.505%,
while precision decreased from 96.080% to 94.671%.

The selected configuration improves HOTA, IDF1 and MOTA
on both tuning sequences, but does not dominate every
alternative configuration.

## Configuration freeze

The improved configuration is frozen before held-out
evaluation. No further parameter selection will be
performed using the held-out sequences.

Generalization remains to be evaluated.
