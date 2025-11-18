"""
Device Monitor Module
Monitors device status and availability
"""

import logging
import threading
import time
import subprocess
import platform
from typing import Dict, List

logger = logging.getLogger(__name__)


class DeviceMonitor:
    def __init__(self, config):
        self.config = config
        self.devices = {}
        self.monitoring = False
        self.monitor_thread = None

    def start_monitoring(self, devices: List[Dict]):
        """Start monitoring devices"""
        if not self.config['monitoring']['enabled']:
            logger.info("Monitoring is disabled")
            return

        logger.info(f"Starting monitoring for {len(devices)} devices")

        # Update device list
        for device in devices:
            self.devices[device['id']] = {
                'ip': device['ip'],
                'hostname': device['hostname'],
                'status': 'up',
                'last_check': None,
                'response_time': None
            }

        # Start monitoring thread if not already running
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()

    def stop_monitoring(self):
        """Stop monitoring devices"""
        logger.info("Stopping monitoring")
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)

    def _monitor_loop(self):
        """Main monitoring loop"""
        interval = self.config['monitoring']['ping_interval']

        while self.monitoring:
            try:
                for device_id, device in self.devices.items():
                    status = self._check_device_status(device['ip'])
                    self.devices[device_id].update(status)

                time.sleep(interval)

            except Exception as e:
                logger.error(f"Monitoring error: {str(e)}")
                time.sleep(interval)

    def _check_device_status(self, ip: str) -> Dict:
        """Check status of a device"""
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, '1', '-W', str(self.config['monitoring']['status_timeout']), ip]

        try:
            start_time = time.time()
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=self.config['monitoring']['status_timeout']
            )
            response_time = (time.time() - start_time) * 1000  # Convert to ms

            status = {
                'status': 'up' if result.returncode == 0 else 'down',
                'last_check': time.time(),
                'response_time': round(response_time, 2) if result.returncode == 0 else None
            }

        except subprocess.TimeoutExpired:
            status = {
                'status': 'down',
                'last_check': time.time(),
                'response_time': None
            }
        except Exception as e:
            logger.error(f"Error checking device {ip}: {str(e)}")
            status = {
                'status': 'unknown',
                'last_check': time.time(),
                'response_time': None
            }

        return status

    def get_device_status(self, device_id: str) -> Dict:
        """Get status of a specific device"""
        if device_id in self.devices:
            return self.devices[device_id]
        else:
            return {'error': 'Device not found'}

    def get_all_devices_status(self) -> Dict:
        """Get status of all monitored devices"""
        return self.devices
