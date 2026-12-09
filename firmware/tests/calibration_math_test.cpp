#include "calibration_math.h"
#include "ph_offset_math.h"
#include <cassert>
#include <cmath>

static bool near(float actual, float expected, float eps = 0.01f) {
  return std::isfinite(actual) && std::fabs(actual - expected) <= eps;
}

int main() {
  // 1. Moisture calibration (typical SEN0308 inverted slope: dry higher mV, wet lower mV)
  assert(validMoistureCalibration(2320.0f, 1050.0f));
  assert(!validMoistureCalibration(NAN, 1050.0f));
  assert(!validMoistureCalibration(2320.0f, 2300.0f));  // < 50 mV separation rejected
  assert(!validMoistureCalibration(40.0f, 1050.0f));    // below 50 mV floor rejected
  assert(!validMoistureCalibration(3100.0f, 1050.0f));  // above 3050 mV ceiling rejected

  assert(near(computeMoisturePercent(2320.0f, 2320.0f, 1050.0f), 0.0f));
  assert(near(computeMoisturePercent(1050.0f, 2320.0f, 1050.0f), 100.0f));
  assert(near(computeMoisturePercent(1685.0f, 2320.0f, 1050.0f), 50.0f));
  // Small endpoint drift within +/-5% clamps cleanly to 0% or 100%
  assert(near(computeMoisturePercent(2340.0f, 2320.0f, 1050.0f), 0.0f));
  assert(near(computeMoisturePercent(1030.0f, 2320.0f, 1050.0f), 100.0f));
  // Wildly out-of-range reading (>5% beyond endpoint) returns NAN
  assert(std::isnan(computeMoisturePercent(2500.0f, 2320.0f, 1050.0f)));
  assert(std::isnan(computeMoisturePercent(800.0f, 2320.0f, 1050.0f)));

  // Also works with non-inverted slope (dry < wet)
  assert(near(computeMoisturePercent(1500.0f, 1000.0f, 2000.0f), 50.0f));

  // 2. pH two-point calibration (typical SEN0161 through 11k/10k divider)
  TwoPointCalibration phCal = {890.0f, 6.86f, 1060.0f, 4.00f};
  assert(validPhCalibration(phCal));
  assert(!validPhCalibration({NAN, 6.86f, 1060.0f, 4.00f}));
  assert(!validPhCalibration({890.0f, 6.86f, 895.0f, 4.00f}));   // < 10 mV apart
  assert(!validPhCalibration({890.0f, 6.86f, 1060.0f, 6.90f}));  // < 0.5 pH apart
  assert(!validPhCalibration({890.0f, -1.0f, 1060.0f, 4.00f}));  // out of 0..14
  assert(!validPhCalibration({890.0f, 6.86f, 1060.0f, 15.0f}));  // out of 0..14

  assert(near(computePhFromMillivolts(890.0f, phCal), 6.86f));
  assert(near(computePhFromMillivolts(1060.0f, phCal), 4.00f));
  assert(near(computePhFromMillivolts(975.0f, phCal), 5.43f));
  // Combined with ph_offset_math
  assert(near(correctedPh(computePhFromMillivolts(890.0f, phCal), 0.14f), 7.00f));
  // Out of 0..14 range returns NAN
  assert(std::isnan(computePhFromMillivolts(2000.0f, phCal)));
  assert(std::isnan(computePhFromMillivolts(40.0f, phCal)));
  return 0;
}
