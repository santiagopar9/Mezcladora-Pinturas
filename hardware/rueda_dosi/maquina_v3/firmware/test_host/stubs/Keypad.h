#pragma once
#include "Arduino.h"
#define makeKeymap(x) ((char *)x)
struct Keypad { Keypad(char *, byte *, byte *, byte, byte) {} char getKey() { return 0; } void setDebounceTime(int) {} };
