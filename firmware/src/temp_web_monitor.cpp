#include "temp_web_monitor.h"

#if TEMP_WEB_MONITOR_ENABLED

#include <Arduino.h>
#include <WebServer.h>
#include <WiFi.h>
#include "npk.h"
#include "sensor_calibration.h"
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

static bool parseFiniteArg(const String& name, float& out) {
  if (!server.hasArg(name)) return false;
  String raw = server.arg(name);
  raw.trim();
  if (raw.isEmpty()) return false;
  char* end = nullptr;
  out = strtof(raw.c_str(), &end);
  return end != raw.c_str() && *end == '\0' && isfinite(out);
}

static const char kHtml[] PROGMEM = R"HTML(<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SoilSense Live Monitor &amp; Calibration</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 16px; max-width: 980px; }
  h1 { font-size: 1.25rem; margin: 0 0 12px; color: #38bdf8; }
  h2 { font-size: 1.05rem; margin: 20px 0 10px; color: #7dd3fc; }
  h3 { font-size: 0.95rem; margin: 0 0 8px; color: #e2e8f0; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; align-items: center; }
  button { background: #2563eb; color: #fff; border: 0; border-radius: 8px; padding: 9px 13px; font-size: 0.9rem; cursor: pointer; }
  button.sec { background: #334155; }
  button.okbtn { background: #15803d; }
  button.warn { background: #b45309; }
  button.danger { background: #991b1b; }
  button.chip { padding: 4px 9px; font-size: 0.8rem; background: #334155; }
  button:disabled { opacity: 0.5; cursor: default; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }
  .grid2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 12px; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 14px; }
  .label { font-size: 0.78rem; color: #94a3b8; text-transform: uppercase; letter-spacing: .05em; }
  .val { font-size: 1.65rem; font-weight: 700; margin: 6px 0; }
  .sub { font-size: 0.85rem; color: #cbd5e1; }
  .hint { font-size: 0.8rem; color: #94a3b8; margin: 4px 0 10px; line-height: 1.35; }
  .row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 8px 0; }
  input { background: #0f172a; color: #f8fafc; border: 1px solid #475569; border-radius: 6px; padding: 7px 9px; width: 92px; font-size: 0.9rem; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.75rem; background: #334155; margin-top: 6px; }
  .ok { background: #166534; color: #bbf7d0; }
  .err { background: #991b1b; color: #fecaca; }
  .msg { font-size: 0.83rem; margin-top: 8px; min-height: 1.1em; color: #93c5fd; }
  .msg.errtxt { color: #fca5a5; }
  .msg.oktxt { color: #86efac; }
  pre { background: #020617; border: 1px solid #334155; border-radius: 10px; padding: 12px; overflow-x: auto; font-size: 0.82rem; white-space: pre-wrap; }
  #ts { font-size: 0.85rem; color: #94a3b8; }
</style>
</head>
<body>
<h1>SoilSense Live Monitor &amp; Calibration (192.168.4.1)</h1>
<div class="bar">
  <button id="btnRead" onclick="doRead()">Read Now</button>
  <button id="btnAuto" class="sec" onclick="toggleAuto()">Auto: OFF</button>
  <button id="btnScan" class="warn" onclick="doScan()">Scan NPK (9600 / 4800 / 2400)</button>
  <span id="ts">Idle</span>
</div>

<div class="grid">
  <div class="card">
    <div class="label">Moisture (GPIO35)</div>
    <div class="val" id="mMain">--</div>
    <div class="sub" id="mSub">Raw: --</div>
    <div class="badge" id="mSt">--</div>
  </div>
  <div class="card">
    <div class="label">pH (GPIO34)</div>
    <div class="val" id="pMain">--</div>
    <div class="sub" id="pSub">Raw: --</div>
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

<h2>2-Point Guided Calibration (Saved Permanently on ESP32)</h2>
<div class="grid2">
  <div class="card">
    <h3>Moisture Calibration (SEN0308)</h3>
    <div class="hint">1) Wipe probe completely dry, wait ~15s, click <b>Capture Dry</b>.<br>2) Dip probe in water up to the white warning line, wait ~15s, click <b>Capture Wet</b>.<br>3) Click <b>Save Moisture</b>.</div>
    <div class="row">
      <label class="sub">Dry (0%) mV:</label>
      <input id="inDry" type="number" step="0.1" placeholder="e.g. 2320">
      <button class="sec" onclick="capMoisture('inDry', 'mMsg')">Capture Dry</button>
    </div>
    <div class="row">
      <label class="sub">Wet (100%) mV:</label>
      <input id="inWet" type="number" step="0.1" placeholder="e.g. 1050">
      <button class="sec" onclick="capMoisture('inWet', 'mMsg')">Capture Wet</button>
    </div>
    <div class="row">
      <button class="okbtn" onclick="saveMoisture()">Save Moisture</button>
      <button class="danger" onclick="clearMoisture()">Reset</button>
    </div>
    <div class="msg" id="mMsg"></div>
  </div>

  <div class="card">
    <h3>pH Calibration (SEN0161 + Divider)</h3>
    <div class="hint">1) Rinse tip in distilled water, dip in Buffer A (e.g. 6.86 or 7.00), wait 30-60s, click <b>Capture A</b>.<br>2) Rinse, dip in Buffer B (e.g. 4.00), wait 30-60s, click <b>Capture B</b>.<br>3) Click <b>Save pH</b>.</div>
    <div class="row">
      <label class="sub">Buf A pH:</label>
      <input id="inPhValA" type="number" step="0.01" value="6.86">
      <button class="chip" onclick="setVal('inPhValA', 6.86)">6.86</button>
      <button class="chip" onclick="setVal('inPhValA', 7.00)">7.00</button>
    </div>
    <div class="row">
      <label class="sub">Buf A mV:</label>
      <input id="inPhMvA" type="number" step="0.1" placeholder="measured mV">
      <button class="sec" onclick="capPh('inPhMvA', 'pMsg')">Capture A</button>
    </div>
    <div class="row">
      <label class="sub">Buf B pH:</label>
      <input id="inPhValB" type="number" step="0.01" value="4.00">
      <button class="chip" onclick="setVal('inPhValB', 4.00)">4.00</button>
      <button class="chip" onclick="setVal('inPhValB', 4.01)">4.01</button>
      <button class="chip" onclick="setVal('inPhValB', 9.18)">9.18</button>
    </div>
    <div class="row">
      <label class="sub">Buf B mV:</label>
      <input id="inPhMvB" type="number" step="0.1" placeholder="measured mV">
      <button class="sec" onclick="capPh('inPhMvB', 'pMsg')">Capture B</button>
    </div>
    <div class="row">
      <button class="okbtn" onclick="savePh()">Save pH</button>
      <button class="danger" onclick="clearPh()">Reset</button>
    </div>
    <div class="msg" id="pMsg"></div>
  </div>
</div>

<h2>Saved Calibration Snippet (for sensor_settings.h &amp; Thesis Log)</h2>
<pre id="calSnippet">Not calibrated yet.</pre>

<h2>NPK Baud / Register Scan Log</h2>
<pre id="scanOut">Click "Scan NPK" to test 9600, 4800, and 2400 baud across registers 0x001E and 0x0003 (len=1).</pre>

<script>
let timer = null;
function setVal(id, v) { document.getElementById(id).value = v.toFixed(2); }
function setMsg(id, text, cls) {
  const el = document.getElementById(id);
  el.textContent = text;
  el.className = 'msg ' + (cls || '');
}
function setBadge(id, st) {
  const el = document.getElementById(id);
  el.textContent = st;
  el.className = 'badge ' + ((st === 'ok' || st === 'raw') ? 'ok' : ((st === 'error' || st === 'timeout') ? 'err' : ''));
}
function renderCalSnippet(c) {
  const fmt = (v, d) => (v !== null && v !== undefined) ? Number(v).toFixed(d) + 'f' : 'NAN';
  document.getElementById('calSnippet').textContent =
    'constexpr float phMillivoltsA = ' + fmt(c.ph_mv_a, 1) + ';\n' +
    'constexpr float phValueA = ' + fmt(c.ph_val_a, 2) + ';\n' +
    'constexpr float phMillivoltsB = ' + fmt(c.ph_mv_b, 1) + ';\n' +
    'constexpr float phValueB = ' + fmt(c.ph_val_b, 2) + ';\n' +
    'constexpr float moistureDryMillivolts = ' + fmt(c.m_dry_mv, 1) + ';\n' +
    'constexpr float moistureWetMillivolts = ' + fmt(c.m_wet_mv, 1) + ';';
}
function fillInputsIfEmpty(c) {
  if (c.m_dry_mv !== null && !document.getElementById('inDry').value) document.getElementById('inDry').value = Number(c.m_dry_mv).toFixed(1);
  if (c.m_wet_mv !== null && !document.getElementById('inWet').value) document.getElementById('inWet').value = Number(c.m_wet_mv).toFixed(1);
  if (c.ph_mv_a !== null && !document.getElementById('inPhMvA').value) document.getElementById('inPhMvA').value = Number(c.ph_mv_a).toFixed(1);
  if (c.ph_val_a !== null && c.ph_mv_a !== null) document.getElementById('inPhValA').value = Number(c.ph_val_a).toFixed(2);
  if (c.ph_mv_b !== null && !document.getElementById('inPhMvB').value) document.getElementById('inPhMvB').value = Number(c.ph_mv_b).toFixed(1);
  if (c.ph_val_b !== null && c.ph_mv_b !== null) document.getElementById('inPhValB').value = Number(c.ph_val_b).toFixed(2);
}
async function doRead() {
  document.getElementById('ts').textContent = 'Reading...';
  try {
    const r = await fetch('/api/read');
    const d = await r.json();
    if (d.moisture_pct !== null) {
      document.getElementById('mMain').textContent = d.moisture_pct.toFixed(1) + ' %';
      document.getElementById('mSub').textContent = 'Raw: ' + (d.moisture_mv !== null ? d.moisture_mv.toFixed(1) + ' mV' : '--');
    } else {
      document.getElementById('mMain').textContent = d.moisture_mv !== null ? d.moisture_mv.toFixed(1) + ' mV' : 'disabled';
      document.getElementById('mSub').textContent = 'Uncalibrated (capture Dry & Wet below)';
    }
    setBadge('mSt', d.moisture_state);

    if (d.ph !== null) {
      document.getElementById('pMain').textContent = 'pH ' + d.ph.toFixed(2);
      document.getElementById('pSub').textContent = 'Raw: ' + (d.ph_mv !== null ? d.ph_mv.toFixed(1) + ' mV' : '--');
    } else {
      document.getElementById('pMain').textContent = d.ph_mv !== null ? d.ph_mv.toFixed(1) + ' mV' : 'disabled';
      document.getElementById('pSub').textContent = 'Uncalibrated (capture Buffer A & B below)';
    }
    setBadge('pSt', d.ph_state);

    document.getElementById('tVal').textContent = d.temp_c !== null ? d.temp_c.toFixed(2) + ' C' : '--';
    setBadge('tSt', d.temp_state);

    document.getElementById('npkVal').textContent =
      (d.n >= 0 ? 'N ' + d.n + '  P ' + d.p + '  K ' + d.k : 'N --  P --  K --');
    document.getElementById('npkHex').textContent = 'Raw bytes: ' + d.npk_hex;
    setBadge('nSt', d.npk_state);

    if (d.cal) {
      renderCalSnippet(d.cal);
      fillInputsIfEmpty(d.cal);
    }
    document.getElementById('ts').textContent = 'Updated ' + new Date().toLocaleTimeString();
  } catch (e) {
    document.getElementById('ts').textContent = 'Error: ' + e;
  }
}
async function capMoisture(inputId, msgId) {
  setMsg(msgId, 'Averaging 32 moisture samples...');
  try {
    const r = await fetch('/api/sample?sensor=moisture');
    const d = await r.json();
    if (!d.ok) { setMsg(msgId, d.error || 'Sample failed', 'errtxt'); return; }
    document.getElementById(inputId).value = d.mv.toFixed(1);
    setMsg(msgId, 'Captured ' + d.mv.toFixed(1) + ' mV. Click Save Moisture when both points are ready.', 'oktxt');
  } catch (e) { setMsg(msgId, 'Error: ' + e, 'errtxt'); }
}
async function capPh(inputId, msgId) {
  setMsg(msgId, 'Averaging 32 pH samples...');
  try {
    const r = await fetch('/api/sample?sensor=ph');
    const d = await r.json();
    if (!d.ok) { setMsg(msgId, d.error || 'Sample failed', 'errtxt'); return; }
    document.getElementById(inputId).value = d.mv.toFixed(1);
    setMsg(msgId, 'Captured ' + d.mv.toFixed(1) + ' mV. Click Save pH when both buffers are ready.', 'oktxt');
  } catch (e) { setMsg(msgId, 'Error: ' + e, 'errtxt'); }
}
async function saveMoisture() {
  const dry = document.getElementById('inDry').value;
  const wet = document.getElementById('inWet').value;
  setMsg('mMsg', 'Saving...');
  try {
    const r = await fetch('/api/cal/moisture?dry=' + encodeURIComponent(dry) + '&wet=' + encodeURIComponent(wet));
    const d = await r.json();
    if (!d.ok) { setMsg('mMsg', d.error || 'Save failed', 'errtxt'); return; }
    setMsg('mMsg', 'Saved to ESP32 flash! Live % is active.', 'oktxt');
    doRead();
  } catch (e) { setMsg('mMsg', 'Error: ' + e, 'errtxt'); }
}
async function clearMoisture() {
  await fetch('/api/cal/moisture/clear');
  document.getElementById('inDry').value = '';
  document.getElementById('inWet').value = '';
  setMsg('mMsg', 'Moisture calibration cleared.');
  doRead();
}
async function savePh() {
  const mvA = document.getElementById('inPhMvA').value;
  const valA = document.getElementById('inPhValA').value;
  const mvB = document.getElementById('inPhMvB').value;
  const valB = document.getElementById('inPhValB').value;
  setMsg('pMsg', 'Saving...');
  try {
    const q = 'mvA=' + encodeURIComponent(mvA) + '&valA=' + encodeURIComponent(valA) +
              '&mvB=' + encodeURIComponent(mvB) + '&valB=' + encodeURIComponent(valB);
    const r = await fetch('/api/cal/ph?' + q);
    const d = await r.json();
    if (!d.ok) { setMsg('pMsg', d.error || 'Save failed', 'errtxt'); return; }
    setMsg('pMsg', 'Saved to ESP32 flash! Live pH is active.', 'oktxt');
    doRead();
  } catch (e) { setMsg('pMsg', 'Error: ' + e, 'errtxt'); }
}
async function clearPh() {
  await fetch('/api/cal/ph/clear');
  document.getElementById('inPhMvA').value = '';
  document.getElementById('inPhMvB').value = '';
  setMsg('pMsg', 'pH calibration cleared.');
  doRead();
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
  out.textContent = 'Scanning 9600 / 4800 / 2400 baud...';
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
  TwoPointCalibration phCal = activePhCalibration();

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
  json += "\"npk_hex\":\"" + jsonEscape(npkLastHex()) + "\",";
  json += "\"cal\":{";
  json += "\"m_dry_mv\":" + jsonNum(activeMoistureDryMv()) + ",";
  json += "\"m_wet_mv\":" + jsonNum(activeMoistureWetMv()) + ",";
  json += "\"ph_mv_a\":" + jsonNum(phCal.mvA) + ",";
  json += "\"ph_val_a\":" + jsonNum(phCal.valA) + ",";
  json += "\"ph_mv_b\":" + jsonNum(phCal.mvB) + ",";
  json += "\"ph_val_b\":" + jsonNum(phCal.valB);
  json += "}}";
  server.send(200, "application/json", json);
}

static void handleSample() {
  String sensor = server.arg("sensor");
  float mv = NAN;
  if (sensor == "moisture") mv = captureMoistureMillivolts();
  else if (sensor == "ph") mv = capturePhMillivolts();
  else {
    server.send(400, "application/json", "{\"ok\":false,\"error\":\"Unknown sensor\"}");
    return;
  }
  if (!validAdcMillivolts(mv)) {
    server.send(400, "application/json",
                "{\"ok\":false,\"error\":\"Signal out of valid 50-3050 mV range (check sensor power/wiring)\"}");
    return;
  }
  server.send(200, "application/json", "{\"ok\":true,\"mv\":" + jsonNum(mv) + "}");
}

static void handleSaveMoisture() {
  float dry = NAN, wet = NAN;
  if (!parseFiniteArg("dry", dry) || !parseFiniteArg("wet", wet)) {
    server.send(400, "application/json", "{\"ok\":false,\"error\":\"Enter both Dry mV and Wet mV first\"}");
    return;
  }
  if (!validMoistureCalibration(dry, wet)) {
    server.send(400, "application/json",
                "{\"ok\":false,\"error\":\"Dry and Wet mV must be 50-3050 mV and at least 50 mV apart\"}");
    return;
  }
  if (!saveMoistureCalibration(dry, wet)) {
    server.send(500, "application/json", "{\"ok\":false,\"error\":\"Failed to write NVS flash\"}");
    return;
  }
  server.send(200, "application/json", "{\"ok\":true}");
}

static void handleClearMoisture() {
  clearMoistureCalibration();
  server.send(200, "application/json", "{\"ok\":true}");
}

static void handleSavePh() {
  TwoPointCalibration cal;
  if (!parseFiniteArg("mvA", cal.mvA) || !parseFiniteArg("valA", cal.valA)
      || !parseFiniteArg("mvB", cal.mvB) || !parseFiniteArg("valB", cal.valB)) {
    server.send(400, "application/json", "{\"ok\":false,\"error\":\"Enter Buffer A & B pH and mV values first\"}");
    return;
  }
  if (!validPhCalibration(cal)) {
    server.send(400, "application/json",
                "{\"ok\":false,\"error\":\"Buffers must be 0-14 pH (>=0.5 apart) and 50-3050 mV (>=10 mV apart)\"}");
    return;
  }
  if (!savePhCalibration(cal)) {
    server.send(500, "application/json", "{\"ok\":false,\"error\":\"Failed to write NVS flash\"}");
    return;
  }
  server.send(200, "application/json", "{\"ok\":true}");
}

static void handleClearPh() {
  clearPhCalibration();
  server.send(200, "application/json", "{\"ok\":true}");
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
  server.on("/api/sample", HTTP_GET, handleSample);
  server.on("/api/cal/moisture", HTTP_GET, handleSaveMoisture);
  server.on("/api/cal/moisture/clear", HTTP_GET, handleClearMoisture);
  server.on("/api/cal/ph", HTTP_GET, handleSavePh);
  server.on("/api/cal/ph/clear", HTTP_GET, handleClearPh);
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
