"""
Network Scanner Module
Handles network discovery and device scanning
"""

import nmap
import netifaces
import socket
import logging
from typing import List, Dict
import subprocess
import platform

logger = logging.getLogger(__name__)


class NetworkScanner:
    def __init__(self, config):
        self.config = config
        self.nm = nmap.PortScanner()

    def scan_network(self, network: str) -> List[Dict]:
        """
        Scan a network and discover devices

        Args:
            network: Network in CIDR notation (e.g., "192.168.1.0/24")

        Returns:
            List of discovered devices with their properties
        """
        logger.info(f"Scanning network: {network}")

        devices = []

        try:
            # Perform ping scan to discover hosts
            logger.info("Performing host discovery...")
            self.nm.scan(hosts=network, arguments='-sn -T4')

            for host in self.nm.all_hosts():
                if self.nm[host].state() == 'up':
                    device = self._gather_device_info(host)
                    devices.append(device)
                    logger.info(f"Discovered device: {device['ip']} - {device['hostname']}")

        except Exception as e:
            logger.error(f"Scan error: {str(e)}")
            # Fallback to simple ping sweep
            devices = self._fallback_scan(network)

        return devices

    def _gather_device_info(self, ip: str) -> Dict:
        """Gather detailed information about a device"""
        device = {
            'id': ip.replace('.', '_'),
            'ip': ip,
            'hostname': self._get_hostname(ip),
            'mac': None,
            'vendor': None,
            'type': 'unknown',
            'status': 'up',
            'open_ports': [],
            'os': None,
            'services': []
        }

        # Get MAC address and vendor
        if ip in self.nm.all_hosts():
            if 'mac' in self.nm[ip]['addresses']:
                device['mac'] = self.nm[ip]['addresses']['mac']

            if 'vendor' in self.nm[ip] and device['mac'] in self.nm[ip]['vendor']:
                device['vendor'] = self.nm[ip]['vendor'][device['mac']]

        # Detect device type
        device['type'] = self._detect_device_type(device)

        # Port scan if enabled
        if self.config['scanning']['port_scan_enabled']:
            device['open_ports'] = self._scan_ports(ip)
            device['services'] = self._identify_services(device['open_ports'])

        return device

    def _get_hostname(self, ip: str) -> str:
        """Get hostname for an IP address"""
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            return hostname
        except:
            return ip

    def _detect_device_type(self, device: Dict) -> str:
        """Detect device type based on available information"""
        hostname = device['hostname'].lower()
        vendor = (device['vendor'] or '').lower()

        # Router detection
        if any(keyword in hostname for keyword in ['router', 'gateway', 'gw']):
            return 'router'
        if any(keyword in vendor for keyword in ['cisco', 'mikrotik', 'ubiquiti', 'netgear router']):
            return 'router'

        # Switch detection
        if 'switch' in hostname or 'sw-' in hostname:
            return 'switch'
        if any(keyword in vendor for keyword in ['switch']):
            return 'switch'

        # Server detection
        if any(keyword in hostname for keyword in ['server', 'srv', 'host', 'node']):
            return 'server'

        # Workstation detection
        if any(keyword in hostname for keyword in ['pc', 'desktop', 'laptop', 'workstation', 'ws']):
            return 'workstation'

        # Check if it's the default gateway (likely a router)
        if self._is_gateway(device['ip']):
            return 'router'

        return 'unknown'

    def _is_gateway(self, ip: str) -> bool:
        """Check if IP is a default gateway"""
        try:
            gws = netifaces.gateways()
            default_gw = gws.get('default', {}).get(netifaces.AF_INET)
            if default_gw and default_gw[0] == ip:
                return True
        except:
            pass
        return False

    def _scan_ports(self, ip: str) -> List[int]:
        """Scan common ports on a device"""
        open_ports = []
        ports = self.config['scanning']['common_ports']

        try:
            ports_str = ','.join(map(str, ports))
            self.nm.scan(ip, ports_str, arguments='-T4')

            if ip in self.nm.all_hosts():
                for proto in self.nm[ip].all_protocols():
                    ports_data = self.nm[ip][proto].keys()
                    for port in ports_data:
                        if self.nm[ip][proto][port]['state'] == 'open':
                            open_ports.append(port)

        except Exception as e:
            logger.warning(f"Port scan failed for {ip}: {str(e)}")

        return open_ports

    def _identify_services(self, ports: List[int]) -> List[str]:
        """Identify services based on open ports"""
        service_map = {
            22: 'SSH',
            23: 'Telnet',
            80: 'HTTP',
            443: 'HTTPS',
            3389: 'RDP',
            8080: 'HTTP-Alt',
            8443: 'HTTPS-Alt',
        }

        services = []
        for port in ports:
            if port in service_map:
                services.append(service_map[port])
            else:
                services.append(f"Port {port}")

        return services

    def _fallback_scan(self, network: str) -> List[Dict]:
        """Fallback scan method using system ping"""
        logger.info("Using fallback scan method...")
        devices = []

        # Extract network base and range
        # Simple implementation for /24 networks
        if '/24' in network:
            base = network.split('/')[0].rsplit('.', 1)[0]

            for i in range(1, 255):
                ip = f"{base}.{i}"
                if self._ping(ip):
                    device = {
                        'id': ip.replace('.', '_'),
                        'ip': ip,
                        'hostname': self._get_hostname(ip),
                        'mac': None,
                        'vendor': None,
                        'type': 'router' if self._is_gateway(ip) else 'unknown',
                        'status': 'up',
                        'open_ports': [],
                        'os': None,
                        'services': []
                    }
                    devices.append(device)
                    logger.info(f"Discovered device: {ip}")

        return devices

    def _ping(self, ip: str) -> bool:
        """Ping an IP address"""
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, '1', '-W', '1', ip]

        try:
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=2
            )
            return result.returncode == 0
        except:
            return False

    def get_local_networks(self) -> List[str]:
        """Get local network ranges"""
        networks = []

        try:
            for interface in netifaces.interfaces():
                addrs = netifaces.ifaddresses(interface)
                if netifaces.AF_INET in addrs:
                    for addr in addrs[netifaces.AF_INET]:
                        ip = addr.get('addr')
                        netmask = addr.get('netmask')

                        if ip and netmask and not ip.startswith('127.'):
                            # Convert to CIDR
                            cidr = self._netmask_to_cidr(netmask)
                            network = f"{ip}/{cidr}"
                            networks.append(network)

        except Exception as e:
            logger.error(f"Error getting local networks: {str(e)}")

        return networks

    def _netmask_to_cidr(self, netmask: str) -> int:
        """Convert netmask to CIDR notation"""
        return sum([bin(int(x)).count('1') for x in netmask.split('.')])
