// bench_r4.ino: bench firmware for the Arduino UNO R4 WiFi.
// Upload it once. After that the board is driven from Python on the Pi (bench.py).
//
// Every 100 ms it sends one line over USB:   L=<light 0..1023> B=<button 0|1>
// It obeys three commands, one per line:     led <0..255>      brightness of the LED on pin 9
//                                            matrix <0..100>   a bar on the LED matrix (-1 clears)
//                                            hello             answers  ID bench-r4 1
//
// Wiring:  5V -> LDR -> A0 -> 10 kOhm -> GND        (the Week 8 divider)
//          pin 9 -> 470 Ohm -> LED -> GND
//          pin 2 -> push button -> GND               (optional)

#include "Arduino_LED_Matrix.h"

const int LIGHT_PIN = A0;
const int LED_PIN = 9;
const int BUTTON_PIN = 2;

ArduinoLEDMatrix matrix;
uint8_t frame[8][12];

char line[32];
int length = 0;
unsigned long lastReport = 0;
bool pressedSinceReport = false;

void showBar(int percent) {
  int columns = (percent < 0) ? 0 : (percent * 12 + 50) / 100;
  for (int row = 0; row < 8; row++) {
    for (int col = 0; col < 12; col++) {
      frame[row][col] = (col < columns) ? 1 : 0;
    }
  }
  matrix.renderBitmap(frame, 8, 12);
}

void obey(char *text) {
  if (strncmp(text, "led ", 4) == 0) {
    analogWrite(LED_PIN, constrain(atoi(text + 4), 0, 255));
  } else if (strncmp(text, "matrix ", 7) == 0) {
    showBar(constrain(atoi(text + 7), -1, 100));
  } else if (strcmp(text, "hello") == 0) {
    Serial.println("ID bench-r4 1");
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  matrix.begin();
  showBar(0);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (length > 0) {
        line[length] = 0;
        obey(line);
        length = 0;
      }
    } else if (length < 31) {
      line[length++] = c;
    }
  }

  if (digitalRead(BUTTON_PIN) == LOW) {
    pressedSinceReport = true;
  }

  unsigned long now = millis();
  if (now - lastReport >= 100) {
    lastReport = now;
    Serial.print("L=");
    Serial.print(analogRead(LIGHT_PIN));
    Serial.print(" B=");
    Serial.println(pressedSinceReport ? 1 : 0);
    pressedSinceReport = false;
    digitalWrite(LED_BUILTIN, (now / 500) % 2);     // heartbeat on the L LED
  }
}
