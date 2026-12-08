#include "temp_web_monitor.h"

#if TEMP_WEB_MONITOR_ENABLED

#include <Arduino.h>
#include <WebServer.h>
#include <WiFi.h>
#include "npk.h"
#include "sensor_settings.h"
#include "sensors.h"

static WebServer server(80);

static const char* kSsid = "SoilSense-Test";
static const char* kPass = "12345678";

static String jsonNum(float v) {
  if (!isfinite(v)) return "null";
  char buf[24];
  snprintf(buf, sizeof(buf), "%.2f", v);
  return String(buf);
}

static String jsonEscape(const String& in) {
  String out;
  out.reserve(in.length() + 8);
  for (size_t i = 0; i < in.length(); ++i) {
    char c = in[i];
    if (c == '\\') out += "\\\\";
    else if (c == '"') out += "\\\"";
    else if (c == '\n') out += "\\n";
    else if (c == '\r') out += "\\r";
    else out += c;
  }
  return out;
}

static const char kHtml[] PROGMEM = R"HTML(<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoilSense Live Monitor</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 16px; }
  h1 { font-size: 1.25rem; margin: 0 0 12px; color: #38bdf8; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; align-items: center; }
  button { background: #2563eb; color: #fff; border: 0; border-radius: 8px; padding: 10px 14px; font-size: 0.95rem; cursor: pointer; }
  button.sec { background: #334155; }
  button.warn { background: #b45309; }
  button:disabled { opacity: 0.5; cursor: default; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 14px; }
  .label { font-size: 0.8rem; color: #94a3b8; text-transform: uppercase; letter-spacing: .05em; }
  .val { font-size: 1.6rem; font-weight: 700; margin: 6px 0; }
  .sub { font-size: 0.85rem; color: #cbd5e1; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #334155; margin-top: 6px; }
  .ok { background: #166534; color: #bbf7d0; }
  .err { background: #991b1b; color: #fecaca; }
  pre { background: #020617; border: 1px solid #334155; border-radius: 10px; padding: 12px; overflow-x: auto; font-size: 0.85rem; white-space: pre-wrap; }
  #ts { font-size: 0.85rem; color: #94a3b8; }
</style>
</head>
<body>
<h1>SoilSense Temporary Live Monitor (192.168.4.1)</h1>
<div class="bar">
  <button id="btnRead" onclick="doRead()">Read Now</button>
  <button id="btnAuto" class="sec" onclick="toggleAuto()">Auto: OFF</button>
  <button id="btnScan" class="warn" onclick="doScan()">Scan NPK (4800 / 9600 / 2400)</button>
  <span id="ts">Idle</span>
</div>
<div class="grid">
  <div class="card">
    <div class="label">Moisture (GPIO35)</div>
    <div class="val" id="mMv">--</div>
    <div class="sub" id="mPct">Calibrated: --</div>
    <div class="badge" id="mSt">--</div>
  </div>
  <div class="card">
    <div class="label">pH (GPIO34)</div>
    <div class="val" id="pMv">--</div>
    <div class="sub" id="pVal">Calibrated: --</div>
    <div class="badge" id="pSt">--</div>
  </div>
  <div class="card">
    <div class="label">Temperature (GPIO4)</div>
    <div class="val" id="tVal">--</div>
    <div class="sub">DS18B20</div>
    <div class="badge" id="tSt">--</div>
  </div>
  <div class="card">
    <div class="label">NPK RS485 (RX26 / TX27)</div>
    <div class="val" id="npkVal">N --  P --  K --</div>
    <div class="sub" id="npkHex">Raw bytes: --</div>
    <div class="badge" id="nSt">--</div>
  </div>
</div>
<h3>NPK Baud / Register Scan Log</h3>
<pre id="scanOut">Click "Scan NPK" to test 4800, 9600, and 2400 baud across registers 0x0003, 0x001E, and 0x0000.</pre>
<script>
let timer = null;
function setBadge(id, st) {
  const el = document.getElementById(id);
  el.textContent = st;
  el.className = 'badge ' + ((st === 'ok' || st === 'raw') ? 'ok' : ((st === 'error' || st === 'timeout') ? 'err' : ''));
}
async function doRead() {
  document.getElementById('ts').textContent = 'Reading...';
  try {
    const r = await fetch('/api/read');
    const d = await r.json();
    document.getElementById('mMv').textContent = d.moisture_mv !== null ? d.moisture_mv.toFixed(1) + ' mV' : 'disabled';
    document.getElementById('mPct').textContent = 'Calibrated: ' + (d.moisture_pct !== null ? d.moisture_pct.toFixed(1) + ' %' : 'uncalibrated');
    setBadge('mSt', d.moisture_state);
    document.getElementById('pMv').textContent = d.ph_mv !== null ? d.ph_mv.toFixed(1) + ' mV' : 'disabled';
    document.getElementById('pVal').textContent = 'Calibrated: ' + (d.ph !== null ? d.ph.toFixed(2) : 'uncalibrated');
    setBadge('pSt', d.ph_state);
    document.getElementById('tVal').textContent = d.temp_c !== null ? d.temp_c.toFixed(2) + ' C' : '--';
    setBadge('tSt', d.temp_state);
    document.getElementById('npkVal').textContent =
      (d.n >= 0 ? 'N ' + d.n + '  P ' + d.p + '  K ' + d.k : 'N --  P --  K --');
    document.getElementById('npkHex').textContent = 'Raw bytes: ' + d.npk_hex;
    setBadge('nSt', d.npk_state);
    document.getElementById('ts').textContent = 'Updated ' + new Date().toLocaleTimeString();
  } catch (e) {
    document.getElementById('ts').textContent = 'Error: ' + e;
  }
}
function toggleAuto() {
  const btn = document.getElementById('btnAuto');
  if (timer) {
    clearInterval(timer); timer = null;
    btn.textContent = 'Auto: OFF'; btn.className = 'sec';
  } else {
    doRead();
    timer = setInterval(doRead, 2000);
    btn.textContent = 'Auto: ON (2s)'; btn.className = '';
  }
}
async function doScan() {
  const out = document.getElementById('scanOut');
  const btn = document.getElementById('btnScan');
  btn.disabled = true;
  out.textContent = 'Scanning 4800 / 9600 / 2400 baud... watch D5 and D4 LEDs on the red board...';
  try {
    const r = await fetch('/api/npk-scan');
    out.textContent = await r.text();
  } catch (e) {
    out.textContent = 'Scan error: ' + e;
  } finally {
    btn.disabled = false;
  }
}
doRead();
</script>
</body>
</html>)HTML";

static void handleRoot() {
  server.send_P(200, "text/html", kHtml);
}

static void handleRead() {
  SensorReading r = readSensors();
  float mMv = moistureInputMillivolts();
  float pMv = phInputMillivolts();
  String json = "{";
  json += "\"moisture_mv\":" + jsonNum(mMv) + ",";
  json += "\"moisture_pct\":" + jsonNum(r.moisture) + ",";
  json += "\"moisture_state\":\"" + jsonEscape(moistureState()) + "\",";
  json += "\"ph_mv\":" + jsonNum(pMv) + ",";
  json += "\"ph\":" + jsonNum(r.ph) + ",";
  json += "\"ph_state\":\"" + jsonEscape(phState()) + "\",";
  json += "\"temp_c\":" + jsonNum(r.temperature) + ",";
  json += "\"temp_state\":\"" + jsonEscape(temperatureState()) + "\",";
  json += "\"n\":" + String(r.nitrogenRaw) + ",";
  json += "\"p\":" + String(r.phosphorusRaw) + ",";
  json += "\"k\":" + String(r.potassiumRaw) + ",";
  json += "\"npk_state\":\"" + jsonEscape(npkState()) + "\",";
  json += "\"npk_hex\":\"" + jsonEscape(npkLastHex()) + "\"";
  json += "}";
  server.send(200, "application/json", json);
}

static void handleNpkScan() {
  String report = scanNpkProbe();
  server.send(200, "text/plain", report);
}

void beginTempWebMonitor() {
  WiFi.mode(WIFI_AP);
  WiFi.softAP(kSsid, kPass);
  server.on("/", HTTP_GET, handleRoot);
  server.on("/api/read", HTTP_GET, handleRead);
  server.on("/api/npk-scan", HTTP_GET, handleNpkScan);
  server.begin();
  Serial.printf("Temp Web Monitor AP: SSID=%s PASS=%s URL=http://%s\n",
                kSsid, kPass, WiFi.softAPIP().toString().c_str());
}

void pollTempWebMonitor() {
  server.handleClient();
}

#else

void beginTempWebMonitor() {}
void pollTempWebMonitor() {}

#endif
