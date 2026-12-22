from pathlib import Path

import cv2
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

video_path = Path("data/videos/MOT17-05-FRCNN-raw.webm")

cap = cv2.VideoCapture(str(video_path))

if not cap.isOpened():
    raise RuntimeError(f"Cannot open {video_path}")

success, frame = cap.read()
cap.release()

if not success:
    raise RuntimeError("Cannot read frame")

frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

print("Frame shape:", frame.shape)

fig, ax = plt.subplots()

ax.imshow(frame)

box = Rectangle(
    (100, 50),
    150,
    300,
    linewidth=2,
    edgecolor="green",
    facecolor="none",
)

ax.add_patch(box)
ax.axis("off")

plt.show()