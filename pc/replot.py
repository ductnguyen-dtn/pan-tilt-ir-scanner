"""Re-process scan.txt (pan,tilt,distance) with the geometry in geometry.py.

Run from the project folder:  python3 pc/replot.py [scan.txt] [--serpentine]
"""
import sys
import numpy as np
import matplotlib.pyplot as plt
from geometry import to_points

MIN_D, MAX_D = 20.0, 100.0
BAND = 8.0   # cm; keep points within +-BAND of the shape median depth (drops edge "flying pixels")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
path = args[0] if args else "scan.txt"
d = np.loadtxt(path, delimiter=",")
x, y, z, pan_true = to_points(d[:, 0], d[:, 1], d[:, 2], serpentine="--serpentine" in sys.argv)
tilt, dist = d[:, 1], d[:, 2]
valid = (dist >= MIN_D) & (dist <= MAX_D)
valid &= np.abs(dist - np.median(dist[valid])) <= BAND

fig, ax = plt.subplots(1, 3, figsize=(17, 5))
ax[0].scatter(pan_true[~valid], tilt[~valid], c="lightgray", s=5)
s = ax[0].scatter(pan_true[valid], tilt[valid], c=dist[valid], s=9)
ax[0].invert_yaxis()
ax[0].set(xlabel="pan (lag-corrected)", ylabel="tilt", title="raw angle grid")
plt.colorbar(s, ax=ax[0], label="cm")
ax[1].scatter(x[valid], y[valid], c=z[valid], s=9)
ax[1].set_aspect("equal")
ax[1].set(xlabel="X (cm)", ylabel="Y (cm)", title="front view (color = depth Z)")
ax[2].scatter(x[valid], z[valid], c=y[valid], s=9)
ax[2].set_aspect("equal")
ax[2].set(xlabel="X (cm)", ylabel="Z (cm)", title="top view (flat shape = a line)")
plt.tight_layout()
plt.savefig("replot.png", dpi=100)
plt.show()
