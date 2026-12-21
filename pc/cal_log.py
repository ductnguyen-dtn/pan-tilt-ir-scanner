"""Capture calibration readings from calibrate_sketch.ino with timestamps.

Usage (sensor at a known distance from a flat wall, sketch already uploaded):
    python3 pc/cal_log.py <true_distance_cm> [seconds]
Appends every line the Arduino prints to cal_log.csv as:
    unix_time,true_cm,adc,voltage,predicted_cm
Close the Arduino Serial Monitor first (it holds the port).
"""
import sys
import time
import serial

PORT = "/dev/ttyACM0"
BAUD = 9600

true_cm = float(sys.argv[1])
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0

ser = serial.Serial(PORT, BAUD, timeout=2)
time.sleep(2.0)          # the Uno resets when the port opens
ser.reset_input_buffer()

n = 0
end = time.time() + seconds
with open("cal_log.csv", "a") as f:
    while time.time() < end:
        line = ser.readline().decode(errors="ignore").strip()
        parts = line.split(",")
        if len(parts) != 3:
            continue
        try:
            adc, volts, pred = (float(p) for p in parts)
        except ValueError:
            continue     # header line
        f.write(f"{time.time():.2f},{true_cm},{adc},{volts},{pred}\n")
        n += 1
ser.close()
print(f"saved {n} readings at {true_cm} cm to cal_log.csv")
