// Stub minimo de Arduino/ESP32 para comprobar que el .ino compila en el computador (solo sintaxis y tipos).
#pragma once
#include <cstdint>
#include <cstdio>
#include <cmath>
#include <string>
typedef uint8_t byte;
#define IRAM_ATTR
#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define RISING 1
#define FALLING 2
inline void pinMode(int, int) {}
inline void digitalWrite(int, int) {}
inline int digitalRead(int) { return 1; }
inline uint32_t millis() { return 0; }
inline uint32_t micros() { return 0; }
inline void delay(uint32_t) {}
inline int digitalPinToInterrupt(int p) { return p; }
inline void attachInterrupt(int, void (*)(), int) {}
inline void noInterrupts() {}
inline void interrupts() {}
template <class T> T constrain(T x, T a, T b) { return x < a ? a : (x > b ? b : x); }
struct String : std::string { String(const std::string &s = "") : std::string(s) {} void trim() {} bool startsWith(const char *p) const { return rfind(p, 0) == 0; } };
struct SerialStub { void begin(int) {} int available() { return 0; } String readStringUntil(char) { return String(); }
  template <class... A> void printf(const char *f, A... a) { ::printf(f, a...); } void println(const char *s) { puts(s); } };
static SerialStub Serial;
#ifndef ESP_ARDUINO_VERSION_MAJOR
#define ESP_ARDUINO_VERSION_MAJOR 3
#endif
inline bool ledcAttach(int, uint32_t, uint8_t) { return true; }
inline void ledcSetup(int, uint32_t, uint8_t) {}
inline void ledcAttachPin(int, int) {}
inline void ledcWrite(int, uint32_t) {}
