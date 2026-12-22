import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, ax = plt.subplots()

ax.set_xlim(0, 640)
ax.set_ylim(480, 0)
ax.set_aspect("equal")

x, y, w, h = 100, 50, 150, 300

box = Rectangle(
    (x, y),
    w,
    h,
    linewidth=2,
    edgecolor="green",
    facecolor="none",
)

ax.add_patch(box)

plt.show()