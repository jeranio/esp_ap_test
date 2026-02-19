// SC696 Control Panel - Frontend JavaScript

/**
 * Show a message to the user
 */
function showMessage(message, type = 'success') {
    const messageEl = document.getElementById('message');
    messageEl.textContent = message;
    messageEl.className = `message show ${type}`;
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        messageEl.classList.remove('show');
    }, 5000);
}

/**
 * Update WiFi status display
 */
function updateWiFiStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            const indicator = document.getElementById('wifi-status');
            const text = document.getElementById('wifi-text');
            
            if (data.wifi_enabled) {
                indicator.className = 'status-indicator on';
                text.textContent = 'WiFi is ON';
            } else {
                indicator.className = 'status-indicator off';
                text.textContent = 'WiFi is OFF';
            }
        })
        .catch(error => {
            console.error('Error fetching WiFi status:', error);
            document.getElementById('wifi-text').textContent = 'Error loading status';
        });
}

/**
 * Update networks list
 */
function updateNetworks() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            const networksList = document.getElementById('networks-list');
            
            if (!data.configured_networks || data.configured_networks.length === 0) {
                networksList.innerHTML = '<p>No configured networks</p>';
                return;
            }
            
            networksList.innerHTML = data.configured_networks
                .map(network => `
                    <div class="network-item">
                        <span class="network-name">${network.ssid || network.id}</span>
                        <button class="btn btn-danger" onclick="removeNetwork('${network.ssid}')">
                            Remove
                        </button>
                    </div>
                `)
                .join('');
        })
        .catch(error => {
            console.error('Error fetching networks:', error);
            document.getElementById('networks-list').innerHTML = '<p>Error loading networks</p>';
        });
}

/**
 * Scan for available networks
 */
function scanNetworks() {
    const scanBtn = document.getElementById('scan-btn');
    const scanStatus = document.getElementById('scan-status');
    const scanResults = document.getElementById('scan-results');
    
    scanBtn.disabled = true;
    scanStatus.textContent = 'Scanning...';
    scanStatus.classList.add('scanning');
    
    fetch('/api/scan')
        .then(response => response.json())
        .then(data => {
            const availableNetworks = document.getElementById('available-networks');
            
            if (!data.networks || data.networks.length === 0) {
                availableNetworks.innerHTML = '<p>No networks found</p>';
                scanResults.style.display = 'block';
                return;
            }
            
            // Sort by signal strength (descending)
            data.networks.sort((a, b) => parseInt(b.signal_strength) - parseInt(a.signal_strength));
            
            availableNetworks.innerHTML = data.networks
                .map(network => {
                    const strength = parseInt(network.signal_strength);
                    const strengthBar = getSignalStrengthBar(strength);
                    return `
                        <div class="scan-result-item" onclick="fillSSID('${network.ssid.replace(/'/g, "\\'")}')">
                            <div class="scan-result-info">
                                <div class="scan-result-ssid">${network.ssid || '(Hidden)'}</div>
                                <div class="scan-result-strength">${strengthBar} ${strength}dBm</div>
                            </div>
                        </div>
                    `;
                })
                .join('');
            
            scanResults.style.display = 'block';
            scanStatus.textContent = `Found ${data.networks.length} networks`;
            scanStatus.classList.remove('scanning');
        })
        .catch(error => {
            console.error('Error scanning networks:', error);
            scanStatus.textContent = 'Scan failed';
            scanStatus.classList.remove('scanning');
        })
        .finally(() => {
            scanBtn.disabled = false;
        });
}

/**
 * Get signal strength visual bar
 */
function getSignalStrengthBar(strength) {
    if (strength > -50) return '████████████ Excellent';
    if (strength > -60) return '████████████ Very Good';
    if (strength > -70) return '████████ Good';
    if (strength > -80) return '████ Fair';
    return '██ Weak';
}

/**
 * Fill SSID from scan results
 */
function fillSSID(ssid) {
    document.getElementById('ssid').value = ssid;
    document.getElementById('password').focus();
}

/**
 * Toggle WiFi on/off
 */
function toggleWiFi() {
    // First get current status
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            const newState = !data.wifi_enabled;
            
            return fetch('/api/wifi/toggle', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ enable: newState })
            });
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showMessage(data.message, 'success');
                setTimeout(updateWiFiStatus, 500);
            } else {
                showMessage('Error: ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('Error toggling WiFi:', error);
            showMessage('Error toggling WiFi', 'error');
        });
}

/**
 * Add a new network
 */
function addNetwork(event) {
    event.preventDefault();
    
    const ssid = document.getElementById('ssid').value;
    const password = document.getElementById('password').value;
    
    if (!ssid.trim()) {
        showMessage('Please enter a network name (SSID)', 'error');
        return;
    }
    
    fetch('/api/network/add', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ ssid, password })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showMessage(data.message, 'success');
                document.getElementById('add-network-form').reset();
                setTimeout(updateNetworks, 500);
            } else {
                showMessage('Error: ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('Error adding network:', error);
            showMessage('Error adding network', 'error');
        });
}

/**
 * Remove a network
 */
function removeNetwork(ssid) {
    if (!confirm(`Are you sure you want to remove "${ssid}"?`)) {
        return;
    }
    
    fetch('/api/network/remove', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ ssid })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showMessage(data.message, 'success');
                setTimeout(updateNetworks, 500);
            } else {
                showMessage('Error: ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('Error removing network:', error);
            showMessage('Error removing network', 'error');
        });
}

/**
 * Initialize the dashboard
 */
function initDashboard() {
    // Initial load
    updateWiFiStatus();
    updateNetworks();
    
    // Refresh every 10 seconds
    setInterval(() => {
        updateWiFiStatus();
        updateNetworks();
    }, 10000);
    
    // Set up event listeners
    document.getElementById('wifi-toggle').addEventListener('click', toggleWiFi);
    document.getElementById('add-network-form').addEventListener('submit', addNetwork);
    document.getElementById('scan-btn').addEventListener('click', scanNetworks);
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initDashboard);
