# Cisco Network Automation & Monitoring Toolkit

A Python-based network automation project for discovering, monitoring, backing up, and managing Cisco network devices using SSH, NETCONF, RESTCONF, and Ansible.

Developed and tested using a Cisco Catalyst 8000v virtual router in the Cisco DevNet Sandbox.

## Features

| Module | Description |
|---|---|
| SSH Device Discovery | Connects to Cisco devices and retrieves device information using Netmiko. |
| Interface Health Monitoring | Checks interface operational status. |
| Configuration Backup | Retrieves and saves running configurations. |
| NETCONF Discovery | Retrieves interface configuration using ncclient and YANG. |
| RESTCONF Discovery | Retrieves interface information through RESTCONF APIs. |
| Ansible Automation | Automates device information collection and configuration backups. |
| Configuration Change Audit | Controls approved interface changes, verifies updates, and records audit events. |
| Centralized Logging | Records application operations and their outcomes. |

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Python CLI - main.py]

    B --> C[SSH / Netmiko]
    B --> D[NETCONF / ncclient]
    B --> E[RESTCONF / Requests]
    B --> F[Ansible]
    B --> G[Configuration Auditor]
    B --> H[Centralized Logger]

    C --> I[Cisco Catalyst 8000v]
    D --> I
    E --> I
    F --> I
    G --> I

    C --> J[Reports and Backups]
    D --> J
    E --> J
    F --> J
    G --> K[Audit Records]
    H --> L[Application Logs]
```

## Technologies Used

- Python
- Netmiko
- ncclient
- Requests
- NETCONF and RESTCONF
- YANG data models
- Ansible
- Cisco IOS XE
- SSH
- Kali Linux
- Git and GitHub

## Project Structure

```text
cisco-network-automation-toolkit/
│
├── ansible/
│   ├── ansible.cfg
│   ├── inventory.ini
│   └── site.yml
│
├── backups/
├── docs/
├── logs/
├── reports/
│
├── modules/
│   ├── ansible_manager.py
│   ├── backup_manager.py
│   ├── configuration_auditor.py
│   ├── health_monitor.py
│   ├── logger.py
│   ├── netconf_manager.py
│   ├── restconf_manager.py
│   └── ssh_manager.py
│
├── config.py
├── main.py
├── requirements.txt
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Gaurav-2627/cisco-network-automation-toolkit.git

cd cisco-network-automation-toolkit
```

### 2. Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ansible

On Kali Linux:

```bash
sudo apt update

sudo apt install ansible -y
```

Install the Cisco IOS collection:

```bash
ansible-galaxy collection install cisco.ios
```

### 5. Configure your Cisco device

Update the device connection settings in `config.py` and `ansible/inventory.ini`.

The project was tested using a Cisco DevNet Sandbox Catalyst 8000v device.

Provide credentials interactively when prompted. Do not store passwords in source code or commit them to GitHub.

### 6. Run the application

```bash
python main.py
```

## Application Menu

```text
1. SSH Device Discovery
2. Interface Health Monitoring
3. Running Configuration Backup
4. NETCONF Interface Discovery
5. RESTCONF Interface Discovery
6. Ansible Automation
7. Configuration Change Audit
8. Exit
```

## Configuration Change Safety

The configuration auditor implements several safeguards:

- Only approved interfaces can be modified.
- Protected interfaces are explicitly blocked.
- Empty interface names and descriptions are rejected.
- Configuration changes are verified after application.
- Automatic rollback is attempted if verification fails.
- Audit events are stored with timestamps and operation status.
- Audit files use restricted file permissions.

The current lab configuration allows `Loopback30` and `Loopback40` and protects `GigabitEthernet1`.

Rollback is best-effort and is not guaranteed if connectivity or device operations fail.

## Testing and Validation

The following functionality has been tested against the Cisco DevNet Sandbox Catalyst 8000v:

- SSH device discovery and information retrieval.
- Interface operational status collection.
- Running configuration backup.
- NETCONF interface configuration retrieval.
- RESTCONF interface retrieval and update verification.
- Ansible-based device information collection and backup.
- Configuration audit success and blocked-change scenarios.
- Centralized application logging.

## Security Considerations

- Passwords are requested interactively.
- No router passwords are stored in the repository.
- Generated backups, reports, and logs are excluded using `.gitignore`.
- Audit and backup files use restricted permissions.
- RESTCONF certificate verification is disabled in the isolated lab to accommodate its self-signed certificate. Production environments must use proper certificate validation.
- Only manage devices for which you have authorization.

## Limitations

- Currently tested with a Cisco IOS XE lab device.
- Interface monitoring is on-demand, not continuous.
- The approved interface list is configured locally.
- Automatic rollback is best-effort.
- The project has been validated in a lab environment, not a production network.

## Future Improvements

- Multi-device network management.
- Scheduled monitoring and automated alerts.
- Web-based monitoring dashboard.
- Environment-based configuration and credential management.
- Advanced configuration compliance checks.
- Support for additional network vendors.

## Author

**Gaurav**

Developed as a practical project to explore Python programming, Cisco network automation, network programmability, and configuration auditing.
