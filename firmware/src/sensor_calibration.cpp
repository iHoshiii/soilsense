#include "sensor_calibration.h"
#include "sensor_settings.h"
#include <Preferences.h>

namespace S = SensorSettings;

static Preferences calPrefs;
static bool prefsReady = false;
static float storedDryMv = NAN;
static float storedWetMv = NAN;
static TwoPointCalibration storedPh = {};

static void loadCompileTimeDefaults() {
  storedDryMv = S::moistureDryMillivolts;
  storedWetMv = S::moistureWetMillivolts;
  storedPh = {S::phMillivoltsA, S::phValueA, S::phMillivoltsB, S::phValueB};
}

void beginSensorCalibration() {
  loadCompileTimeDefaults();
  prefsReady = calPrefs.begin("soil-cal", false);
  if (!prefsReady) {
    Serial.println("Calibration NVS storage unavailable; using compile-time settings only.");
    return;
  }

  float dry = calPrefs.getFloat("m_dry", NAN);
  float wet = calPrefs.getFloat("m_wet", NAN);
  if (validMoistureCalibration(dry, wet)) {
    storedDryMv = dry;
    storedWetMv = wet;
    Serial.printf("Loaded saved moisture calibration: dry=%.1f mV, wet=%.1f mV\n", storedDryMv, storedWetMv);
  }

  TwoPointCalibration ph;
  ph.mvA = calPrefs.getFloat("p_mvA", NAN);
  ph.valA = calPrefs.getFloat("p_valA", NAN);
  ph.mvB = calPrefs.getFloat("p_mvB", NAN);
  ph.valB = calPrefs.getFloat("p_valB", NAN);
  if (validPhCalibration(ph)) {
    storedPh = ph;
    Serial.printf("Loaded saved pH calibration: A(%.2f @ %.1f mV), B(%.2f @ %.1f mV)\n",
                  storedPh.valA, storedPh.mvA, storedPh.valB, storedPh.mvB);
  }
}

bool hasMoistureCalibration() { return validMoistureCalibration(storedDryMv, storedWetMv); }
float activeMoistureDryMv() { return storedDryMv; }
float activeMoistureWetMv() { return storedWetMv; }

bool saveMoistureCalibration(float dryMv, float wetMv) {
  if (!prefsReady || !validMoistureCalibration(dryMv, wetMv)) return false;
  if (calPrefs.putFloat("m_dry", dryMv) == 0 || calPrefs.putFloat("m_wet", wetMv) == 0) return false;
  storedDryMv = dryMv;
  storedWetMv = wetMv;
  return true;
}

bool clearMoistureCalibration() {
  if (!prefsReady) return false;
  calPrefs.remove("m_dry");
  calPrefs.remove("m_wet");
  storedDryMv = S::moistureDryMillivolts;
  storedWetMv = S::moistureWetMillivolts;
  return true;
}

bool hasPhCalibration() { return validPhCalibration(storedPh); }
TwoPointCalibration activePhCalibration() { return storedPh; }

bool savePhCalibration(const TwoPointCalibration& cal) {
  if (!prefsReady || !validPhCalibration(cal)) return false;
  if (calPrefs.putFloat("p_mvA", cal.mvA) == 0 || calPrefs.putFloat("p_valA", cal.valA) == 0
      || calPrefs.putFloat("p_mvB", cal.mvB) == 0 || calPrefs.putFloat("p_valB", cal.valB) == 0) {
    return false;
  }
  storedPh = cal;
  return true;
}

bool clearPhCalibration() {
  if (!prefsReady) return false;
  calPrefs.remove("p_mvA");
  calPrefs.remove("p_valA");
  calPrefs.remove("p_mvB");
  calPrefs.remove("p_valB");
  storedPh = {S::phMillivoltsA, S::phValueA, S::phMillivoltsB, S::phValueB};
  return true;
}
