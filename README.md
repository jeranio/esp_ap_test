# SC696 Web Control System

Multi-device WiFi and network control system for SC696 device with ESP32 backup.

## Project Structure

```
sc668-web/
├── sc696-main-device/          # Main control server (SC696)
│   ├── app.py                  # Flask web server
│   ├── requirements.txt         # Python dependencies
│   ├── static/
│   │   ├── app.js              # Frontend JavaScript
│   │   └── style.css           # Dashboard styles
│   ├── templates/
│   │   └── index.html          # Web dashboard
│   └── README.md               # SC696 documentation
│
├── esp32-wifi-config/          # WiFi config AP (ESP32)
│   ├── boot.py                 # WiFi AP initialization
│   ├── main.py                 # HTTP server & UART comm
│   └── README.md               # ESP32 documentation
│
└── README.md                   # This file
```

## Modules

### 1. SC696 Main Device Server
- **Purpose**: Main control server running on SC696 ARM64 device
- **Technology**: Python Flask
- **Features**:
  - Responsive web dashboard
  - WiFi status monitoring
  - WiFi on/off control
  - Network management (add/remove)
  - REST API for external control
- **Port**: 5000
- **See**: [sc696-main-device/README.md](sc696-main-device/README.md)

### 2. ESP32 WiFi Configuration
- **Purpose**: Backup credential entry system via captive portal
- **Technology**: MicroPython
- **Features**:
  - Access Point (AP) mode
  - Web-based credential entry
  - UART communication with SC696
  - JSON credential transmission
- **Network**: SC696-Setup (192.168.4.1)
- **See**: [esp32-wifi-config/README.md](esp32-wifi-config/README.md)

## System Architecture

```
User Device (Phone/Laptop)
    ↓
    ├─→ WiFi: SC696-Setup (ESP32 AP)
    │   └→ HTTP: 192.168.4.1 (credential entry)
    │       └→ UART: WiFi credentials → SC696
    │
    └─→ WiFi: Home Network (via SC696)
        └→ HTTP: Device IP:5000 (main control)
            └→ nmcli: WiFi management
```

## Quick Start

### SC696 Device Setup

```bash
cd sc696-main-device
pip install -r requirements.txt
python app.py
```

Access at: `http://<device-ip>:5000`

### ESP32 Setup

```bash
# Flash MicroPython
esptool.py --chip esp32 --port /dev/ttyUSB0 write_flash -z 0x1000 esp32-v1.21.0.bin

# Upload code
ampy -p /dev/ttyUSB0 put boot.py
ampy -p /dev/ttyUSB0 put main.py

# ESP32 will start automatically
```

## Hardware Requirements

### SC696 Device
- ARM64 processor
- Linux 5.15 kernel
- Network interface (WiFi)
- Network Manager (nmcli)

### ESP32 Device
- ESP32 microcontroller
- USB-to-UART bridge
- WiFi capability
- MicroPython firmware

### Connections
- SC696 ↔ ESP32 via UART (USB port)
- SC696 ↔ Internet via WiFi (configured)

## Usage Workflow

### Initial Setup
1. Power on SC696 and ESP32
2. Connect device (phone/laptop) to "SC696-Setup" WiFi
3. Open browser → `192.168.4.1`
4. Enter home WiFi credentials
5. Credentials sent to SC696 via ESP32

### Main Control
1. Connect to configured WiFi (same as SC696)
2. Access `http://<sc696-ip>:5000`
3. Use web dashboard to:
   - Monitor WiFi status
   - Add/remove networks
   - Toggle WiFi on/off

## API Reference

### SC696 REST API

```
GET  /api/status                   - Get WiFi status & networks
GET  /api/health                   - Health check
POST /api/wifi/toggle              - Toggle WiFi on/off
POST /api/network/add              - Add WiFi network
POST /api/network/remove           - Remove network
```

### ESP32 REST API

```
GET  /                             - Configuration portal
GET  /api/status                   - Get AP status
POST /api/configure                - Submit WiFi credentials
```

## Deployment

### SC696 Systemd Service

Create `/etc/systemd/system/sc696-webserver.service`:

```ini
[Unit]
Description=SC696 Web Control Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/sc696-main-device
ExecStart=/usr/bin/python3 /path/to/sc696-main-device/app.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable sc696-webserver
sudo systemctl start sc696-webserver
```

## Troubleshooting

### SC696 Connection Issues
- Verify NetworkManager is installed and running
- Check WiFi interface is detected: `nmcli device`
- Ensure app has WiFi control permissions

### ESP32 Not Responding
- Check USB-UART connection
- Verify MicroPython is flashed correctly
- Check UART pin configuration
- Monitor serial output for errors

### Credentials Not Transferred
- Verify UART baud rate: 115200
- Check pin connections
- Monitor UART with serial monitor
- Verify JSON formatting

## Future Enhancements

- [ ] User authentication on SC696 dashboard
- [ ] Device status monitoring (CPU, memory, disk)
- [ ] Multiple WiFi profile support
- [ ] Cloud backup of credentials
- [ ] Mobile app for control
- [ ] OTA firmware updates
- [ ] Energy monitoring
- [ ] Scheduling/automation features

## License

[Add your license information here]

## Support

For issues or questions, see individual module documentation:
- SC696 issues: [sc696-main-device/README.md](sc696-main-device/README.md)
- ESP32 issues: [esp32-wifi-config/README.md](esp32-wifi-config/README.md)
