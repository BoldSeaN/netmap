#!/usr/bin/env python3
"""
NetMap - Network Topology Visualization
Main Flask application
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
import yaml
import os
import json
from datetime import datetime
import logging

from src.network_scanner import NetworkScanner
from src.topology_builder import TopologyBuilder
from src.device_monitor import DeviceMonitor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Load configuration
def load_config():
    with open('config.yaml', 'r') as f:
        return yaml.safe_load(f)

config = load_config()

# Initialize components
scanner = NetworkScanner(config)
topology_builder = TopologyBuilder(config)
monitor = DeviceMonitor(config)

# Ensure data directory exists
os.makedirs(config['storage']['data_dir'], exist_ok=True)


@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify(config)


@app.route('/api/scan', methods=['POST'])
def start_scan():
    """Start a network scan"""
    try:
        data = request.get_json() or {}
        network = data.get('network', config['scanning']['default_network'])

        logger.info(f"Starting network scan for {network}")

        # Perform scan
        devices = scanner.scan_network(network)

        # Build topology
        topology = topology_builder.build_topology(devices)

        # Save topology
        if config['storage']['auto_save']:
            save_topology(topology)

        # Start monitoring
        if config['monitoring']['enabled']:
            monitor.start_monitoring(devices)

        return jsonify({
            'success': True,
            'devices': len(devices),
            'topology': topology,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"Scan error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/topology', methods=['GET'])
def get_topology():
    """Get current topology"""
    try:
        topology_file = os.path.join(
            config['storage']['data_dir'],
            config['storage']['topology_file']
        )

        if os.path.exists(topology_file):
            with open(topology_file, 'r') as f:
                topology = json.load(f)
            return jsonify({'success': True, 'topology': topology})
        else:
            return jsonify({'success': False, 'error': 'No topology found'}), 404

    except Exception as e:
        logger.error(f"Error loading topology: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/topology', methods=['POST'])
def save_topology_endpoint():
    """Save topology data"""
    try:
        data = request.get_json()
        topology = data.get('topology')

        if not topology:
            return jsonify({'success': False, 'error': 'No topology data provided'}), 400

        save_topology(topology)

        return jsonify({'success': True, 'message': 'Topology saved'})

    except Exception as e:
        logger.error(f"Error saving topology: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/devices/<device_id>/status', methods=['GET'])
def get_device_status(device_id):
    """Get status of a specific device"""
    try:
        status = monitor.get_device_status(device_id)
        return jsonify({'success': True, 'status': status})

    except Exception as e:
        logger.error(f"Error getting device status: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Get all monitored devices with their status"""
    try:
        devices = monitor.get_all_devices_status()
        return jsonify({'success': True, 'devices': devices})

    except Exception as e:
        logger.error(f"Error getting devices: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


def save_topology(topology):
    """Save topology to file"""
    topology_file = os.path.join(
        config['storage']['data_dir'],
        config['storage']['topology_file']
    )

    # Also save with timestamp
    timestamp_file = os.path.join(
        config['storage']['data_dir'],
        f"topology_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )

    with open(topology_file, 'w') as f:
        json.dump(topology, f, indent=2)

    with open(timestamp_file, 'w') as f:
        json.dump(topology, f, indent=2)

    logger.info(f"Topology saved to {topology_file}")


if __name__ == '__main__':
    host = config['server']['host']
    port = config['server']['port']
    debug = config['server']['debug']

    logger.info(f"Starting NetMap server on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
