"""Shared trig for turning (pan, tilt, distance) samples into X/Y/Z points (cm).

Frame: origin on the pan axis at pan-servo height. X right, Y up, Z forward
(toward the shape when pan == PAN_FRONT).

Mechanism (from the build photos):
  pan servo (vertical axis) -> arm -> tilt servo (horizontal axis along the arm)
  -> L bracket -> sensor. The beam is perpendicular to the tilt axis.
  Bracket: 1.8 cm from the tilt axis (perpendicular to axis and beam), then
  90 deg, 2 cm along the beam to the middle of the sensor's back panel.
"""
import numpy as np

# ---- MEASURE / TUNE ------------------------------------------------------
PAN_FRONT = 91.0     # pan angle where the beam points at the shape's center
TILT_LEVEL = 127.0   # tilt angle where the beam is horizontal
PAN_SIGN = +1        # -1 if the picture is mirrored left/right
TILT_SIGN = -1       # -1: bigger tilt angle = beam points DOWN (matches scan.txt)
ARM = 10.0           # cm, pan axis -> tilt axis, sideways of the beam  (MEASURE!)
AXIS_H = 0.0         # cm, tilt axis height above pan-axis origin (only shifts Y)
BRACKET_PERP = 1.8   # cm, tilt axis -> bracket corner (+ = above axis when level)
BRACKET_FWD = 2.0    # cm, corner -> sensor back panel, along the beam
SENSOR_DEPTH = 0.0   # cm, back panel -> reference plane of your calibration
                     # (0 if you calibrated from the back panel; ~1.5 if from the front lens)
LAG_DEG = 3.0        # servo lag: pan reads ahead of actual by this much, in sweep direction
SERPENTINE = False   # True only for old scan.txt (alternate rows swept in reverse)
# --------------------------------------------------------------------------


def to_points(pan, tilt, dist, serpentine=SERPENTINE):
    """Convert scan samples to 3D points.

    Args:
        pan: pan servo angles in degrees (array-like).
        tilt: tilt servo angles in degrees (array-like).
        dist: sensor distances in cm, measured along the beam (array-like).
        serpentine: True if alternate rows were swept in opposite directions
            (only for older scans), so the lag correction flips sign per row.

    Returns:
        (x, y, z, pan_true): point coordinates in cm (X right, Y up, Z forward
        from the pan axis) and the lag-corrected pan angles in degrees.
    """
    pan, tilt, dist = (np.asarray(a, float) for a in (pan, tilt, dist))

    # Lag: while sweeping up, reported pan is ahead of the real one (and vice versa).
    if serpentine:
        row = np.round(tilt - tilt.min()).astype(int)
        direction = np.where(row % 2 == 0, 1.0, -1.0)
    else:
        direction = 1.0
    pan_true = pan - direction * LAG_DEG

    az = np.radians(PAN_SIGN * (pan_true - PAN_FRONT))
    el = np.radians(TILT_SIGN * (tilt - TILT_LEVEL))

    # Beam direction and its "up" partner in the tilt plane
    fx, fz = np.sin(az), np.cos(az)                 # horizontal beam azimuth
    side = np.stack([np.cos(az), -np.sin(az)])      # horizontal, perpendicular to beam
    ch, sh = np.cos(el), np.sin(el)

    # Sensor reference point: tilt axis + bracket offsets rotated by tilt angle
    fwd_off = BRACKET_FWD - SENSOR_DEPTH
    off_f = fwd_off * ch - BRACKET_PERP * sh        # along beam (horizontal part below)
    off_u = fwd_off * sh + BRACKET_PERP * ch        # vertical

    sx = ARM * side[0] + off_f * fx
    sz = ARM * side[1] + off_f * fz
    sy = AXIS_H + off_u

    x = sx + dist * ch * fx
    z = sz + dist * ch * fz
    y = sy + dist * sh
    return x, y, z, pan_true
