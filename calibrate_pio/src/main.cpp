// Calibration helper: prints averaged ADC, voltage and the formula's predicted distance.
// Separate PlatformIO project so it does not overwrite the scan firmware in ../src.
#include <Arduino.h>

const int SENSOR_PIN = A0;

void setup() {
    Serial.begin(9600);
    Serial.println("adc,voltage,predicted_cm");
}

void loop() {
    long total = 0;
    for (int i = 0; i < 50; i++) {
        total += analogRead(SENSOR_PIN);
        delay(10);
    }
    float adc = total / 50.0;
    float v = adc * 5.0 / 1023.0;
    float predicted = (v > 0.42) ? 27.86 / (v - 0.42) : -1;

    Serial.print(adc, 1);
    Serial.print(",");
    Serial.print(v, 3);
    Serial.print(",");
    Serial.println(predicted, 1);
    delay(500);
}
