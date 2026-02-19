#!/usr/bin/env python3
"""
SC696 Main Device Web Server
Control WiFi and network settings via web interface
Uses wpa_cli for WiFi control
"""

from flask import Flask, render_template, jsonify, request
import subprocess
import json
import logging
import os

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
WLAN_INTERFACE = os.environ.get('WLAN_INTERFACE', 'wlan0')
WPA_CLI_SOCKET = f'/var/run/wpa_supplicant/{WLAN_INTERFACE}'

# ==================== WiFi Management with wpa_cli ====================

def get_wifi_status():
    """Get current WiFi status via wpa_cli"""
    try:
        result = subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'status'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode != 0:
            logger.warning(f"wpa_cli status error: {result.stderr}")
            return False
        
        # Check if wpa_state shows COMPLETED or ASSOCIATED
        for line in result.stdout.split('\n'):
            if 'wpa_state=' in line:
                state = line.split('=')[1].strip()
                return state in ['COMPLETED', 'ASSOCIATED']
        return False
    except Exception as e:
        logger.error(f"Error getting WiFi status: {e}")
        return False

def toggle_wifi(enable: bool):
    """Enable or disable WiFi interface"""
    try:
        if enable:
            # Bring interface up
            subprocess.run(['ip', 'link', 'set', WLAN_INTERFACE, 'up'], 
                          check=True, timeout=5)
            # Reconnect to networks
            subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'reconnect'], 
                          timeout=5)
            return True, f"WiFi {WLAN_INTERFACE} enabled"
        else:
            # Bring interface down
            subprocess.run(['ip', 'link', 'set', WLAN_INTERFACE, 'down'], 
                          check=True, timeout=5)
            return True, f"WiFi {WLAN_INTERFACE} disabled"
    except Exception as e:
        logger.error(f"Error toggling WiFi: {e}")
        return False, str(e)

def get_networks():
    """Get list of configured networks from wpa_supplicant"""
    try:
        result = subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'list_networks'], 
                              capture_output=True, text=True, timeout=10)
        
        networks = []
        lines = result.stdout.strip().split('\n')
        
        # Skip header line and parse network entries
        for line in lines[1:]:
            if line.strip():
                parts = line.split('\t')
                if len(parts) >= 2:
                    network_id, ssid = parts[0], parts[1]
                    networks.append({
                        'id': network_id,
                        'ssid': ssid
                    })
        
        return networks
    except Exception as e:
        logger.error(f"Error getting networks: {e}")
        return []

def scan_available_networks():
    """Scan for available WiFi networks"""
    try:
        # Start scan
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'scan'], 
                      timeout=5)
        
        # Wait a bit for results
        import time
        time.sleep(2)
        
        # Get scan results
        result = subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'scan_results'], 
                              capture_output=True, text=True, timeout=10)
        
        networks = []
        for line in result.stdout.strip().split('\n'):
            if line.strip() and not line.startswith('bssid'):
                parts = line.split('\t')
                if len(parts) >= 5:
                    networks.append({
                        'bssid': parts[0],
                        'frequency': parts[1],
                        'signal_strength': parts[2],
                        'flags': parts[3],
                        'ssid': parts[4]
                    })
        
        return networks
    except Exception as e:
        logger.error(f"Error scanning networks: {e}")
        return []

def add_network(ssid: str, password: str):
    """Add a new WiFi network using wpa_cli"""
    try:
        # Add network
        result = subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'add_network'], 
                              capture_output=True, text=True, timeout=5)
        
        if result.returncode != 0:
            return False, "Failed to add network"
        
        network_id = result.stdout.strip()
        logger.info(f"Added network with ID: {network_id}")
        
        # Set SSID
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'set_network', network_id, 
                       'ssid', f'"{ssid}"'], check=True, timeout=5)
        
        # Set PSK (password)
        if password:
            subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'set_network', network_id, 
                           'psk', f'"{password}"'], check=True, timeout=5)
        else:
            # Open network
            subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'set_network', network_id, 
                           'key_mgmt', 'NONE'], check=True, timeout=5)
        
        # Enable network
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'enable_network', network_id], 
                      check=True, timeout=5)
        
        # Save configuration
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'save_config'], 
                      timeout=5)
        
        return True, f"Connected to {ssid}"
    except Exception as e:
        logger.error(f"Error adding network: {e}")
        return False, str(e)

def remove_network(ssid: str):
    """Remove a WiFi network using wpa_cli"""
    try:
        # Get list of networks to find the ID
        result = subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'list_networks'], 
                              capture_output=True, text=True, timeout=10)
        
        network_id = None
        for line in result.stdout.strip().split('\n')[1:]:
            if line.strip():
                parts = line.split('\t')
                if len(parts) >= 2 and parts[1] == ssid:
                    network_id = parts[0]
                    break
        
        if not network_id:
            return False, f"Network {ssid} not found"
        
        # Disable and remove network
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'disable_network', network_id], 
                      timeout=5)
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'remove_network', network_id], 
                      check=True, timeout=5)
        
        # Save configuration
        subprocess.run(['wpa_cli', '-i', WLAN_INTERFACE, 'save_config'], 
                      timeout=5)
        
        return True, f"Network {ssid} removed"
    except Exception as e:
        logger.error(f"Error removing network: {e}")
        return False, str(e)

# ==================== Routes ====================

@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """Get system status"""
    return jsonify({
        'wifi_enabled': get_wifi_status(),
        'configured_networks': get_networks(),
        'interface': WLAN_INTERFACE
    })

@app.route('/api/scan')
def api_scan():
    """Scan for available WiFi networks"""
    networks = scan_available_networks()
    return jsonify({'networks': networks})

@app.route('/api/wifi/toggle', methods=['POST'])
def api_wifi_toggle():
    """Toggle WiFi on/off"""
    data = request.json
    enable = data.get('enable', True)
    success, message = toggle_wifi(enable)
    return jsonify({'success': success, 'message': message}), 200 if success else 400

@app.route('/api/network/add', methods=['POST'])
def api_network_add():
    """Add a new network"""
    data = request.json
    ssid = data.get('ssid')
    password = data.get('password')
    
    if not ssid:
        return jsonify({'success': False, 'message': 'SSID required'}), 400
    
    success, message = add_network(ssid, password or '')
    return jsonify({'success': success, 'message': message}), 200 if success else 400

@app.route('/api/network/remove', methods=['POST'])
def api_network_remove():
    """Remove a network"""
    data = request.json
    ssid = data.get('ssid')
    
    if not ssid:
        return jsonify({'success': False, 'message': 'SSID required'}), 400
    
    success, message = remove_network(ssid)
    return jsonify({'success': success, 'message': message}), 200 if success else 400

@app.route('/api/health')
def api_health():
    """Health check"""
    return jsonify({'status': 'ok', 'version': '0.1.0'})

if __name__ == '__main__':
    logger.info("Starting SC696 Web Server...")
    app.run(host='0.0.0.0', port=5000, debug=False)
