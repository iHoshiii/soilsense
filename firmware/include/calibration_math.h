#pragma once
#include <cmath>

struct TwoPointCalibration {
  float mvA;
  float valA;
  float mvB;
  float valB;
  constexpr TwoPointCalibration(float aMv = NAN, float aVal = NAN, float bMv = NAN, float bVal = NAN)
      : mvA(aMv), valA(aVal), mvB(bMv), valB(bVal) {}
};

inline bool validAdcMillivolts(float mv) {
  return std::isfinite(mv) && mv > 50.0f && mv < 3050.0f;
}

inline bool validPhCalibration(const TwoPointCalibration& cal) {
  return validAdcMillivolts(cal.mvA) && validAdcMillivolts(cal.mvB)
      && std::fabs(cal.mvA - cal.mvB) >= 10.0f
      && std::isfinite(cal.valA) && std::isfinite(cal.valB)
      && cal.valA >= 0.0f && cal.valA <= 14.0f
      && cal.valB >= 0.0f && cal.valB <= 14.0f
      && std::fabs(cal.valA - cal.valB) >= 0.5f;
}

inline bool validMoistureCalibration(float dryMv, float wetMv) {
  return validAdcMillivolts(dryMv) && validAdcMillivolts(wetMv)
      && std::fabs(dryMv - wetMv) >= 50.0f;
}

// Returns raw (pre-offset) pH from measured GPIO34 divider millivolts, or NAN if invalid/out of range.
inline float computePhFromMillivolts(float mv, const TwoPointCalibration& cal) {
  if (!validAdcMillivolts(mv) || !validPhCalibration(cal)) return NAN;
  float ph = cal.valA + (mv - cal.mvA) * (cal.valB - cal.valA) / (cal.mvB - cal.mvA);
  if (!std::isfinite(ph) || ph < 0.0f || ph > 14.0f) return NAN;
  return ph;
}

// Returns calibrated moisture reference index (0..100%), clamping small <=5% endpoint drift.
inline float computeMoisturePercent(float mv, float dryMv, float wetMv) {
  if (!validAdcMillivolts(mv) || !validMoistureCalibration(dryMv, wetMv)) return NAN;
  float pct = 100.0f * (mv - dryMv) / (wetMv - dryMv);
  if (!std::isfinite(pct) || pct < -5.0f || pct > 105.0f) return NAN;
  if (pct < 0.0f) return 0.0f;
  if (pct > 100.0f) return 100.0f;
  return pct;
}
