#include "console.h"
#include "calibration_math.h"
#include "local_log.h"
#include "npk.h"
#include "ph_correction.h"
#include "ph_offset_math.h"
#include "reader_clock.h"
#include "reader_wifi.h"
#include "sensor_calibration.h"
#include "sensor_settings.h"
#include "sensors.h"

namespace S = SensorSettings;

enum class LiveStream { None, Moisture, Ph, Npk, Temp, All };

static LiveStream activeStream = LiveStream::None;
static uint32_t lastStreamAt = 0;

void printHelp() {
  Serial.println("Live sensor tests: moisture, ph, npk, temp, all  (type q or stop to end)");
  Serial.println("NPK baud scanner:  npk-scan");
  Serial.println("Snapshots & logs:  read, scan SAMPLE|LOCATION, status, rtc-set YYYY-MM-DDTHH:MM:SSZ");
  Serial.println("Maintenance:       ph-offset [DEVICE_ID OFFSET], wifi-status");
}

static void printLiveMoisture() {
  if (!S::moistureEnabled) {
    Serial.println("Moisture: disabled in sensor_settings.h");
    return;
  }
  float mv = moistureInputMillivolts();
  if (!validAdcMillivolts(mv)) {
    Serial.println("Moisture: INVALID (check wiring/power)");
    return;
  }
  if (hasMoistureCalibration()) {
    float pct = computeMoisturePercent(mv, activeMoistureDryMv(), activeMoistureWetMv());
    if (isfinite(pct)) Serial.printf("Moisture: %.1f %% (%.1f mV)\n", pct, mv);
    else Serial.printf("Moisture: OUT OF RANGE (%.1f mV)\n", mv);
  } else {
    Serial.printf("Moisture: uncalibrated (%.1f mV) -- calibrate at http://192.168.4.1\n", mv);
  }
}

static void printLivePh() {
  if (!S::phEnabled) {
    Serial.println("pH: disabled in sensor_settings.h");
    return;
  }
  float mv = phInputMillivolts();
  if (!validAdcMillivolts(mv)) {
    Serial.println("pH: INVALID (check wiring/power)");
    return;
  }
  const char* floorHint = (mv <= 160.0f) ? " [~0V floor: check power/divider]" : "";
  if (hasPhCalibration()) {
    float rawPh = computePhFromMillivolts(mv, activePhCalibration());
    float finalPh = (isfinite(rawPh) && phCorrectionReady()) ? correctedPh(rawPh, phOffset()) : NAN;
    if (isfinite(finalPh)) Serial.printf("pH: %.2f (%.1f mV)%s\n", finalPh, mv, floorHint);
    else Serial.printf("pH: OUT OF RANGE (%.1f mV)%s\n", mv, floorHint);
  } else {
    Serial.printf("pH: uncalibrated (%.1f mV)%s -- calibrate at http://192.168.4.1\n", mv, floorHint);
  }
}

static void printLiveNpk() {
  if (!S::npkEnabled) {
    Serial.println("NPK: disabled in sensor_settings.h");
    return;
  }
  SensorReading r;
  readNpk(r);
  if (r.nitrogenRaw >= 0) {
    Serial.printf("NPK: N=%ld mg/kg | P=%ld mg/kg | K=%ld mg/kg\n",
                  static_cast<long>(r.nitrogenRaw),
                  static_cast<long>(r.phosphorusRaw),
                  static_cast<long>(r.potassiumRaw));
  } else {
    Serial.printf("NPK: %s | raw=%s\n", npkState(), npkLastHex().c_str());
  }
}

static void printLiveTemp() {
  if (!S::temperatureEnabled) {
    Serial.println("Temp: disabled in sensor_settings.h");
    return;
  }
  float t = readTemperatureC();
  if (isfinite(t)) Serial.printf("Temp: %.2f C\n", t);
  else Serial.println("Temp: error (check DS18B20 wiring/pull-up)");
}

static void startStream(LiveStream mode, const char* label) {
  activeStream = mode;
  lastStreamAt = 0;
  Serial.printf("Live %s test started. Type q or stop to end.\n", label);
}

static void execute(String line) {
  line.trim();
  String cmd = line;
  cmd.toLowerCase();

  if (handleReaderWifiCommand(line)) return;
  if (cmd == "help") {
    printHelp();
  } else if (cmd == "moisture" || cmd == "moisture-live") {
    startStream(LiveStream::Moisture, "Moisture");
  } else if (cmd == "ph") {
    startStream(LiveStream::Ph, "pH");
  } else if (cmd == "npk") {
    startStream(LiveStream::Npk, "NPK");
  } else if (cmd == "temp" || cmd == "temperature") {
    startStream(LiveStream::Temp, "Temperature");
  } else if (cmd == "all") {
    startStream(LiveStream::All, "All Sensors");
  } else if (cmd == "npk-scan") {
    activeStream = LiveStream::None;
    Serial.println("Scanning NPK (9600 / 4800 / 2400 baud, regs 0x001E & 0x0003)...");
    Serial.print(scanNpkProbe());
  } else if (cmd == "q" || cmd == "stop") {
    if (activeStream != LiveStream::None) {
      activeStream = LiveStream::None;
      Serial.println("Live test stopped.");
    }
  } else if (cmd == "status") {
    printPhOffset();
    const String time = acquisitionTime();
    Serial.printf("Clock: %s | SD mount: %s\n", time.isEmpty() ? "unknown" : time.c_str(), beginLog() ? "ready" : "unavailable");
    Serial.printf("Calibration: moisture=%s | ph=%s\n",
                  hasMoistureCalibration() ? "calibrated" : "uncalibrated",
                  hasPhCalibration() ? "calibrated" : "uncalibrated");
  } else if (line == "ph-offset" || line.startsWith("ph-offset ")) {
    handlePhOffsetCommand(line);
  } else if (line.startsWith("rtc-set ")) {
    Serial.println(setClock(line.substring(8)) ? "RTC set to UTC." : "RTC set failed. Check date, UTC format and wiring.");
  } else if (cmd == "read") {
    ScanRecord preview;
    preview.acquiredAt = acquisitionTime();
    preview.reading = readSensors();
    Serial.print(recordCsv(preview));
  } else if (line.startsWith("scan ")) {
    String metadata = line.substring(5);
    int separator = metadata.indexOf('|');
    String sample = separator < 0 ? metadata : metadata.substring(0, separator);
    String location = separator < 0 ? "" : metadata.substring(separator + 1);
    sample.trim();
    location.trim();
    if (!validLabel(sample) || (!location.isEmpty() && !validLabel(location))) {
      Serial.println("Use scan SAMPLE|LOCATION. Labels start with a letter or digit and use up to 120 printable ASCII bytes.");
    } else captureScan(sample, location);
  } else if (!line.isEmpty()) {
    Serial.println("Unknown command. Type help.");
  }
}

void pollMoistureStream() {
  if (activeStream == LiveStream::None) return;
  const uint32_t intervalMs = (activeStream == LiveStream::Moisture || activeStream == LiveStream::Ph) ? 500 : 1000;
  if (lastStreamAt != 0 && millis() - lastStreamAt < intervalMs) return;
  lastStreamAt = millis();

  switch (activeStream) {
    case LiveStream::Moisture: printLiveMoisture(); break;
    case LiveStream::Ph: printLivePh(); break;
    case LiveStream::Npk: printLiveNpk(); break;
    case LiveStream::Temp: printLiveTemp(); break;
    case LiveStream::All:
      printLiveMoisture();
      printLivePh();
      if (S::temperatureEnabled) printLiveTemp();
      printLiveNpk();
      Serial.println("---");
      break;
    case LiveStream::None: break;
  }
}

void handleSerial() {
  static String line;
  static bool overflow = false;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      if (!overflow) execute(line);
      else Serial.println("Command too long. Nothing executed.");
      line = "";
      overflow = false;
    } else if (line.length() < 300 && !overflow) line += c;
    else overflow = true;
  }
}
