# ESP32 WiFi Configuration Module

Backup WiFi configuration system for the SC696 device using an ESP32 connected via USB/UART.

## Overview

The ESP32 acts as a **fallback WiFi configuration provider**:
- Creates a captive portal Access Point (AP)
- Allows users to enter WiFi credentials via web form
- Sends credentials to the main SC696 device via UART

## Hardware Setup

### Connections
- **ESP32 UART2 TX** → **SC696 UART RX**
- **ESP32 UART2 RX** → **SC696 UART TX**
- **ESP32 GND** → **SC696 GND**

Pin Configuration in code:
- TX Pin: GPIO 17
- RX Pin: GPIO 16
- Baud Rate: 115200

### USB Connection
- Connect ESP32 to SC696 via USB cable for:
  - Power supply
  - UART communication (via USB-to-UART bridge on ESP32)

## Installation

### 1. Install MicroPython

Flash MicroPython firmware to ESP32:

```bash
# Download MicroPython firmware for ESP32
# https://micropython.org/download/ESP32_GENERIC/

# Using esptool.py
pip install esptool
esptool.py --chip esp32 --port /dev/ttyUSB0 erase_flash
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-20231025-v1.21.0.bin
```

### 2. Upload Code to ESP32

Using Thonny IDE or ampy:

```bash
# Using ampy
pip install adafruit-ampy
ampy -p /dev/ttyUSB0 put boot.py
ampy -p /dev/ttyUSB0 put main.py
```

## Operation

### Startup

1. ESP32 boots with `boot.py`:
   - Disables Station (STA) mode
   - Enables Access Point (AP) mode
   - Creates WiFi network: **SC696-Setup**

2. `main.py` starts:
   - Initializes UART communication
   - Starts HTTP server on 192.168.4.1:80

### User Interaction

1. Device connects to **SC696-Setup** WiFi network
2. Opens browser to `http://192.168.4.1`
3. Enters home WiFi SSID and password
4. Clicks "Connect Device"
5. Credentials are sent to SC696 via UART, ESP32 disconnects AP

## Configuration

Edit these values in `boot.py` and `main.py`:

```python
AP_SSID = "SC696-Setup"        # WiFi network name
AP_PASSWORD = "setup1234"      # WiFi password
AP_CHANNEL = 6                 # WiFi channel
UART_BAUD = 115200            # Serial baud rate
UART_TX_PIN = 17              # TX pin
UART_RX_PIN = 16              # RX pin
```

## API Endpoints

### Status
- `GET /` - WiFi configuration web interface
- `GET /api/status` - Get AP status

### Configuration
- `POST /api/configure` - Submit WiFi credentials
  ```json
  {
    "ssid": "MyNetwork",
    "password": "mypassword"
  }
  ```

## Communication Protocol (UART)

### Data Format
JSON messages sent via UART (newline-terminated):

```json
{
  "type": "wifi_config",
  "ssid": "MyNetwork",
  "password": "mypassword",
  "timestamp": 1708346400
}
```

### SC696 Implementation
The SC696 should listen on UART for these messages and:
1. Parse JSON payload
2. Extract SSID and password
3. Configure WiFi with nmcli
4. Send acknowledgment back (optional)

## Troubleshooting

### ESP32 doesn't start
- Check MicroPython firmware is properly flashed
- Verify UART pins are correct
- Check baud rate matches both devices

### Can't connect to SC696-Setup
- Ensure AP initialization completed (check UART output)
- Try channel hopping (change AP_CHANNEL)
- Verify ESP32 has proper power supply

### Credentials not reaching SC696
- Check UART connections
- Verify baud rate: 115200
- Monitor SC696 UART for incoming data
- Check JSON formatting

## Files

- `boot.py` - WiFi AP initialization
- `main.py` - HTTP server and credential handling
- `README.md` - This documentation

## Future Enhancements

- [ ] Network scanning (show available networks as dropdown)
- [ ] Signal strength display
- [ ] Credential encryption over UART
- [ ] Bi-directional communication (status updates)
- [ ] WebSocket for real-time feedback
- [ ] Deep sleep mode for power saving
