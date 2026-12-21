"""Run a scan from the laptop, save the samples, and plot the result.

Sends 's' to the Arduino (src/main.cpp), reads the "pan,tilt,distance" CSV lines
it prints until SCAN_COMPLETE, saves them to scan.txt (overwriting it), converts
them to X/Y/Z with geometry.to_points, and shows three views: a front-view
scatter, a binned silhouette, and a 3D scatter.

Run from the project folder:  python3 pc/scangraph.py
Close any Serial Monitor first, since it holds the port.
"""
import serial
import matplotlib.pyplot as plt
import numpy as np
from geometry import to_points

# Readings outside this window are wall / table / out of sensor range
MIN_D, MAX_D = 20.0, 100.0
BAND = 8.0   # cm; keep points within +-BAND of the shape median depth (drops edge "flying pixels")

PORT = "/dev/ttyACM0"
BAUD = 9600

# Open the serial port to the Arduino
ser = serial.Serial(PORT, BAUD, timeout=1)

print("Connected.")
input("Press Enter to start scan...")

# Ask the firmware to start a scan
ser.write(b"s\n")

data = []  # list of (pan, tilt, distance) samples

# Read lines until the firmware reports the scan is done
while True:
    line = ser.readline().decode(errors="ignore").strip()

    if not line:
        continue

    print(line)

    if line == "SCAN_START":
        data = []
        continue

    if line in ("SCAN_COMPLETE", "SCAN_STOPPED"):
        break

    # Data lines look like "pan,tilt,distance"; anything else (header) is skipped
    try:
        pan, tilt, distance = map(float, line.split(","))
        data.append((pan, tilt, distance))
    except ValueError:
        pass

ser.close()

# Save the raw samples (this overwrites scan.txt)
with open("scan.txt", "w") as f:
    for pan, tilt, distance in data:
        f.write(f"{pan},{tilt},{distance}\n")

print(f"\nSaved {len(data)} points to scan.txt")

# Convert angles + distance to X/Y/Z and pick out the samples that hit the shape
arr = np.array(data)
x, y, z, _ = to_points(arr[:, 0], arr[:, 1], arr[:, 2])
dist = arr[:, 2]
hit = (dist >= MIN_D) & (dist <= MAX_D)
hit &= np.abs(dist - np.median(dist[hit])) <= BAND

if hit.sum() < 3:
    print("Not enough valid points to create plots.")
    exit()

fig = plt.figure(figsize=(20, 7))

# Front view: the silhouette of the shape
ax1 = fig.add_subplot(131)
sc = ax1.scatter(x[hit], y[hit], c=z[hit], s=12, cmap="viridis")
ax1.set_xlabel("X (cm)")
ax1.set_ylabel("Y (cm)")
ax1.set_title("Front view (color = depth Z)")
ax1.set_aspect("equal", adjustable="box")
fig.colorbar(sc, ax=ax1, label="Z (cm)")

# Binned silhouette: fraction of samples in each 0.5 cm cell that hit the shape
ax3 = fig.add_subplot(132)
CELL = 0.5
xa, ya = x[np.isfinite(x)], y[np.isfinite(y)]
xe = np.arange(xa.min(), xa.max() + CELL, CELL)
ye = np.arange(ya.min(), ya.max() + CELL, CELL)
hits, _, _ = np.histogram2d(x[hit], y[hit], bins=[xe, ye])
total, _, _ = np.histogram2d(x, y, bins=[xe, ye])
frac = np.where(total > 0, hits / np.maximum(total, 1), np.nan)
ax3.imshow(frac.T, origin="lower", extent=[xe[0], xe[-1], ye[0], ye[-1]],
           cmap="gray_r", vmin=0, vmax=1, interpolation="bilinear")
ax3.set_xlabel("X (cm)")
ax3.set_ylabel("Y (cm)")
ax3.set_title("Binned silhouette (dark = shape)")

# 3D view
ax2 = fig.add_subplot(133, projection="3d")
ax2.scatter(x[hit], z[hit], y[hit], c=z[hit], s=8, cmap="viridis")
ax2.set_xlabel("X (cm)")
ax2.set_ylabel("Z (cm)")
ax2.set_zlabel("Y (cm)")
ax2.set_title("3D view")

plt.tight_layout()
plt.show()
