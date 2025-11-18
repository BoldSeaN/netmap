# NetMap Installation Guide

This guide provides detailed installation instructions for NetMap on various platforms.

## Table of Contents
- [System Requirements](#system-requirements)
- [Linux Installation](#linux-installation)
- [macOS Installation](#macos-installation)
- [Windows Installation](#windows-installation)
- [Docker Installation](#docker-installation)
- [Verification](#verification)

## System Requirements

### Minimum Requirements
- **OS**: Linux, macOS, or Windows
- **Python**: 3.7 or higher
- **RAM**: 512 MB
- **Disk Space**: 100 MB
- **Network**: Ethernet or Wi-Fi connection

### Recommended Requirements
- **OS**: Linux (Ubuntu 20.04+, Debian 10+, CentOS 8+)
- **Python**: 3.9 or higher
- **RAM**: 1 GB or more
- **Disk Space**: 500 MB
- **Network**: Gigabit Ethernet

## Linux Installation

### Ubuntu/Debian

1. **Update package lists:**
```bash
sudo apt-get update
```

2. **Install system dependencies:**
```bash
sudo apt-get install -y python3 python3-pip python3-venv nmap git
```

3. **Install build dependencies (for scapy):**
```bash
sudo apt-get install -y python3-dev gcc libpcap-dev
```

4. **Clone the repository:**
```bash
git clone <repository-url>
cd netmap
```

5. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

6. **Install Python dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

7. **Create data directory:**
```bash
mkdir -p data
```

8. **Run NetMap:**
```bash
sudo ./venv/bin/python3 app.py
```

### CentOS/RHEL/Fedora

1. **Install system dependencies:**
```bash
sudo yum install -y python3 python3-pip python3-devel nmap git gcc libpcap-devel
```

2. **Follow steps 4-8 from Ubuntu/Debian section above**

### Arch Linux

1. **Install system dependencies:**
```bash
sudo pacman -S python python-pip nmap git gcc libpcap
```

2. **Follow steps 4-8 from Ubuntu/Debian section above**

## macOS Installation

### Using Homebrew (Recommended)

1. **Install Homebrew** (if not already installed):
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

2. **Install dependencies:**
```bash
brew install python3 nmap git
```

3. **Clone the repository:**
```bash
git clone <repository-url>
cd netmap
```

4. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

5. **Install Python dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

6. **Create data directory:**
```bash
mkdir -p data
```

7. **Run NetMap:**
```bash
sudo ./venv/bin/python3 app.py
```

### Note for macOS
- Some network scanning features may require disabling System Integrity Protection (SIP) or adjusting security settings
- You may be prompted to allow network access for Python and nmap

## Windows Installation

### Prerequisites
1. **Install Python 3:**
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, check "Add Python to PATH"

2. **Install Nmap:**
   - Download from [nmap.org](https://nmap.org/download.html)
   - Install with default options
   - Add Nmap to system PATH

3. **Install Git:**
   - Download from [git-scm.com](https://git-scm.com/download/win)
   - Install with default options

### Installation Steps

1. **Open Command Prompt as Administrator**

2. **Clone the repository:**
```cmd
git clone <repository-url>
cd netmap
```

3. **Create virtual environment:**
```cmd
python -m venv venv
venv\Scripts\activate
```

4. **Install Python dependencies:**
```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

5. **Install WinPcap or Npcap** (required for scapy):
   - Download Npcap from [npcap.com](https://npcap.com/#download)
   - Install with "WinPcap API-compatible Mode" enabled

6. **Create data directory:**
```cmd
mkdir data
```

7. **Run NetMap:**
```cmd
python app.py
```

### Windows Notes
- Run Command Prompt as Administrator for full scanning capabilities
- Windows Firewall may block network scanning - allow Python and Nmap
- Some antivirus software may flag network scanning tools

## Docker Installation

### Using Docker (Cross-Platform)

1. **Create Dockerfile:**
```dockerfile
FROM python:3.9-slim

RUN apt-get update && \
    apt-get install -y nmap libpcap-dev gcc && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p data

EXPOSE 5000

CMD ["python", "app.py"]
```

2. **Build Docker image:**
```bash
docker build -t netmap .
```

3. **Run container:**
```bash
docker run -d \
  --name netmap \
  --network host \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/config.yaml:/app/config.yaml \
  netmap
```

### Docker Compose

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  netmap:
    build: .
    container_name: netmap
    network_mode: host
    volumes:
      - ./data:/app/data
      - ./config.yaml:/app/config.yaml
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

## Verification

### Test Installation

1. **Check Python version:**
```bash
python3 --version  # Should be 3.7 or higher
```

2. **Check nmap installation:**
```bash
nmap --version
```

3. **Test NetMap:**
```bash
# Start the server
python3 app.py

# In another terminal, test the API
curl http://localhost:5000/api/config
```

4. **Open in browser:**
Navigate to `http://localhost:5000`

### Common Issues

**"nmap not found"**
- Install nmap using your package manager
- Add nmap to system PATH
- Restart terminal/command prompt

**"Permission denied" errors**
- Run with sudo/administrator privileges
- Check file permissions
- Ensure data directory is writable

**"Module not found" errors**
- Activate virtual environment
- Reinstall requirements: `pip install -r requirements.txt`
- Check Python version compatibility

**Port 5000 already in use**
- Change port in `config.yaml`
- Kill process using port: `lsof -ti:5000 | xargs kill` (Linux/macOS)

## Post-Installation

### Configuration

1. **Edit config.yaml:**
```bash
nano config.yaml  # or your preferred editor
```

2. **Set your default network:**
```yaml
scanning:
  default_network: "192.168.1.0/24"  # Change to your network
```

3. **Adjust other settings as needed**

### Running as a Service

#### Linux (systemd)

Create `/etc/systemd/system/netmap.service`:
```ini
[Unit]
Description=NetMap Network Topology Visualization
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/path/to/netmap
ExecStart=/path/to/netmap/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable netmap
sudo systemctl start netmap
```

#### macOS (launchd)

Create `~/Library/LaunchAgents/com.netmap.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.netmap</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/netmap/venv/bin/python</string>
        <string>/path/to/netmap/app.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

Load service:
```bash
launchctl load ~/Library/LaunchAgents/com.netmap.plist
```

## Next Steps

1. Read the [README.md](README.md) for usage instructions
2. Review [config.yaml](config.yaml) for customization options
3. Start scanning your network!

## Getting Help

- Check the [README.md](README.md) troubleshooting section
- Review logs for error messages
- Open an issue on GitHub
- Consult the documentation

---

**Installation complete!** You're ready to visualize your network topology.
