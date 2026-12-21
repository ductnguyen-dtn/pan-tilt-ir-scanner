# 2.5D pan/tilt IR scanner

A pan/tilt rig that sweeps a Sharp IR rangefinder across a flat shape and
reconstructs it as a 3D point cloud. Point it at a cut-out, send one character over
serial, and it rasters the scene and prints one `pan,tilt,distance` line per grid
point. A laptop-side script converts those angles and ranges into X/Y/Z points and
plots them.

Built for Olin's Principles of Integrated Engineering (PIE), Mini Project 2, by Geraldo
and Duc Nguyen.

- **Geraldo:** CAD model, printed motor bracket, assembly and wiring.
- **Duc:** design sketches, adjustments to the geometry math, running the scans and
  plotting the results.
- **AI use:** Claude wrote and edited most of the code, including the firmware and the
  geometry and plotting scripts, and generated the wiring diagram. It also helped write
  this README.

## Hardware

| Part | Connection |
|---|---|
| Arduino Uno | USB for logic power and serial |
| Sharp GP2Y0A02 IR rangefinder | analog output to A0 |
| Pan servo (vertical axis) | D9 |
| Tilt servo (horizontal axis, on the arm) | D10 |

Build photos are in `INSTRUCTIONS + Pictures of my design/`, the CAD in
`CAD Images/`, and early concept sketches in `My Idea Sketches/`.

## How it works

The firmware (`src/main.cpp`) waits for the character `s` over serial, then rasters
a grid: pan sweeps 65 to 118 degrees in 0.5 degree steps, and one pan row is scanned
per 1 degree tilt step from 112 to 144 degrees. Each point prints as
`pan,tilt,distance` in degrees and cm, with `-1` when the reading falls outside the
sensor's usable range.

Two details in the firmware are worth pointing out:

**Sub-degree steps.** The Arduino `Servo` library's `write()` takes whole degrees,
which is too coarse for a 0.5 degree pan step. `angleToUs()` converts an angle to a
pulse width directly, using the library's own 0 to 180 degree range of 544 to 2400 us,
and commands that instead.

**Median filtering.** Each distance is the median of five ADC reads rather than the
mean. The sensor throws occasional single-sample spikes at the edges of objects, where
part of the beam hits the target and part misses it. A median drops those; a mean would
average them in.

The laptop side (`pc/`) reads the serial stream, saves it, and converts it to points:

- `scangraph.py` captures a scan and plots it.
- `geometry.py` holds the trig that turns `(pan, tilt, distance)` into X/Y/Z. The
  frame has its origin on the pan axis, with X right, Y up, and Z forward.
- `replot.py` re-plots a saved scan without rescanning.
- `cal_log.py` logs sensor readings against a tape-measured distance.

`geometry.py` models the physical rig rather than treating the sensor as a point: a
10 cm arm from the pan axis to the tilt axis, then an L bracket 1.8 cm off the tilt
axis and 2 cm along the beam to the sensor. It also subtracts a 3 degree servo lag,
since the pan servo reads ahead of where it actually is while sweeping. These constants
are measured off the build and need re-measuring if the mechanism changes.

## Distance model

Voltage is converted to distance with:

```
d = 27.86 / (V - 0.42)    cm
```

This is a fit to the sensor's inverse-ish response curve. Readings outside 20 to
150 cm are rejected and reported as `-1`.

## Current limitations

Be aware of these before reusing anything here.

**The sensor was never calibrated.** The distance formula was not checked against
measured distances, so treat all depth values as approximate.

**`cal_log.csv` is a failed run, kept for the record.** It logs 99 samples across
true distances from 40 to 120 cm. The ADC reads 118 at every one of them and the
estimate sits at roughly 177 cm throughout. A threefold change in real distance
produced no change in the reading, so the sensor was not responding during that run.
It is not evidence of accuracy or of inaccuracy, just a bad capture.

**Accuracy degrades badly at close range.** The GP2Y0A02's response is non-monotonic
below about 20 cm, so a near reading can alias to a far one.

**It is 2.5D, not 3D.** The rig sees one surface from one viewpoint. Anything occluded
from the sensor is simply absent from the cloud.

**The scan is slow.** With settling delays of 50 ms per pan step and 250 ms per tilt
step, a full grid takes minutes. The delays are there because the reading is taken
after the servo has stopped moving, not during.

## Scans

We scanned two shapes.

**Heart-eyes emoji cut-out (provided by the course).** This was the best scan. The
outline, eyes and mouth are visible. The raw file was overwritten, so only the plot is
left.

![Scan of the emoji cut-out](writeup/emoji_scan.png)

**Yoshi printout (our own shape).** This did not work. The first scan
(`scan_yoshi.txt`) returned only scattered readings and no recognizable shape. The
sensor stopped responding to distance later in the project, and we did not find the
cause. It started after we added a 10 uF capacitor across the sensor supply.

| Printout | Scan result |
|---|---|
| <img src="media/yoshi.png" width="220" alt="Yoshi printout"> | <img src="yoshi_raw.png" width="420" alt="Failed Yoshi scan"> |

Yoshi is a Nintendo character. The image is only here to show what we scanned.

## Build and run

```bash
pio run                 # build
pio run -t upload       # upload to the Uno
python3 pc/scangraph.py # capture and plot a scan
```

`calibrate_pio/` is a separate, smaller PlatformIO project that streams raw sensor
readings with the servos idle, used for characterizing the sensor on its own.
