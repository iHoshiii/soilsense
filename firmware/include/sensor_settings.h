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
constexpr uint32_t npkBaud = 4800;
constexpr uint8_t npkAddress = 1, npkFunction = 3;
// Verified live on SOIL NPK STORAGE probe at 4800 baud (0x0003-0x0005 for N, P, K).
constexpr int npkFirstRegister = 0x0003;
// Replace NAN with measured calibration points, never guessed constants.
constexpr float phMillivoltsA = NAN;
constexpr float phValueA = NAN;
constexpr float phMillivoltsB = NAN;
constexpr float phValueB = NAN;
constexpr float moistureDryMillivolts = NAN;
constexpr float moistureWetMillivolts = NAN;
}
