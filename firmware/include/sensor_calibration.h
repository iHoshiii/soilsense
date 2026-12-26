#pragma once
#include <Arduino.h>
#include "calibration_math.h"

void beginSensorCalibration();

bool hasMoistureCalibration();
float activeMoistureDryMv();
float activeMoistureWetMv();
bool saveMoistureCalibration(float dryMv, float wetMv);
bool clearMoistureCalibration();

bool hasPhCalibration();
TwoPointCalibration activePhCalibration();
bool savePhCalibration(const TwoPointCalibration& cal);
bool clearPhCalibration();
