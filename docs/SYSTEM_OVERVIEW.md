# System overview

## Processing pipeline

1. Read a video frame using OpenCV.
2. Run YOLOv8n inference on the frame, filtering to the COCO `person` class.
3. Count person detections in that frame.
4. Calculate occupancy ratio against the operator-entered reference capacity.
5. Compare the current frame count with the previous sampled frame count.
6. Assign density and risk categories using documented thresholds.
7. Display results and save each observation to SQLite.

## Risk score

Occupancy bands:
- Below 40%: Low (base score 10)
- 40% to below 75%: Medium (base score 35)
- 75% to below 100%: High (base score 65)
- 100% or more: Critical (base score 85)

A positive count increase adds up to 15 points based on the relative increase from the previous sampled frame. The final score is capped at 100. Final risk labels are derived from score thresholds: below 35 Low, 35–64 Medium, 65–84 High, and 85–100 Critical.

These are prototype heuristics, not empirically validated probabilities.
