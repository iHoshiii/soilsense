#include "sensors.h"
#include "calibration_math.h"
#include "npk.h"
#include "ph_correction.h"
#include "ph_offset_math.h"
#include "sensor_calibration.h"
#include "sensor_settings.h"
#include <DallasTemperature.h>
#include <OneWire.h>

namespace S = SensorSettings;
static OneWire bus;
static DallasTemperature temperature(&bus);
static const char* phStatus = "not_installed";
static const char* moistureStatus = "not_installed";
static const char* temperatureStatus = "not_installed";

static bool adcPin(int pin) { return pin >= 32 && pin <= 39; }

static float millivolts(int pin) {
  uint32_t sum = 0;
  for (int sample = 0; sample < 16; ++sample) { sum += analogReadMilliVolts(pin); delay(2); }
  return sum / 16.0f;
}

// Trimmed average of 32 ADC readings (drops 4 lowest and 4 highest) for stable calibration capture.
static float stableMillivolts(int pin) {
  constexpr int count = 32;
  uint32_t samples[count];
  for (int i = 0; i < count; ++i) {
    samples[i] = analogReadMilliVolts(pin);
    delay(5);
  }
  for (int i = 1; i < count; ++i) {
    uint32_t key = samples[i];
    int j = i - 1;
    while (j >= 0 && samples[j] > key) {
      samples[j + 1] = samples[j];
      --j;
    }
    samples[j + 1] = key;
  }
  uint32_t sum = 0;
  for (int i = 4; i < count - 4; ++i) sum += samples[i];
  return sum / float(count - 8);
}

void beginSensors() {
  beginSensorCalibration();
  beginNpk();
  if (S::temperatureEnabled) {
    bus.begin(S::temperaturePin);
    temperature.begin();
    temperature.setResolution(12);
    temperatureStatus = "unknown";
  }
  if (S::phEnabled) {
    phStatus = adcPin(S::phPin) ? "unknown" : "error";
    if (adcPin(S::phPin)) analogSetPinAttenuation(S::phPin, ADC_11db);
  }
  if (S::moistureEnabled) {
    moistureStatus = adcPin(S::moisturePin) ? "unknown" : "error";
    if (adcPin(S::moisturePin)) analogSetPinAttenuation(S::moisturePin, ADC_11db);
  }
}

SensorReading readSensors() {
  SensorReading reading;
  if (S::temperatureEnabled) {
    temperature.requestTemperatures();
    float value = temperature.getTempCByIndex(0);
    bool valid = isfinite(value) && value != DEVICE_DISCONNECTED_C && value >= -55 && value <= 125;
    temperatureStatus = valid ? "ok" : "error";
    if (valid) reading.temperature = value;
  }
  if (S::phEnabled && adcPin(S::phPin)) {
    float voltage = millivolts(S::phPin);
    Serial.printf("pH input: %.1f mV\n", voltage);
    bool validVoltage = validAdcMillivolts(voltage);
    phStatus = validVoltage ? "unknown" : "error";
    if (hasPhCalibration() && validVoltage) {
      float value = computePhFromMillivolts(voltage, activePhCalibration());
      float corrected = (isfinite(value) && phCorrectionReady()) ? correctedPh(value, phOffset()) : NAN;
      Serial.printf("pH before offset: %.6f | Offset: %+.6f\n", value, phOffset());
      if (isfinite(corrected)) {
        reading.ph = corrected;
        reading.phBeforeOffset = value;
        reading.phAppliedOffset = phOffset();
        phStatus = "ok";
      } else {
        phStatus = "error";
      }
    }
  }
  if (S::moistureEnabled && adcPin(S::moisturePin)) {
    float voltage = millivolts(S::moisturePin);
    Serial.printf("Moisture input: %.1f mV\n", voltage);
    bool validVoltage = validAdcMillivolts(voltage);
    moistureStatus = validVoltage ? "unknown" : "error";
    if (hasMoistureCalibration() && validVoltage) {
      float value = computeMoisturePercent(voltage, activeMoistureDryMv(), activeMoistureWetMv());
      if (isfinite(value)) {
        reading.moisture = value;
        moistureStatus = "ok";
      } else {
        moistureStatus = "error";
      }
    }
  }
  readNpk(reading);
  return reading;
}

float moistureInputMillivolts() {
  if (!S::moistureEnabled || !adcPin(S::moisturePin)) return NAN;
  return millivolts(S::moisturePin);
}

float phInputMillivolts() {
  if (!S::phEnabled || !adcPin(S::phPin)) return NAN;
  return millivolts(S::phPin);
}

float captureMoistureMillivolts() {
  if (!S::moistureEnabled || !adcPin(S::moisturePin)) return NAN;
  return stableMillivolts(S::moisturePin);
}

float capturePhMillivolts() {
  if (!S::phEnabled || !adcPin(S::phPin)) return NAN;
  return stableMillivolts(S::phPin);
}

float readTemperatureC() {
  if (!S::temperatureEnabled) return NAN;
  temperature.requestTemperatures();
  float value = temperature.getTempCByIndex(0);
  bool valid = isfinite(value) && value != DEVICE_DISCONNECTED_C && value >= -55 && value <= 125;
  temperatureStatus = valid ? "ok" : "error";
  return valid ? value : NAN;
}

const char* phState() { return phStatus; }
const char* moistureState() { return moistureStatus; }
const char* temperatureState() { return temperatureStatus; }
