
import json
import requests
import urllib3

from getpass import getpass
from datetime import datetime
from pathlib import Path
from requests.auth import HTTPBasicAuth

from config import ROUTER, REPORT_DIR


# Disable certificate warnings for this isolated lab only.
# Production systems should verify TLS certificates.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


BASE_URL = (
    f"https://{ROUTER['host']}:{ROUTER['restconf_port']}"
    "/restconf/data"
)

INTERFACES_URL = (
    f"{BASE_URL}/ietf-interfaces:interfaces"
)

LOOPBACK_URL = (
    f"{INTERFACES_URL}/interface=Loopback30"
)


def connect_restconf():

    password = getpass("Enter Cisco RESTCONF password: ")

    session = requests.Session()

    session.auth = HTTPBasicAuth(
        ROUTER["username"],
        password
    )

    session.verify = False

    session.headers.update({
        "Accept": "application/yang-data+json",
        "Content-Type": "application/yang-data+json"
    })

    print("\nConnecting using RESTCONF...")

    response = session.get(
        INTERFACES_URL,
        timeout=30
    )

    response.raise_for_status()

    print("[OK] RESTCONF connection established.")

    return session


def retrieve_interfaces(session):

    print("\nRetrieving interface information...")

    response = session.get(
        INTERFACES_URL,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    interfaces = data.get(
        "ietf-interfaces:interfaces", {}
    ).get("interface", [])

    # IOS XE may return one interface as a dictionary.
    if isinstance(interfaces, dict):
        interfaces = [interfaces]

    print("[OK] Interface information retrieved.")

    return interfaces


def save_restconf_report(interfaces):

    Path(REPORT_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    report_path = (
        Path(REPORT_DIR)
        / f"restconf_report_{timestamp}.json"
    )

    with open(report_path, "w") as report:

        json.dump(
            interfaces,
            report,
            indent=4
        )

    print(f"\n[OK] RESTCONF report saved: {report_path}")


def get_loopback30(session):

    response = session.get(
        LOOPBACK_URL,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    interface = data.get(
        "ietf-interfaces:interface"
    )

    if isinstance(interface, list):
        interface = next(
            (
                item for item in interface
                if item.get("name") == "Loopback30"
            ),
            None
        )

    if not isinstance(interface, dict):
        raise RuntimeError(
            "Could not retrieve Loopback30 configuration."
        )

    return interface


def update_description(session, description):

    payload = {
        "ietf-interfaces:interface": {
            "name": "Loopback30",
            "description": description
        }
    }

    response = session.patch(
        LOOPBACK_URL,
        json=payload,
        timeout=30
    )

    response.raise_for_status()


def test_restconf_update(session):

    print("\n========== RESTCONF UPDATE TEST ==========")

    original_interface = get_loopback30(session)

    original_description = original_interface.get(
        "description", ""
    )

    temporary_description = "RESTCONF_TOOLKIT_TEST"

    print("Original description:", original_description)

    if original_description == temporary_description:
        raise RuntimeError(
            "Original description already matches test value. "
            "Choose another temporary description."
        )

    change_attempted = False

    try:

        print("\nUpdating Loopback30 description...")

        change_attempted = True

        update_description(
            session,
            temporary_description
        )

        updated_interface = get_loopback30(session)

        updated_description = updated_interface.get(
            "description", ""
        )

        if updated_description != temporary_description:
            raise RuntimeError(
                "Temporary description verification failed."
            )

        print("[OK] Temporary description verified.")

    finally:

        if change_attempted:

            print("\nRestoring original description...")

            update_description(
                session,
                original_description
            )

            restored_interface = get_loopback30(session)

            restored_description = restored_interface.get(
                "description", ""
            )

            if restored_description != original_description:
                raise RuntimeError(
                    "Original description restoration failed."
                )

            print("[OK] Original description restored.")
            print(
                "[OK] Final description:",
                restored_description
            )


def run_restconf_discovery():

    session = None

    try:

        session = connect_restconf()

        interfaces = retrieve_interfaces(session)

        print("\n========== RESTCONF INTERFACE REPORT ==========")

        for interface in interfaces:

            print(
                f"{interface.get('name', 'Unknown'):<22} "
                f"Enabled: {interface.get('enabled', 'Unknown')}"
            )

            if interface.get("description"):
                print(
                    "  Description:",
                    interface["description"]
                )

        save_restconf_report(interfaces)

        test_restconf_update(session)

        print("\n[OK] RESTCONF operation completed successfully.")

        return True

    except Exception as error:

        print("\n[ERROR] RESTCONF operation failed.")
        print("Reason:", error)

        return False

    finally:

        if session:
            session.close()
            print("\n[OK] RESTCONF session closed.")
