"""
Topology Builder Module
Builds network topology from discovered devices
"""

import logging
from typing import List, Dict
import netifaces

logger = logging.getLogger(__name__)


class TopologyBuilder:
    def __init__(self, config):
        self.config = config

    def build_topology(self, devices: List[Dict]) -> Dict:
        """
        Build network topology from discovered devices

        Args:
            devices: List of discovered devices

        Returns:
            Topology structure with nodes and edges
        """
        logger.info(f"Building topology from {len(devices)} devices")

        nodes = []
        edges = []

        # Create nodes
        for device in devices:
            node = self._create_node(device)
            nodes.append(node)

        # Create edges (connections)
        edges = self._infer_connections(devices)

        topology = {
            'nodes': nodes,
            'edges': edges,
            'metadata': {
                'device_count': len(devices),
                'router_count': len([d for d in devices if d['type'] == 'router']),
                'switch_count': len([d for d in devices if d['type'] == 'switch']),
                'server_count': len([d for d in devices if d['type'] == 'server']),
                'workstation_count': len([d for d in devices if d['type'] == 'workstation']),
            }
        }

        logger.info("Topology built successfully")
        return topology

    def _create_node(self, device: Dict) -> Dict:
        """Create a node from a device"""
        colors = self.config['visualization']['colors']

        node = {
            'id': device['id'],
            'label': device['hostname'],
            'title': self._create_node_tooltip(device),
            'color': colors.get(device['type'], colors['unknown']),
            'shape': self._get_node_shape(device['type']),
            'size': self._get_node_size(device['type']),
            'data': device
        }

        return node

    def _create_node_tooltip(self, device: Dict) -> str:
        """Create HTML tooltip for a node"""
        tooltip = f"<b>{device['hostname']}</b><br>"
        tooltip += f"IP: {device['ip']}<br>"
        tooltip += f"Type: {device['type']}<br>"
        tooltip += f"Status: {device['status']}<br>"

        if device['mac']:
            tooltip += f"MAC: {device['mac']}<br>"

        if device['vendor']:
            tooltip += f"Vendor: {device['vendor']}<br>"

        if device['open_ports']:
            tooltip += f"Open Ports: {', '.join(map(str, device['open_ports']))}<br>"

        if device['services']:
            tooltip += f"Services: {', '.join(device['services'])}<br>"

        return tooltip

    def _get_node_shape(self, device_type: str) -> str:
        """Get node shape based on device type"""
        shapes = {
            'router': 'diamond',
            'switch': 'box',
            'server': 'database',
            'workstation': 'dot',
            'unknown': 'dot'
        }
        return shapes.get(device_type, 'dot')

    def _get_node_size(self, device_type: str) -> int:
        """Get node size based on device type"""
        sizes = {
            'router': 30,
            'switch': 25,
            'server': 25,
            'workstation': 15,
            'unknown': 15
        }
        return sizes.get(device_type, 15)

    def _infer_connections(self, devices: List[Dict]) -> List[Dict]:
        """
        Infer network connections between devices

        This is a simplified approach that connects all devices
        through the gateway/router. In a real implementation,
        you would use ARP tables, switch port data, etc.
        """
        edges = []

        # Find gateway/router
        gateway = self._find_gateway(devices)

        if gateway:
            # Connect all other devices to the gateway
            for device in devices:
                if device['id'] != gateway['id']:
                    edge = {
                        'from': gateway['id'],
                        'to': device['id'],
                        'color': {'color': '#848484'},
                        'width': 2,
                        'smooth': {'type': 'continuous'}
                    }
                    edges.append(edge)

        # Find switches and create hierarchical connections
        switches = [d for d in devices if d['type'] == 'switch']
        if switches and gateway:
            # Connect switches to gateway
            for switch in switches:
                edge = {
                    'from': gateway['id'],
                    'to': switch['id'],
                    'color': {'color': '#4ECDC4'},
                    'width': 3,
                    'smooth': {'type': 'continuous'}
                }
                if edge not in edges:
                    edges.append(edge)

            # Connect other devices to nearest switch
            # This is simplified; real implementation would use network data
            for device in devices:
                if device['type'] not in ['router', 'switch', 'unknown']:
                    # Connect to first switch
                    if switches:
                        edge = {
                            'from': switches[0]['id'],
                            'to': device['id'],
                            'color': {'color': '#848484'},
                            'width': 1,
                            'smooth': {'type': 'continuous'}
                        }
                        # Remove direct connection to gateway
                        edges = [e for e in edges if not (
                            e['from'] == gateway['id'] and e['to'] == device['id']
                        )]
                        edges.append(edge)

        return edges

    def _find_gateway(self, devices: List[Dict]) -> Dict:
        """Find the gateway/router device"""
        # Try to find device marked as router
        routers = [d for d in devices if d['type'] == 'router']
        if routers:
            return routers[0]

        # Try to find default gateway IP
        try:
            gws = netifaces.gateways()
            default_gw = gws.get('default', {}).get(netifaces.AF_INET)
            if default_gw:
                gw_ip = default_gw[0]
                for device in devices:
                    if device['ip'] == gw_ip:
                        return device
        except:
            pass

        # Return first device as fallback
        return devices[0] if devices else None
