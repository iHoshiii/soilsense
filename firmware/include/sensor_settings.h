#pragma once
#include <math.h>

namespace SensorSettings {
// Enable each input only after checking the purchased board and sensor wiring.
constexpr bool temperatureEnabled = false;
constexpr int temperaturePin = 4;
constexpr bool phEnabled = true;
constexpr int phPin = 34;
constexpr bool moistureEnabled = true;
constexpr int moisturePin = 35;
constexpr bool npkEnabled = true;
constexpr int npkRx = 26, npkTx = 27;
// Use -1 for automatic direction or GPIO25 for a breakout with DE and /RE.
constexpr int npkDirection = -1;
constexpr uint32_t npkBaud = 9600;
constexpr uint8_t npkAddress = 1, npkFunction = 3;
// DFRobot SEN0605 uses 9600 baud and registers 0x001E (N), 0x001F (P), 0x0020 (K).
constexpr int npkFirstRegister = 0x001E;
// Replace NAN with measured calibration points, never guessed constants.
constexpr float phMillivoltsA = NAN;
constexpr float phValueA = NAN;
constexpr float phMillivoltsB = NAN;
constexpr float phValueB = NAN;
constexpr float moistureDryMillivolts = NAN;
constexpr float moistureWetMillivolts = NAN;
}
