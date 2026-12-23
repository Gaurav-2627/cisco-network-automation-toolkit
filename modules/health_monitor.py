
from pathlib import Path
from datetime import datetime

from config import ROUTER, REPORT_DIR
from modules.ssh_manager import connect_to_router


def parse_interfaces(output):
    """Parse output of show ip interface brief."""

    interfaces = []

    for line in output.splitlines():

        if not line.strip() or line.startswith("Interface"):
            continue

        columns = line.split()

        if len(columns) < 6:
            continue

        name = columns[0]
        ip_address = columns[1]

        # Administrative down has two words
        if columns[4] == "administratively":
            status = "administratively down"
        else:
            status = columns[4]

        protocol = columns[-1]

        interfaces.append({
            "name": name,
            "ip": ip_address,
            "status": status,
            "protocol": protocol
        })

    return interfaces


def run_health_monitor():

    connection = None

    try:
        connection = connect_to_router()

        print("\nChecking router interface health...")

        output = connection.send_command(
            "show ip interface brief"
        )

        interfaces = parse_interfaces(output)

        up_count = 0
        down_count = 0

        print("\n========== INTERFACE HEALTH ==========")

        for interface in interfaces:

            operational = (
                interface["status"] == "up"
                and interface["protocol"] == "up"
            )

            if operational:
                up_count += 1
                state = "UP"
            else:
                down_count += 1
                state = "DOWN"

            print(
                f"{interface['name']:<22} "
                f"{interface['ip']:<16} "
                f"{state}"
            )

        print("\n========== HEALTH SUMMARY ==========")
        print("Total interfaces:", len(interfaces))
        print("Operational:", up_count)
        print("Not operational:", down_count)

        Path(REPORT_DIR).mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        report_path = (
            Path(REPORT_DIR)
            / f"health_report_{timestamp}.txt"
        )

        with open(report_path, "w") as report:

            report.write("CISCO ROUTER HEALTH REPORT\n")
            report.write("=" * 40 + "\n\n")

            report.write(f"Router: {ROUTER['host']}\n")
            report.write(f"Time: {timestamp}\n\n")

            for interface in interfaces:

                operational = (
                    interface["status"] == "up"
                    and interface["protocol"] == "up"
                )

                state = "UP" if operational else "DOWN"

                report.write(
                    f"{interface['name']} | "
                    f"{interface['ip']} | {state}\n"
                )

            report.write("\nSUMMARY\n")
            report.write(f"Total: {len(interfaces)}\n")
            report.write(f"Operational: {up_count}\n")
            report.write(f"Not operational: {down_count}\n")

        print(f"\n[OK] Health report saved: {report_path}")

        return True

    except Exception as error:

        print("\n[ERROR] Health monitoring failed:", error)
        return False

    finally:

        if connection:
            connection.disconnect()
            print("\n[OK] SSH connection closed.")
