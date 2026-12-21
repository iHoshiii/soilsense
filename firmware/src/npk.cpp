#include "npk.h"
#include "sensor_settings.h"

namespace S = SensorSettings;
static_assert(!S::npkEnabled || (S::npkFirstRegister >= 0 && S::npkFirstRegister <= 65533
    && S::npkAddress >= 1 && S::npkAddress <= 247 && (S::npkFunction == 3 || S::npkFunction == 4)),
    "Set the NPK address, read function and first register from the probe manual");
static const char* status = "not_installed";
static String lastHex = "none";

static String formatHex(const uint8_t* bytes, size_t count) {
  if (count == 0) return "none (0 bytes)";
  String out;
  char buf[4];
  for (size_t i = 0; i < count; ++i) {
    if (i > 0) out += ' ';
    snprintf(buf, sizeof(buf), "%02X", bytes[i]);
    out += buf;
  }
  return out;
}

static uint16_t crc16(const uint8_t* bytes, size_t size) {
  uint16_t crc = 0xffff;
  for (size_t i = 0; i < size; ++i) {
    crc ^= bytes[i];
    for (int bit = 0; bit < 8; ++bit) {
      crc = (crc & 1) ? (crc >> 1) ^ 0xa001 : crc >> 1;
    }
  }
  return crc;
}

static void setTransmit(bool enabled) {
  if (S::npkDirection >= 0) digitalWrite(S::npkDirection, enabled ? HIGH : LOW);
}

// Read a single 16-bit Modbus holding register (length = 0x0001), matching DFRobot SEN0605 docs.
static bool readSingleRegister(uint16_t reg, int32_t& outValue, size_t& outReceived, String& outHex) {
  uint8_t request[] = {S::npkAddress, S::npkFunction, uint8_t(reg >> 8), uint8_t(reg), 0, 1, 0, 0};
  const uint16_t crc = crc16(request, 6);
  request[6] = uint8_t(crc);
  request[7] = uint8_t(crc >> 8);
  while (Serial1.available()) Serial1.read();
  setTransmit(true);
  Serial1.write(request, sizeof(request));
  Serial1.flush();
  setTransmit(false);

  uint8_t response[7];
  size_t received = 0;
  uint32_t start = millis();
  while (received < sizeof(response) && millis() - start < 500) {
    if (Serial1.available()) response[received++] = Serial1.read();
    else delay(1);
    if (received >= 2 && response[1] == (S::npkFunction | 0x80) && received == 5) break;
  }
  outReceived = received;
  outHex = formatHex(response, received);
  if (received != sizeof(response) || response[0] != S::npkAddress || response[1] != S::npkFunction
      || response[2] != 2 || crc16(response, 5) != (response[5] | (response[6] << 8))) {
    return false;
  }
  outValue = (response[3] << 8) | response[4];
  return true;
}

void beginNpk() {
  if (!S::npkEnabled) return;
  if (S::npkDirection >= 0) pinMode(S::npkDirection, OUTPUT);
  setTransmit(false);
  Serial1.begin(S::npkBaud, SERIAL_8N1, S::npkRx, S::npkTx);
  status = "unknown";
}

void readNpk(SensorReading& reading) {
  if (!S::npkEnabled) return;
  const uint16_t base = static_cast<uint16_t>(S::npkFirstRegister);
  int32_t n = -1, p = -1, k = -1;
  size_t rN = 0, rP = 0, rK = 0;
  String hN, hP, hK;

  bool okN = readSingleRegister(base, n, rN, hN);
  delay(80);
  bool okP = readSingleRegister(base + 1, p, rP, hP);
  delay(80);
  bool okK = readSingleRegister(base + 2, k, rK, hK);

  lastHex = "N[" + hN + "] P[" + hP + "] K[" + hK + "]";
  if (okN && okP && okK) {
    reading.nitrogenRaw = n;
    reading.phosphorusRaw = p;
    reading.potassiumRaw = k;
    status = "raw";
  } else if (rN == 0 && rP == 0 && rK == 0) {
    status = "timeout";
  } else {
    status = "error";
  }
}

const char* npkState() { return status; }

String npkLastHex() { return lastHex; }

String scanNpkProbe() {
  if (!S::npkEnabled) return "NPK disabled in sensor_settings.h\n";
  const uint32_t bauds[] = {9600, 4800, 2400};
  const uint16_t regs[] = {0x001E, 0x0003};
  String report;
  for (uint32_t baud : bauds) {
    Serial1.end();
    delay(20);
    Serial1.begin(baud, SERIAL_8N1, S::npkRx, S::npkTx);
    delay(20);
    for (uint16_t reg : regs) {
      int32_t val = -1;
      size_t got = 0;
      String hex;
      bool ok = readSingleRegister(reg, val, got, hex);
      char line[96];
      snprintf(line, sizeof(line), "baud=%lu addr=%u reg=0x%04X (len=1) -> ",
               static_cast<unsigned long>(baud), S::npkAddress, reg);
      report += line;
      report += hex;
      if (ok) {
        report += "  [OK val=" + String(val) + "]";
      }
      report += "\n";
      delay(60);
    }
  }
  Serial1.end();
  delay(20);
  Serial1.begin(S::npkBaud, SERIAL_8N1, S::npkRx, S::npkTx);
  return report;
}
