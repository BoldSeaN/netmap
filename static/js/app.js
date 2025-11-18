// NetMap Application

class NetMapApp {
    constructor() {
        this.network = null;
        this.nodes = null;
        this.edges = null;
        this.topology = null;
        this.config = null;

        this.init();
    }

    async init() {
        console.log('Initializing NetMap...');

        // Load configuration
        await this.loadConfig();

        // Initialize network visualization
        this.initNetwork();

        // Setup event listeners
        this.setupEventListeners();

        // Try to load saved topology
        this.loadTopology();
    }

    async loadConfig() {
        try {
            const response = await fetch('/api/config');
            const data = await response.json();
            this.config = data;

            // Set default network
            const networkInput = document.getElementById('network-input');
            if (networkInput && this.config.scanning.default_network) {
                networkInput.value = this.config.scanning.default_network;
            }

            console.log('Configuration loaded', this.config);
        } catch (error) {
            console.error('Failed to load configuration:', error);
        }
    }

    initNetwork() {
        const container = document.getElementById('network-container');

        // Create empty datasets
        this.nodes = new vis.DataSet([]);
        this.edges = new vis.DataSet([]);

        const data = {
            nodes: this.nodes,
            edges: this.edges
        };

        const options = {
            nodes: {
                font: {
                    size: 14,
                    color: '#333'
                },
                borderWidth: 2,
                borderWidthSelected: 3
            },
            edges: {
                width: 2,
                selectionWidth: 3
            },
            physics: {
                enabled: true,
                stabilization: {
                    enabled: true,
                    iterations: 100
                },
                barnesHut: {
                    gravitationalConstant: -2000,
                    centralGravity: 0.3,
                    springLength: 150,
                    springConstant: 0.04,
                    damping: 0.09
                }
            },
            interaction: {
                hover: true,
                tooltipDelay: 100,
                navigationButtons: true,
                keyboard: true
            },
            layout: {
                improvedLayout: true
            }
        };

        this.network = new vis.Network(container, data, options);

        // Network event handlers
        this.network.on('click', (params) => {
            if (params.nodes.length > 0) {
                this.showDeviceInfo(params.nodes[0]);
            }
        });

        this.network.on('doubleClick', (params) => {
            if (params.nodes.length > 0) {
                this.network.focus(params.nodes[0], {
                    scale: 1.5,
                    animation: true
                });
            }
        });

        console.log('Network visualization initialized');
    }

    setupEventListeners() {
        // Scan button
        document.getElementById('scan-btn').addEventListener('click', () => {
            this.scanNetwork();
        });

        // Load button
        document.getElementById('load-btn').addEventListener('click', () => {
            this.loadTopology();
        });

        // Save button
        document.getElementById('save-btn').addEventListener('click', () => {
            this.saveTopology();
        });

        // Layout selector
        document.getElementById('layout-select').addEventListener('change', (e) => {
            this.changeLayout(e.target.value);
        });

        // Physics toggle
        document.getElementById('physics-toggle').addEventListener('change', (e) => {
            this.togglePhysics(e.target.checked);
        });

        // Labels toggle
        document.getElementById('labels-toggle').addEventListener('change', (e) => {
            this.toggleLabels(e.target.checked);
        });

        // Close info panel
        document.getElementById('close-info').addEventListener('click', () => {
            this.hideDeviceInfo();
        });
    }

    async scanNetwork() {
        const networkInput = document.getElementById('network-input');
        const network = networkInput.value.trim();

        if (!network) {
            this.showStatus('Please enter a network range', 'error');
            return;
        }

        const scanBtn = document.getElementById('scan-btn');
        scanBtn.disabled = true;
        scanBtn.innerHTML = '<span class="btn-icon">⏳</span> Scanning...';

        this.showStatus(`Scanning network ${network}...`, 'info');

        try {
            const response = await fetch('/api/scan', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ network })
            });

            const data = await response.json();

            if (data.success) {
                this.topology = data.topology;
                this.displayTopology(data.topology);
                this.showStatus(`Scan complete! Found ${data.devices} device(s)`, 'success');
                this.updateDeviceCount(data.devices);
            } else {
                this.showStatus(`Scan failed: ${data.error}`, 'error');
            }

        } catch (error) {
            this.showStatus(`Scan error: ${error.message}`, 'error');
            console.error('Scan error:', error);
        } finally {
            scanBtn.disabled = false;
            scanBtn.innerHTML = '<span class="btn-icon">🔍</span> Scan Network';
        }
    }

    async loadTopology() {
        this.showStatus('Loading topology...', 'info');

        try {
            const response = await fetch('/api/topology');
            const data = await response.json();

            if (data.success) {
                this.topology = data.topology;
                this.displayTopology(data.topology);
                this.showStatus('Topology loaded successfully', 'success');
                this.updateDeviceCount(data.topology.nodes.length);
            } else {
                this.showStatus('No saved topology found', 'warning');
            }

        } catch (error) {
            this.showStatus(`Load error: ${error.message}`, 'error');
            console.error('Load error:', error);
        }
    }

    async saveTopology() {
        if (!this.topology) {
            this.showStatus('No topology to save', 'warning');
            return;
        }

        this.showStatus('Saving topology...', 'info');

        try {
            const response = await fetch('/api/topology', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ topology: this.topology })
            });

            const data = await response.json();

            if (data.success) {
                this.showStatus('Topology saved successfully', 'success');
            } else {
                this.showStatus(`Save failed: ${data.error}`, 'error');
            }

        } catch (error) {
            this.showStatus(`Save error: ${error.message}`, 'error');
            console.error('Save error:', error);
        }
    }

    displayTopology(topology) {
        // Clear existing data
        this.nodes.clear();
        this.edges.clear();

        // Add nodes
        if (topology.nodes) {
            this.nodes.add(topology.nodes);
        }

        // Add edges
        if (topology.edges) {
            this.edges.add(topology.edges);
        }

        // Fit to view
        setTimeout(() => {
            this.network.fit({
                animation: {
                    duration: 1000,
                    easingFunction: 'easeInOutQuad'
                }
            });
        }, 100);

        console.log('Topology displayed', topology);
    }

    changeLayout(layoutType) {
        let options = {
            layout: {}
        };

        switch (layoutType) {
            case 'hierarchical':
                options.layout = {
                    hierarchical: {
                        enabled: true,
                        direction: 'UD',
                        sortMethod: 'directed',
                        levelSeparation: 150,
                        nodeSpacing: 200
                    }
                };
                break;

            case 'circular':
                // Disable hierarchical for circular
                options.layout = {
                    hierarchical: {
                        enabled: false
                    }
                };
                // Arrange nodes in a circle manually
                this.arrangeCircular();
                break;

            case 'force':
            default:
                options.layout = {
                    hierarchical: {
                        enabled: false
                    }
                };
                break;
        }

        this.network.setOptions(options);
        this.showStatus(`Layout changed to ${layoutType}`, 'success');
    }

    arrangeCircular() {
        const nodes = this.nodes.get();
        const radius = 300;
        const center = { x: 0, y: 0 };
        const angleStep = (2 * Math.PI) / nodes.length;

        nodes.forEach((node, index) => {
            const angle = index * angleStep;
            const x = center.x + radius * Math.cos(angle);
            const y = center.y + radius * Math.sin(angle);

            this.nodes.update({
                id: node.id,
                x: x,
                y: y,
                fixed: false
            });
        });

        this.network.fit();
    }

    togglePhysics(enabled) {
        this.network.setOptions({
            physics: { enabled }
        });
        this.showStatus(`Physics ${enabled ? 'enabled' : 'disabled'}`, 'success');
    }

    toggleLabels(enabled) {
        const nodes = this.nodes.get();
        nodes.forEach(node => {
            this.nodes.update({
                id: node.id,
                label: enabled ? node.data.hostname : ''
            });
        });
        this.showStatus(`Labels ${enabled ? 'shown' : 'hidden'}`, 'success');
    }

    showDeviceInfo(nodeId) {
        const node = this.nodes.get(nodeId);
        if (!node || !node.data) return;

        const device = node.data;
        const infoPanel = document.getElementById('info-panel');
        const infoContent = document.getElementById('info-content');

        let html = `
            <div class="info-row">
                <div class="info-label">Hostname</div>
                <div class="info-value">${device.hostname}</div>
            </div>
            <div class="info-row">
                <div class="info-label">IP Address</div>
                <div class="info-value">${device.ip}</div>
            </div>
            <div class="info-row">
                <div class="info-label">Type</div>
                <div class="info-value">${device.type}</div>
            </div>
            <div class="info-row">
                <div class="info-label">Status</div>
                <div class="info-value">
                    <span class="status-badge status-${device.status}">${device.status.toUpperCase()}</span>
                </div>
            </div>
        `;

        if (device.mac) {
            html += `
                <div class="info-row">
                    <div class="info-label">MAC Address</div>
                    <div class="info-value">${device.mac}</div>
                </div>
            `;
        }

        if (device.vendor) {
            html += `
                <div class="info-row">
                    <div class="info-label">Vendor</div>
                    <div class="info-value">${device.vendor}</div>
                </div>
            `;
        }

        if (device.open_ports && device.open_ports.length > 0) {
            html += `
                <div class="info-row">
                    <div class="info-label">Open Ports</div>
                    <div class="info-value">${device.open_ports.join(', ')}</div>
                </div>
            `;
        }

        if (device.services && device.services.length > 0) {
            html += `
                <div class="info-row">
                    <div class="info-label">Services</div>
                    <div class="info-value">${device.services.join(', ')}</div>
                </div>
            `;
        }

        infoContent.innerHTML = html;
        infoPanel.classList.remove('hidden');
    }

    hideDeviceInfo() {
        const infoPanel = document.getElementById('info-panel');
        infoPanel.classList.add('hidden');
    }

    showStatus(message, type = 'info') {
        const statusMessage = document.getElementById('status-message');
        statusMessage.textContent = message;

        // Add color based on type
        statusMessage.style.color = {
            'success': '#155724',
            'error': '#721c24',
            'warning': '#856404',
            'info': '#555'
        }[type] || '#555';
    }

    updateDeviceCount(count) {
        const deviceCount = document.getElementById('device-count');
        deviceCount.textContent = `Devices: ${count}`;
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.netmap = new NetMapApp();
});
