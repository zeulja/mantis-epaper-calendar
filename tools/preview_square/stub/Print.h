#pragma once
#include <cstring>
#include <cstdint>
class Print { public: virtual size_t write(uint8_t)=0; virtual ~Print(){}
  size_t write(const char* s){size_t n=0; while(*s){write((uint8_t)*s++);n++;} return n;}
  size_t print(const char* s){return write(s);} size_t print(char c){return write((uint8_t)c);} };
