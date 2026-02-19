"""
ESP32 WiFi Configuration AP - main.py
Web server for WiFi credential entry
"""

import network
import socket
import json
import time
from machine import Pin, UART

# Configuration
AP_SSID = "SC696-Setup"
AP_IP = "192.168.4.1"
AP_PORT = 80
UART_BAUD = 115200
UART_TX_PIN = 17
UART_RX_PIN = 16

# Global state
wifi_creds = {}
uart = None

def init_uart():
    """Initialize UART for communication with SC696"""
    global uart
    try:
        uart = UART(2, UART_BAUD, tx=Pin(UART_TX_PIN), rx=Pin(UART_RX_PIN), timeout=1000)
        print("[UART] Initialized UART at", UART_BAUD, "baud")
        return True
    except Exception as e:
        print(f"[UART] Error: {e}")
        return False

def send_to_device(data):
    """Send WiFi credentials to SC696 via UART"""
    global uart
    if not uart:
        print("[UART] UART not initialized")
        return False
    
    try:
        payload = json.dumps(data) + "\n"
        uart.write(payload.encode())
        print(f"[UART] Sent: {payload.strip()}")
        return True
    except Exception as e:
        print(f"[UART] Error sending data: {e}")
        return False

def get_ap_status():
    """Get AP status"""
    ap = network.WLAN(network.AP_IF)
    return {
        'active': ap.active(),
        'ssid': AP_SSID,
        'ip': ap.ifconfig()[0] if ap.active() else "N/A",
        'clients': ap.status('stations') if ap.active() else 0
    }

def html_dashboard():
    """Generate HTML dashboard"""
    return """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SC696 WiFi Setup</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: white;
            border-radius: 10px;
            padding: 40px;
            max-width: 400px;
            width: 100%;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #999;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 500;
        }
        input {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
            font-family: inherit;
            transition: border-color 0.3s;
        }
        input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        .btn {
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s;
        }
        .btn:hover {
            transform: translateY(-2px);
        }
        .btn:active {
            transform: translateY(0);
        }
        .message {
            margin-top: 20px;
            padding: 12px;
            border-radius: 5px;
            text-align: center;
            display: none;
        }
        .message.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .message.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .message.show {
            display: block;
        }
        .status {
            margin-top: 20px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
            font-size: 13px;
            color: #666;
        }
        .status-item {
            display: flex;
            justify-content: space-between;
            margin: 5px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>WiFi Configuration</h1>
        <p class="subtitle">Enter your WiFi credentials to connect the SC696 device</p>
        
        <form id="wifi-form">
            <div class="form-group">
                <label for="ssid">WiFi Network (SSID)</label>
                <input type="text" id="ssid" name="ssid" required autofocus>
            </div>
            <div class="form-group">
                <label for="password">WiFi Password</label>
                <input type="password" id="password" name="password" required>
            </div>
            <button type="submit" class="btn">Connect Device</button>
        </form>
        
        <div id="message" class="message"></div>
        
        <div class="status">
            <div class="status-item">
                <span>Setup AP Status:</span>
                <span id="status">Checking...</span>
            </div>
        </div>
    </div>

    <script>
        const form = document.getElementById('wifi-form');
        const messageEl = document.getElementById('message');
        
        function showMessage(text, type) {
            messageEl.textContent = text;
            messageEl.className = `message show ${type}`;
        }
        
        function updateStatus() {
            fetch('/api/status')
                .then(r => r.json())
                .then(data => {
                    const status = data.active ? '✓ Active' : '✗ Inactive';
                    document.getElementById('status').textContent = status;
                })
                .catch(e => console.error(e));
        }
        
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const ssid = document.getElementById('ssid').value;
            const password = document.getElementById('password').value;
            
            try {
                const response = await fetch('/api/configure', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ ssid, password })
                });
                
                const data = await response.json();
                if (data.success) {
                    showMessage('Credentials sent! Disconnecting...', 'success');
                    setTimeout(() => location.reload(), 3000);
                } else {
                    showMessage('Error: ' + data.message, 'error');
                }
            } catch (error) {
                showMessage('Connection error: ' + error.message, 'error');
            }
        });
        
        // Update status every 2 seconds
        updateStatus();
        setInterval(updateStatus, 2000);
    </script>
</body>
</html>
"""

def handle_request(client):
    """Handle HTTP requests"""
    try:
        request = client.recv(4096).decode()
        lines = request.split('\r\n')
        
        if not lines:
            return
        
        request_line = lines[0]
        method, path, protocol = request_line.split()
        
        print(f"[HTTP] {method} {path}")
        
        # Route handling
        if path == '/' or path == '/index.html':
            response = f"""HTTP/1.1 200 OK
Content-Type: text/html
Content-Length: {len(html_dashboard())}

{html_dashboard()}"""
            client.send(response.encode())
        
        elif path == '/api/status':
            status = get_ap_status()
            response_body = json.dumps(status)
            response = f"""HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: {len(response_body)}

{response_body}"""
            client.send(response.encode())
        
        elif path == '/api/configure' and method == 'POST':
            # Parse JSON body
            body_start = request.find('\r\n\r\n')
            if body_start != -1:
                body = request[body_start + 4:]
                try:
                    data = json.loads(body)
                    ssid = data.get('ssid')
                    password = data.get('password')
                    
                    if ssid and password:
                        # Save credentials
                        global wifi_creds
                        wifi_creds = {'ssid': ssid, 'password': password}
                        
                        # Send to device
                        send_to_device({
                            'type': 'wifi_config',
                            'ssid': ssid,
                            'password': password,
                            'timestamp': int(time.time())
                        })
                        
                        response_body = json.dumps({'success': True, 'message': 'Credentials sent'})
                    else:
                        response_body = json.dumps({'success': False, 'message': 'Missing credentials'})
                except Exception as e:
                    response_body = json.dumps({'success': False, 'message': str(e)})
                
                response = f"""HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: {len(response_body)}

{response_body}"""
                client.send(response.encode())
        
        else:
            response = """HTTP/1.1 404 Not Found
Content-Type: text/plain

Not Found"""
            client.send(response.encode())
    
    except Exception as e:
        print(f"[HTTP] Error: {e}")
    finally:
        client.close()

def start_server():
    """Start HTTP server"""
    print(f"[SERVER] Starting server on {AP_IP}:{AP_PORT}")
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((AP_IP, AP_PORT))
    server.listen(5)
    
    print(f"[SERVER] Listening for connections...")
    
    while True:
        try:
            client, addr = server.accept()
            print(f"[SERVER] Connection from {addr[0]}:{addr[1]}")
            handle_request(client)
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
            break
        except Exception as e:
            print(f"[SERVER] Error: {e}")

# Start everything
print("[MAIN] Initializing ESP32 WiFi Configuration Server")
init_uart()
start_server()
