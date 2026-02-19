"""
ESP32 WiFi Configuration AP - boot.py
Sets up the ESP32 as an Access Point for WiFi credential entry
"""

import network
import time

# Configuration
AP_SSID = "SC696-Setup"
AP_PASSWORD = "setup1234"
AP_CHANNEL = 6

def setup_ap():
    """Initialize ESP32 as Access Point"""
    print("[BOOT] Initializing WiFi AP...")
    
    # Create AP interface
    ap = network.WLAN(network.AP_IF)
    ap.active(False)
    time.sleep(0.5)
    
    # Configure AP
    ap.config(essid=AP_SSID, password=AP_PASSWORD, channel=AP_CHANNEL)
    ap.active(True)
    
    # Wait for AP to be ready
    max_wait = 10
    while max_wait > 0:
        if ap.active():
            print(f"[BOOT] AP Active: {AP_SSID}")
            print(f"[BOOT] AP IP: {ap.ifconfig()[0]}")
            break
        max_wait -= 1
        time.sleep(1)
    
    if not ap.active():
        print("[BOOT] ERROR: Failed to activate AP")
    
    return ap

def disable_sta():
    """Disable Station mode"""
    sta = network.WLAN(network.STA_IF)
    sta.active(False)
    print("[BOOT] Station mode disabled")

# Initialize on boot
print("[BOOT] Starting ESP32 WiFi Configuration Service")
disable_sta()
setup_ap()
print("[BOOT] Boot complete - Ready for configuration")
