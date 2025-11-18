# NetMap - Network Topology Visualization

A powerful and intuitive network topology visualization tool similar to Nagvis/Nagios, built with Python Flask and modern web technologies. NetMap automatically discovers network devices, maps their connections, and presents them in an interactive visual interface.

![NetMap Banner](https://via.placeholder.com/800x200/667eea/ffffff?text=NetMap+-+Network+Topology+Visualization)

## Features

- **Automatic Network Discovery**: Scan networks using CIDR notation to discover all active devices
- **Intelligent Device Detection**: Automatically identifies routers, switches, servers, and workstations
- **Interactive Visualization**: Beautiful force-directed, hierarchical, or circular network graphs
- **Real-time Monitoring**: Continuous device status monitoring with ping checks
- **Port Scanning**: Discovers open ports and running services on each device
- **Multiple Layouts**: Choose between force-directed, hierarchical, or circular layouts
- **Device Information**: Click any device to view detailed information (IP, MAC, vendor, services, etc.)
- **Save/Load Topologies**: Persist network topologies for later viewing
- **Responsive Design**: Works on desktop and mobile devices
- **Customizable**: Easy-to-configure settings via YAML file

## Screenshots

### Main Interface
The main visualization interface showing network topology with interactive controls.

### Device Information Panel
Detailed device information including IP, MAC address, open ports, and services.

## Technology Stack

- **Backend**: Python 3.x with Flask
- **Network Scanning**: python-nmap, netifaces, scapy
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Visualization**: vis.js network library
- **Configuration**: YAML
- **Data Storage**: JSON files (easily extendable to database)

## Installation

### Prerequisites

- Python 3.7 or higher
- nmap installed on your system
- Root/Administrator privileges (required for network scanning)

### System Dependencies

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip nmap
```

#### Linux (CentOS/RHEL)
```bash
sudo yum install python3 python3-pip nmap
```

#### macOS
```bash
brew install python3 nmap
```

#### Windows
- Install Python 3 from [python.org](https://www.python.org/)
- Install Nmap from [nmap.org](https://nmap.org/download.html)

### Python Dependencies

1. Clone the repository:
```bash
git clone <repository-url>
cd netmap
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Edit `config.yaml` to customize NetMap settings:

```yaml
server:
  host: "0.0.0.0"      # Server host
  port: 5000           # Server port
  debug: false         # Debug mode

scanning:
  default_network: "192.168.1.0/24"  # Default network to scan
  timeout: 300                        # Scan timeout in seconds
  auto_refresh_interval: 300          # Auto-refresh interval (0 = disabled)
  port_scan_enabled: true            # Enable port scanning
  common_ports: [22, 23, 80, 443, 3389, 8080, 8443]  # Ports to scan

visualization:
  default_layout: "force"  # Layout: force, hierarchical, circular
  colors:
    router: "#FF6B6B"      # Router color
    switch: "#4ECDC4"      # Switch color
    server: "#45B7D1"      # Server color
    workstation: "#96CEB4" # Workstation color
    unknown: "#95A5A6"     # Unknown device color
  show_labels: true        # Show labels by default
  physics_enabled: true    # Enable physics simulation

monitoring:
  enabled: true            # Enable status monitoring
  ping_interval: 60        # Ping interval in seconds
  status_timeout: 5        # Status check timeout

storage:
  data_dir: "./data"                # Data directory
  auto_save: true                    # Auto-save topology
  topology_file: "topology_latest.json"  # Topology filename
```

## Usage

### Starting the Server

Run NetMap with standard privileges (some features may be limited):
```bash
python3 app.py
```

Run NetMap with root/administrator privileges (recommended for full functionality):
```bash
sudo python3 app.py  # Linux/macOS
```

The server will start on `http://localhost:5000` by default.

### Scanning Your Network

1. Open your web browser and navigate to `http://localhost:5000`
2. Enter your network range in CIDR notation (e.g., `192.168.1.0/24`)
3. Click the **Scan Network** button
4. Wait for the scan to complete (progress shown in status bar)
5. View your network topology in the interactive graph

### Interacting with the Visualization

- **Click** on a device to view detailed information
- **Double-click** to focus and zoom on a specific device
- **Drag** nodes to rearrange the layout
- **Scroll** to zoom in/out
- Use the **layout selector** to change visualization style
- Toggle **physics simulation** for dynamic or static layouts
- Toggle **labels** to show/hide device names

### Saving and Loading

- Click **Save** to persist the current topology
- Click **Load Saved** to restore a previously saved topology
- Topologies are stored in the `data/` directory

## API Documentation

NetMap provides a RESTful API for integration with other tools:

### Get Configuration
```
GET /api/config
```

### Start Network Scan
```
POST /api/scan
Content-Type: application/json

{
  "network": "192.168.1.0/24"
}
```

### Get Current Topology
```
GET /api/topology
```

### Save Topology
```
POST /api/topology
Content-Type: application/json

{
  "topology": { ... }
}
```

### Get Device Status
```
GET /api/devices/<device_id>/status
```

### Get All Devices Status
```
GET /api/devices
```

## Architecture

```
netmap/
├── app.py                  # Main Flask application
├── config.yaml             # Configuration file
├── requirements.txt        # Python dependencies
├── src/
│   ├── __init__.py
│   ├── network_scanner.py  # Network scanning logic
│   ├── topology_builder.py # Topology building logic
│   └── device_monitor.py   # Device monitoring logic
├── templates/
│   └── index.html          # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css       # Stylesheet
│   └── js/
│       └── app.js          # Frontend JavaScript
└── data/                   # Topology data storage
```

## Device Type Detection

NetMap automatically detects device types based on:

- **Hostname patterns**: router, gateway, switch, server, pc, etc.
- **Vendor information**: MAC address vendor lookup
- **Network role**: Default gateway detection
- **Open ports and services**: Service identification

Detected types:
- **Router**: Network gateways and routing devices
- **Switch**: Network switches and managed switches
- **Server**: Servers and network services
- **Workstation**: PCs, laptops, and end-user devices
- **Unknown**: Devices that don't match known patterns

## Security Considerations

- NetMap requires network access and may need elevated privileges
- Only scan networks you own or have permission to scan
- Be cautious when exposing the web interface to untrusted networks
- Consider using authentication middleware for production deployments
- Review firewall rules and network policies before deployment

## Troubleshooting

### Scan returns no devices
- Ensure nmap is installed: `nmap --version`
- Run with elevated privileges: `sudo python3 app.py`
- Check network connectivity
- Verify CIDR notation is correct
- Check firewall settings

### Permission errors
- Run with sudo/administrator privileges
- Check file permissions in data directory

### Port conflicts
- Change the port in `config.yaml` if 5000 is already in use
- Check for other services using the port: `lsof -i :5000`

### Slow scanning
- Reduce the network range
- Disable port scanning in config
- Increase timeout values

## Contributing

Contributions are welcome! Please feel free to submit issues, fork the repository, and create pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Future Enhancements

- [ ] SNMP integration for better device information
- [ ] Database backend (PostgreSQL, MySQL)
- [ ] User authentication and authorization
- [ ] Multi-user support with saved workspaces
- [ ] Export to various formats (PNG, SVG, PDF)
- [ ] Integration with monitoring tools (Nagios, Zabbix)
- [ ] Advanced filtering and search
- [ ] Network change detection and alerting
- [ ] Subnet visualization
- [ ] VLAN detection and visualization
- [ ] Bandwidth usage visualization
- [ ] Historical topology snapshots
- [ ] REST API for external integrations

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [vis.js](https://visjs.org/) for the excellent network visualization library
- [Flask](https://flask.palletsprojects.com/) for the web framework
- [python-nmap](https://xael.org/pages/python-nmap-en.html) for network scanning capabilities
- [Nagios](https://www.nagios.org/) and [Nagvis](https://www.nagvis.org/) for inspiration

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check existing documentation
- Review the troubleshooting section

---

**Built with ❤️ for network administrators and DevOps engineers**
