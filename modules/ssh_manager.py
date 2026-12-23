
from netmiko import ConnectHandler
from getpass import getpass
from datetime import datetime
from pathlib import Path

from config import ROUTER, REPORT_DIR


def connect_to_router():
    """Establish SSH connection to the Cisco router."""

    password = getpass("Enter Cisco SSH password: ")

    device = {
        "device_type": "cisco_xe",
        "host": ROUTER["host"],
        "username": ROUTER["username"],
        "password": password,
        "port": ROUTER["ssh_port"],
        "timeout": 20,
        "auth_timeout": 20,
        "banner_timeout": 20,
    }

    print("\nConnecting to Cisco router...")

    connection = ConnectHandler(**device)

    print("[OK] SSH connection established.")

    return connection


def collect_device_information(connection):
    """Collect basic router information."""

    commands = {
        "version": "show version",
        "interfaces": "show ip interface brief",
        "privilege": "show privilege",
    }

    results = {}

    print("\nCollecting router information...")

    for name, command in commands.items():

        print(f"[+] Executing: {command}")

        output = connection.send_command(command)

        results[name] = output

    print("[OK] Information collection completed.")

    return results


def save_device_report(results):
    """Save collected information to a timestamped report."""

    Path(REPORT_DIR).mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    report_path = Path(REPORT_DIR) / f"device_report_{timestamp}.txt"

    with open(report_path, "w") as report:

        report.write("CISCO NETWORK AUTOMATION TOOLKIT\n")
        report.write("=" * 45 + "\n\n")

        report.write(f"Router IP: {ROUTER['host']}\n")
        report.write(f"Execution time: {timestamp}\n\n")

        report.write("\nROUTER VERSION\n")
        report.write("-" * 30 + "\n")
        report.write(results["version"] + "\n")

        report.write("\nINTERFACE INFORMATION\n")
        report.write("-" * 30 + "\n")
        report.write(results["interfaces"] + "\n")

        report.write("\nPRIVILEGE INFORMATION\n")
        report.write("-" * 30 + "\n")
        report.write(results["privilege"] + "\n")

    print(f"\n[OK] Report saved: {report_path}")

    return report_path


def run_ssh_discovery():
    """Main SSH discovery workflow."""

    connection = None

    try:
        connection = connect_to_router()

        results = collect_device_information(connection)

        save_device_report(results)

        print("\n========== DEVICE SUMMARY ==========")
        print(results["interfaces"])
        print("\nPrivilege:", results["privilege"])

        print("\n[OK] SSH discovery completed successfully.")

        return True

    except Exception as error:

        print("\n[ERROR] SSH discovery failed.")
        print("Reason:", error)

        return False

    finally:

        if connection:
            connection.disconnect()
            print("\n[OK] SSH connection closed.")
