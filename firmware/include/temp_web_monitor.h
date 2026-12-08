#pragma once

// Set to 0 when finished testing to restore normal Wi-Fi behavior.
#define TEMP_WEB_MONITOR_ENABLED 1

void beginTempWebMonitor();
void pollTempWebMonitor();
