from ncclient import manager
from getpass import getpass
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET

from config import ROUTER, REPORT_DIR


def connect_netconf():

    password = getpass("Enter Cisco NETCONF password: ")

    connection = manager.connect(
        host=ROUTER["host"],
        port=ROUTER["netconf_port"],
        username=ROUTER["username"],
        password=password,
        hostkey_verify=False,
        allow_agent=False,
        look_for_keys=False,
        timeout=60,
        device_params={"name": "default"}
    )

    print("[OK] NETCONF connection established.")

    return connection


def retrieve_interfaces(connection):

    print("\nRetrieving interface configuration through NETCONF...")

    interface_filter = """
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
    </interfaces>
    """

    response = connection.get_config(
        source="running",
        filter=("subtree", interface_filter)
    )

    root = ET.fromstring(response.xml)

    ns = {
        "if": "urn:ietf:params:xml:ns:yang:ietf-interfaces",
        "ip": "urn:ietf:params:xml:ns:yang:ietf-ip"
    }

    interfaces = []

    for interface in root.findall(".//if:interface", ns):

        interfaces.append({
            "name": interface.findtext(
                "if:name", default="Unknown", namespaces=ns
            ),
            "description": interface.findtext(
                "if:description", default="", namespaces=ns
            ),
            "enabled": interface.findtext(
                "if:enabled", default="Unknown", namespaces=ns
            ),
            "ip": interface.findtext(
                "ip:ipv4/ip:address/ip:ip",
                default="Not assigned",
                namespaces=ns
            )
        })

    return interfaces


def save_netconf_report(interfaces):

    Path(REPORT_DIR).mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    report_path = (
        Path(REPORT_DIR) / f"netconf_report_{timestamp}.txt"
    )

    with open(report_path, "w") as report:

        report.write("NETCONF INTERFACE REPORT\n")
        report.write("=" * 45 + "\n\n")
        report.write(f"Router: {ROUTER['host']}\n")
        report.write(f"Time: {timestamp}\n\n")

        for interface in interfaces:

            report.write(f"Interface: {interface['name']}\n")
            report.write(f"IP Address: {interface['ip']}\n")
            report.write(f"Description: {interface['description']}\n")
            report.write(
                f"Administratively enabled: {interface['enabled']}\n"
            )
            report.write("-" * 35 + "\n")

    print(f"\n[OK] NETCONF report saved: {report_path}")


def run_netconf_discovery():

    connection = None

    try:

        connection = connect_netconf()

        interfaces = retrieve_interfaces(connection)

        print("\n========== NETCONF INTERFACE REPORT ==========")

        for interface in interfaces:

            print(
                f"{interface['name']:<22} "
                f"{interface['ip']:<16} "
                f"Enabled: {interface['enabled']}"
            )

            if interface["description"]:
                print(f"  Description: {interface['description']}")

        if not interfaces:
            print("[WARNING] No interfaces returned by NETCONF.")

        save_netconf_report(interfaces)

        print("\n[OK] NETCONF discovery completed.")

        return True

    except Exception as error:

        print("\n[ERROR] NETCONF operation failed.")
        print("Reason:", error)

        return False

    finally:

        if connection:
            connection.close_session()
            print("\n[OK] NETCONF session closed.")
