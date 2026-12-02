#pragma once
#include "Arduino.h"
struct ESP32PWM { static void allocateTimer(int) {} void attachPin(uint8_t, double, uint8_t = 10) {} void writeScaled(float) {} };
struct Servo { void setPeriodHertz(int) {} int attach(int, int, int) { return 0; } void write(int) {} };
