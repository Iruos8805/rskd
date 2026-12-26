# Scaling and Engineering Questions

## 1. Crowded Scene

For n tracks and n detections, my tracker constructs an n × n IoU cost matrix. Increasing targets from 20 to 500 increases pairwise comparisons from 400 to 250,000 (625×). Assignment has cubic worst-case complexity, corresponding to a theoretical 15,625× increase in cubic work.

However, my synthetic CPU benchmark, using ten repetitions per target count, identifies cost matrix construction as the practical bottleneck. Matrix construction increased from 0.373 ms to 233.662 ms (627×), while gating and assignment increased from 0.015 ms to 2.380 ms. Total association reached 236.059 ms, exceeding the 66.67 ms frame budget at 15 FPS.

Only 783 of 250,000 candidate pairs passed the IoU gate. I would prioritize spatial indexing before pairwise scoring, vectorized NumPy IoU calculations, and independent assignment over disconnected candidate groups.

These changes trade implementation complexity and potentially missed associations for reduced computation. Spatial gating must account for motion uncertainty to avoid rejecting correct matches.

These measurements isolate association using synthetic bounding boxes, excluding detection and rendering. The deployed detector would also need reconsideration because its current output capacity is limited to 100 detections per frame.

## 2. Many Streams

Forty cameras at 15 FPS require 600 FPS aggregate throughput. My CPU-only application achieves a median 35.322 FPS on a 640×480 sample, consuming approximately 10.918 of 12 logical CPUs on average (median across runs). Assuming comparable workloads, the required throughput is roughly 17× higher. Adding workers alone would therefore cause CPU contention.

I would share detector weights and an inference worker pool across cameras, batching frames where supported. The current batch-one ONNX model would require replacement or re-export for batching. Decoding and rendering could also run concurrently with bounded worker pools.

Each camera must retain independent tracker state, including Kalman filters, track IDs and lifecycle information. Detection results must update each camera's tracker in timestamp order.

Independent bounded queues, round-robin scheduling and batch timeouts would prevent slow cameras from blocking others. Under overload, I would drop stale frames rather than accumulate unbounded latency, while using timestamp-aware prediction.

Batching trades latency for throughput, and dropping frames may reduce tracking accuracy. Sustaining 600 FPS would likely require accelerated inference, reduced detection frequency, lower resolution or substantially greater computing capacity. I would profile each pipeline stage before selecting an optimization, since the measured throughput represents the complete application rather than detector inference alone.

## 3. Uneven Frames

My current tracker assumes regular frame intervals, using a fixed Kalman time step of one and frame-based lifecycle settings. At 15 FPS, `max_age=30` represents approximately two seconds; at 2 FPS, it represents 15 seconds. Similarly, `recovery_max_gap=10` changes from 0.67 to five seconds, while `max_prediction_gap=1` changes from 67 to 500 milliseconds.

I would use capture timestamps rather than arrival times, express velocity in pixels per second, and calculate the Kalman transition matrix and process noise using the actual elapsed time between frames.

Track expiry, recovery and prediction limits would become time-based. Taking 15 FPS as a reference, initial limits would be two seconds, 0.67 seconds and 67 milliseconds respectively, subject to validation. Confirmation would retain a minimum observation count within a bounded time window.

A small timestamp-ordered buffer would accommodate late frames. Frames arriving after the tracker has advanced beyond their timestamps would be discarded.

Buffering increases latency, while discarding frames reduces observation frequency. Longer prediction intervals also increase uncertainty, so association gates must account for motion uncertainty without becoming excessively permissive. I would validate these changes using simulated frame drops, variable frame intervals and reordered arrivals.

## 4. Same Object, Two Cameras

My existing tracker assigns IDs independently for each video. I would preserve independent camera trackers and introduce a global association service mapping camera-local IDs to shared identities.

Each tracker would provide its camera ID, local track ID, capture timestamp, appearance embedding, estimated position and velocity. For calibrated cameras, pedestrian footpoints could be projected onto a shared ground plane. Global association would combine spatial proximity, appearance similarity and temporal consistency rather than comparing image-space IoU across cameras.

A half-second clock difference corresponds to 7.5 frame intervals at 15 FPS. Assuming a pedestrian moves at 1.5 m/s, this introduces a potential 0.75-metre positional discrepancy.

I would synchronize clocks using NTP or PTP, estimate residual offsets and associate observations using corrected timestamps with uncertainty-aware temporal windows. Motion prediction could align observations to a common time.

Ambiguous associations would remain unresolved rather than forcing a global ID merge. Appearance extraction introduces additional computational cost, calibration requires installation effort, and temporal buffering adds latency. I would evaluate cross-camera identity consistency using synchronized, annotated overlapping-camera sequences before deployment.

## 5. Air-Gapped Site

I would add local diagnostic logging of timestamps, detector boxes and confidence scores, Kalman predictions, association costs, gating decisions, recovery matches, track lifecycle events and software versions. Representative failure clips would remain encrypted on-site with restricted access and bounded retention.

Authorized on-site operators or engineers would review and annotate selected clips. My existing identity-switch diagnostic approach could then identify where associations fail. Replaying saved detections would help isolate tracking failures from detector failures caused by rain.

Only approved, non-identifying aggregate statistics or sanitized diagnostic summaries would leave the site, subject to its security policy.

I would develop a candidate fix using public or synthetic rain-affected data and deliver a versioned, signed Docker image containing all required dependencies and model weights through an approved offline transfer process.

On-site engineers would evaluate the update against unchanged, locally annotated rainy and clear-weather sequences. I would compare ID switches, IDF1, HOTA, recall, precision, latency and peak memory against the previous version.

Deployment would proceed only if predefined acceptance criteria were met, with the previous image retained for rollback. This approach trades storage, annotation effort and update turnaround time for reproducibility, privacy and controlled deployment.
