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

static void setTransmit(bool enabled) {
  if (S::npkDirection >= 0) digitalWrite(S::npkDirection, enabled ? HIGH : LOW);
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

void beginNpk() {
  if (!S::npkEnabled) return;
  if (S::npkDirection >= 0) pinMode(S::npkDirection, OUTPUT);
  setTransmit(false);
  Serial1.begin(S::npkBaud, SERIAL_8N1, S::npkRx, S::npkTx);
  status = "unknown";
}

void readNpk(SensorReading& reading) {
  if (!S::npkEnabled) return;
  const uint16_t first = static_cast<uint16_t>(S::npkFirstRegister);
  uint8_t request[] = {S::npkAddress, S::npkFunction, uint8_t(first >> 8), uint8_t(first), 0, 3, 0, 0};
  const uint16_t crc = crc16(request, 6);
  request[6] = uint8_t(crc);
  request[7] = uint8_t(crc >> 8);
  while (Serial1.available()) Serial1.read();
  setTransmit(true);
  Serial1.write(request, sizeof(request));
  Serial1.flush();
  setTransmit(false);

  uint8_t response[11];
  size_t received = 0;
  uint32_t start = millis();
  while (received < sizeof(response) && millis() - start < 300) {
    if (Serial1.available()) response[received++] = Serial1.read();
    else delay(1);
    if (received >= 2 && response[1] == (S::npkFunction | 0x80) && received == 5) break;
  }
  status = received == 0 ? "timeout" : "error";
  lastHex = formatHex(response, received);
  if (received != sizeof(response) || response[0] != S::npkAddress || response[1] != S::npkFunction
      || response[2] != 6 || crc16(response, 9) != (response[9] | (response[10] << 8))) return;
  reading.nitrogenRaw = (response[3] << 8) | response[4];
  reading.phosphorusRaw = (response[5] << 8) | response[6];
  reading.potassiumRaw = (response[7] << 8) | response[8];
  status = "raw";
}

const char* npkState() { return status; }

String npkLastHex() { return lastHex; }

String scanNpkProbe() {
  if (!S::npkEnabled) return "NPK disabled in sensor_settings.h\n";
  const uint32_t bauds[] = {4800, 9600, 2400};
  const uint16_t regs[] = {0x0003, 0x001E, 0x0000};
  String report;
  for (uint32_t baud : bauds) {
    Serial1.end();
    delay(20);
    Serial1.begin(baud, SERIAL_8N1, S::npkRx, S::npkTx);
    delay(20);
    for (uint16_t reg : regs) {
      uint8_t req[] = {S::npkAddress, S::npkFunction, uint8_t(reg >> 8), uint8_t(reg), 0, 3, 0, 0};
      const uint16_t crc = crc16(req, 6);
      req[6] = uint8_t(crc);
      req[7] = uint8_t(crc >> 8);
      while (Serial1.available()) Serial1.read();
      setTransmit(true);
      Serial1.write(req, sizeof(req));
      Serial1.flush();
      setTransmit(false);

      uint8_t resp[16];
      size_t got = 0;
      uint32_t start = millis();
      while (got < sizeof(resp) && millis() - start < 350) {
        if (Serial1.available()) resp[got++] = Serial1.read();
        else delay(1);
      }
      char line[96];
      snprintf(line, sizeof(line), "baud=%lu addr=%u reg=0x%04X -> ",
               static_cast<unsigned long>(baud), S::npkAddress, reg);
      report += line;
      report += formatHex(resp, got);
      report += "\n";
    }
  }
  Serial1.end();
  delay(20);
  Serial1.begin(S::npkBaud, SERIAL_8N1, S::npkRx, S::npkTx);
  return report;
}
