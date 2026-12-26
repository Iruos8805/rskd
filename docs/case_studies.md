# Identity Switch Case Studies

## Methodology

Both trackers were evaluated on the held-out MOT17 sequences
using identical public FRCNN detections.

The diagnostic script reuses TrackEval's pedestrian
preprocessing and reproduces its CLEAR association logic.

Extracted identity switch counts were verified against
the official TrackEval results.

| Sequence | Baseline | Improved |
|---|---:|---:|
| MOT17-04-FRCNN | 52 | 52 |
| MOT17-10-FRCNN | 264 | 260 |
| Combined | 316 | 312 |

Three representative local successes were selected from
the moving-camera sequence, MOT17-10-FRCNN.

The visualizations highlight the ground-truth pedestrian
in yellow and its matched prediction in green.

## Case A: Temporary Identity Switch

- Ground-truth ID: 44
- Frames: 214-216

| Frame | Baseline ID | Improved ID |
|---|---:|---:|
| 214 | 211 | 194 |
| 215 | 216 | 194 |
| 216 | 211 | 194 |

![Case A](figures/case_a.png)

The baseline temporarily assigns another identity before
returning to its original identity. The improved tracker
maintains ID 194 throughout the interval.

The baseline produces two identity switches within this
interval, while the improved tracker produces none.

## Case B: Identity Preservation Across a Long Gap

- Ground-truth ID: 57
- Frames: 338-368

| Frame | Baseline ID | Improved ID |
|---|---:|---:|
| 338 | 323 | 306 |
| 339 | Unmatched | 306 |
| 340-364 | Unmatched | Unmatched |
| 365 | Unmatched | 306 |
| 366-368 | 347 | 306 |

![Case B](figures/case_b.png)

The baseline changes from ID 323 to ID 347 after a
prolonged evaluation matching gap.

The improved tracker retains ID 306 when matching
resumes, despite 25 consecutive unmatched frames.

This demonstrates identity preservation across an
evaluation gap, not continuous pedestrian detection.

## Case C: Intermittent Matching

- Ground-truth ID: 66
- Frames: 583-598

| Frame | Baseline ID | Improved ID |
|---|---:|---:|
| 583 | 470 | 438 |
| 584-587 | Unmatched | Unmatched |
| 588 | Unmatched | 438 |
| 589-593 | Unmatched | Unmatched |
| 594-595 | Unmatched | 438 |
| 596-598 | 481 | 438 |

![Case C](figures/case_c.png)

The baseline loses its evaluation match for 12
consecutive frames and subsequently changes identity.

The improved tracker intermittently regains its match
while preserving ID 438.

## Limitations and Negative Results

The diagnostic identified 36 potential corrected
switch events and 21 potential introduced switch events.

These candidate counts are not an exhaustive decomposition
of the net change in identity switches. Some apparent
corrections merely delay a switch.

For example, for ground-truth pedestrian 27, the baseline
switches from ID 16 to ID 15 at frame 5, whereas the
improved tracker makes the same switch at frame 6.

The selected case studies demonstrate local improvements,
not universal superiority.

On the moving-camera test sequence, identity switches
decreased from 264 to 260 and fragmentation decreased
from 312 to 293. However, HOTA, IDF1, MOTA and precision
also decreased.

An unmatched evaluation frame does not necessarily
indicate a missed detection. It may also reflect
insufficient overlap or competing associations.

The individual contribution of prediction output and
observation-centric recovery to these particular cases
has not been isolated.

## Reproduction

From the repository root, with the dataset and held-out
predictions available:

    uv run --group evaluation python scripts/analyze_id_switches.py

    uv run python scripts/render_id_cases.py

Diagnostic CSV files are generated under
outputs/diagnostics/.

Comparison images are generated under
outputs/diagnostics/cases/.
