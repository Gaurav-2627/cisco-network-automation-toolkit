# Cisco Network Automation Toolkit
# Device connection settings

ROUTER = {
    "host": "10.10.20.48",
    "username": "developer",
    "ssh_port": 22,
    "netconf_port": 830,
    "restconf_port": 443,
}

# Interfaces managed by this project
MANAGED_INTERFACES = [
    "Loopback30",
    "Loopback40",
]

# Never modify the management interface
PROTECTED_INTERFACES = [
    "GigabitEthernet1",
]

# Project directories
BACKUP_DIR = "backups"
REPORT_DIR = "reports"
LOG_DIR = "logs"
