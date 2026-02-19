# SC696 Main Device - Web Server

web server for the SC696 ARM64 Linux device (Linux 5.15) to control WiFi and network settings.

## Features

- **WiFi Control**: Toggle WiFi on/off
- **Network Management**: Add/Remove WiFi networks
- **Network Scanning**: Scan for available networks
- **Web Dashboard**: Clean, responsive web interface
- **REST API**: Full API for programmatic control

## Requirements

- Python 3.7+
- Flask 2.3.0+
- wpa_cli (WPA Supplicant) - included with most Linux distributions
- `ip` command (iproute2 package)

## Installation

### 1. Install Dependencies

```bash
cd sc696-main-device
pip install -r requirements.txt
```

### 2. Ensure WPA Supplicant is Installed

On the SC696 device:

```bash
sudo apt-get update
sudo apt-get install wpasupplicant
```

### 3. Configure wpa_supplicant

Edit or create `/etc/wpa_supplicant/wpa_supplicant-wlan0.conf`:

```ini
ctrl_interface=/var/run/wpa_supplicant
update_config=1

# Add networks below (or via web interface)
network={
    ssid="YourNetwork"
    psk="YourPassword"
}
```

Start wpa_supplicant:

```bash
sudo systemctl start wpa_supplicant@wlan0
sudo systemctl enable wpa_supplicant@wlan0
```

Verify it's running:

```bash
wpa_cli -i wlan0 status
```

## Running the Server

### Local Development

```bash
python app.py
```

The server will start on `http://localhost:5000`

### Production Deployment (on SC696)

```bash
# Run as service (systemd)
sudo cp sc696-webserver.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable sc696-webserver
sudo systemctl start sc696-webserver
```

Or run in background:

```bash
nohup python app.py > server.log 2>&1 &
```

## API Endpoints

### Status
- `GET /api/status` - Get WiFi status and configured networks
- `GET /api/health` - Health check
- `GET /api/scan` - Scan for available networks

### WiFi Control
- `POST /api/wifi/toggle` - Toggle WiFi on/off
  ```json
  {"enable": true}
  ```

### Network Management
- `POST /api/network/add` - Add/Connect to a network
  ```json
  {"ssid": "MyNetwork", "password": "mypassword"}
  ```

- `POST /api/network/remove` - Remove a network
  ```json
  {"ssid": "MyNetwork"}
  ```

## Web Interface

Access the dashboard at `http://<device-ip>:5000`

Features:
- WiFi status indicator
- WiFi toggle button
- Add new network form
- List and remove connected networks

## Notes

- Requires sudo/root access for WiFi control operations
- Ensure wpa_supplicant is running and managing the wireless interface
- Default interface: `wlan0` (configurable via `WLAN_INTERFACE` environment variable)
- Default port: 5000 (configurable in app.py)
- All network operations are logged
- Run with: `WLAN_INTERFACE=wlan1 python app.py` to use different interface

## Environment Variables

- `WLAN_INTERFACE` - Wireless interface name (default: `wlan0`)

## Directory Structure

```
sc696-main-device/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── static/             # Frontend assets
│   ├── style.css       # Dashboard styles
│   └── app.js          # Frontend JavaScript
├── templates/          # HTML templates
│   └── index.html      # Main dashboard
└── README.md          # This file
```
