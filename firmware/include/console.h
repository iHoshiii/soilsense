#pragma once
#include <Arduino.h>

void captureScan(const String& sample, const String& location);
void printHelp();
void handleSerial();
void pollMoistureStream();
