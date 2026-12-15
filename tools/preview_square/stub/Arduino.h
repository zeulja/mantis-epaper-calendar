#pragma once
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <ctime>
#include <algorithm>
#define PROGMEM
#define pgm_read_byte(a) (*(const uint8_t*)(a))
#define pgm_read_word(a) (*(const uint16_t*)(a))
#define pgm_read_dword(a) (*(const uint32_t*)(a))
#define pgm_read_pointer(a) (*(void* const*)(a))
typedef bool boolean;
class __FlashStringHelper;
class String { public: const char* p=""; String(const char* s=""):p(s){} unsigned length() const {return strlen(p);} const char* c_str() const {return p;} };
#include "Print.h"
using std::min; using std::max;
#define radians(d) ((d)*M_PI/180.0)
