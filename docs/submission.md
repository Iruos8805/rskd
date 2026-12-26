# Submission Checklist

Deadline: December 26, 2026, 9 PM IST.

Last updated: December 26, 2026.

## Completed

### Dataset and baseline

- [x] Fixed dataset split committed before tuning
- [x] Baseline tracker
- [x] Baseline tuning evaluation
- [x] Baseline limitations documented

### Application

- [x] Video rendering utilities
- [x] Asynchronous job infrastructure
- [x] API gateway
- [x] Web interface
- [x] Standalone ONNX inference verification
- [x] Reusable ONNX pedestrian detector
- [x] End-to-end video tracking pipeline
- [x] Asynchronous tracking service integration
- [x] Track summaries with first and last seen timestamps
- [x] Frontend identity registry
- [x] Browser-compatible annotated video
- [x] Repeated video uploads
- [x] Invalid video duration rejection

### Deployment

- [x] Docker Compose infrastructure
- [x] Separate gateway and processing images
- [x] Automatic model provisioning
- [x] Model checksum verification
- [x] Processing service readiness check
- [x] Docker end-to-end verification
- [x] Preliminary post-processing resource measurements

### Testing and reproducibility

- [x] Automated tests (179 passing at earlier checkpoint)
- [x] Detector and video pipeline tests
- [x] Structured job result and integration tests
- [x] Reproducible local sample preparation script

## Final completion checklist

### Tracking quality and evaluation

- [x] Investigate baseline recall limitations
- [x] Implement improved tracker
- [x] Compare baseline and improvement on tuning sequences
- [x] Freeze tracker configuration before held-out evaluation
- [x] Evaluate both versions on held-out sequences
- [x] Report HOTA, IDF1, MOTA and ID switches
- [x] Document three ID-switch case studies
- [x] Produce final results table
- [x] Integrate selected tracker into the deployed application

### Performance and deployment

- [x] Measure end-to-end processing speed
- [x] Measure active CPU and peak memory consumption
- [x] Verify operation under the 8 GB memory constraint
- [ ] Provide shareable sample inputs
- [x] Verify required API endpoints
- [ ] Fresh-clone verification using Docker Compose
- [ ] Final automated regression checks

### Submission materials

- [x] Final README
- [x] Five scaling answers
- [ ] Record 5-8 minute walkthrough video
- [ ] Verify submission links and repository accessibility
- [ ] Final submission

## Experimental protocol

The tuning and held-out sequences remain fixed as documented
in `docs/split.md`.

Tracker improvements and parameter selection must use only
the tuning sequences.

Both tracker versions must be evaluated on identical held-out
sequences using identical detection inputs and evaluation
settings.

The deployed application uses SSD MobileNet V1 for pedestrian
detection. The controlled MOT17 tracking experiments use the
provided FRCNN detections.

Detector quality and tracker association quality must not
be conflated when interpreting the results.

## Current limitations

- Tracking recall remains limited by detection availability and association errors.
- Missed detections cannot always be recovered by association.
- Camera motion and occlusion can cause identity fragmentation.
- The improved tracker reduces identity switches and fragmentation but introduces accuracy trade-offs.
- Active container peak memory has been measured on one sample; results do not establish performance for all inputs.
- Fresh-clone deployment verification remains outstanding.
- Job metadata is currently maintained in memory.
- Model redistribution terms have not been independently
  verified; the model is downloaded from its upstream source.

## December 25 checkpoint

The baseline application is operational through Docker Compose.

The evaluator-facing workflow supports video upload, asynchronous
processing, progress reporting, annotated video playback,
video download and pedestrian identity summaries.

The remaining work focuses on tracking quality, controlled
evaluation, resource benchmarking and submission materials.


## December 26 checkpoint

- Improved tracker configuration frozen before held-out evaluation.
- Baseline and improved held-out results recorded.
- Three identity-switch case studies documented.
- Improved tracker integrated into the deployed application.
- CPU and memory benchmarks completed under container memory limits.
- Association scaling benchmark completed.
- Five scaling answers documented.
- Final README prepared.

The remaining work consists of sample availability verification,
fresh-clone deployment verification, final regression checks,
walkthrough recording and submission.
