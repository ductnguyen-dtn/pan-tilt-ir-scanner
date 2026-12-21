/**
 * MP2 2.5D scanner firmware (Arduino Uno).
 *
 * Waits for the character 's' over serial, then scans a raster of pan/tilt
 * angles with a Sharp GP2Y0A02 IR sensor on A0. For every grid point it prints
 * one CSV line "pan,tilt,distance" (degrees, degrees, cm). Distance is -1 when
 * the reading is outside the sensor's 20-150 cm range. The laptop side
 * (pc/scangraph.py) reads these lines, saves them, and plots them.
 *
 * Wiring: pan servo on D9, tilt servo on D10, sensor output on A0.
 */
#include <Arduino.h>
#include <Servo.h>

Servo panServo;
Servo tiltServo;

// Pin assignments
const int PAN_PIN = 9;
const int TILT_PIN = 10;
const int SENSOR_PIN = A0;

// Pan sweep (degrees). Each row is swept from PAN_MIN up to PAN_MAX.
const float PAN_MIN = 65.0;
const float PAN_MAX = 118.0;
const float PAN_STEP = 0.5;

// Tilt sweep (degrees). One pan row is scanned per tilt step.
const float TILT_MIN = 112.0;
const float TILT_MAX = 144.0;
const float TILT_STEP = 1.0;

// Settling delays (ms)
const int PAN_DELAY = 50;      // after each pan step, before reading the sensor
const int RETURN_DELAY = 400;  // after returning pan to PAN_MIN at the start of a row
const int TILT_DELAY = 250;    // after each tilt step

bool scanning = false;

/**
 * Convert a servo angle to a pulse width in microseconds.
 *
 * The Servo library maps 0-180 degrees to 544-2400 us. Driving the pulse width
 * directly lets us command fractions of a degree, which write() cannot.
 *
 * @param deg servo angle in degrees
 * @return pulse width in microseconds
 */
int angleToUs(float deg) {
    return 544 + (int)(deg * (2400 - 544) / 180.0 + 0.5);
}

/**
 * Read the sensor and convert to distance.
 *
 * Takes the median of five ADC readings (robust to single-sample spikes at
 * edges), converts to volts, then to distance with d = 27.86 / (V - 0.42) cm.
 *
 * @return distance in cm, or -1 if the reading is outside 20-150 cm
 */
float readDistance() {
    int r[5];

    for (int i = 0; i < 5; i++) {
        r[i] = analogRead(SENSOR_PIN);
        delay(5);
    }

    // insertion sort, take the median
    for (int i = 1; i < 5; i++) {
        int key = r[i];
        int j = i - 1;
        while (j >= 0 && r[j] > key) {
            r[j + 1] = r[j];
            j--;
        }
        r[j + 1] = key;
    }

    float reading = r[2];
    float voltage = reading * 5.0 / 1023.0;

    if (voltage < 0.42)
        return -1;

    float distance = 27.86 / (voltage - 0.42);

    if (distance < 20 || distance > 150)
        return -1;

    return distance;
}

/** Attach both servos to their pins if they are not already attached. */
void attachServos() {
    if (!panServo.attached())
        panServo.attach(PAN_PIN);

    if (!tiltServo.attached())
        tiltServo.attach(TILT_PIN);
}

/** Release both servos so they stop being driven after a scan. */
void detachServos() {
    panServo.detach();
    tiltServo.detach();
}

/**
 * Move pan to an angle, wait for it to settle, read the sensor, and print
 * one CSV line "pan,tilt,distance".
 *
 * @param panAngle  pan angle in degrees
 * @param tiltAngle current tilt angle in degrees (printed, already set)
 */
void measure(float panAngle, float tiltAngle) {
    panServo.writeMicroseconds(angleToUs(panAngle));

    delay(PAN_DELAY);

    float distance = readDistance();

    Serial.print(panAngle, 1);
    Serial.print(",");
    Serial.print(tiltAngle, 1);
    Serial.print(",");
    Serial.println(distance, 2);
}

/**
 * Run one full raster scan.
 *
 * For each tilt row: set tilt, return pan to the start, then sweep pan in one
 * direction only so servo lag is the same on every row. Prints SCAN_START, a
 * CSV header, the data lines, and finally SCAN_COMPLETE.
 */
void scan() {
    scanning = true;

    attachServos();

    Serial.println("SCAN_START");
    Serial.println("pan,tilt,distance");

    for (float tilt = TILT_MIN; tilt <= TILT_MAX && scanning; tilt += TILT_STEP) {

        tiltServo.writeMicroseconds(angleToUs(tilt));
        delay(TILT_DELAY);

        // Always sweep pan the same direction so servo lag is identical on
        // every row. Return to the start and let the servo settle first.
        panServo.writeMicroseconds(angleToUs(PAN_MIN));
        delay(RETURN_DELAY);

        for (float pan = PAN_MIN; pan <= PAN_MAX && scanning; pan += PAN_STEP)
            measure(pan, tilt);
    }

    Serial.println("SCAN_COMPLETE");

    scanning = false;
    detachServos();
}

/** Start the serial port (9600 baud, matching pc/scangraph.py). */
void setup() {
    Serial.begin(9600);
}

/** Wait for the character 's' (or 'S') from the laptop, then run a scan. */
void loop() {
    if (!Serial.available())
        return;

    char command = Serial.read();

    if (command == 's' || command == 'S')
        scan();
}
