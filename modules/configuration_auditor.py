
import json
import os
import requests
import urllib3

from getpass import getpass
from datetime import datetime, timezone
from pathlib import Path
from requests.auth import HTTPBasicAuth

from config import (
    ROUTER,
    MANAGED_INTERFACES,
    PROTECTED_INTERFACES,
    LOG_DIR
)


urllib3.disable_warnings(
    urllib3.exceptions.InsecureRequestWarning
)

BASE_URL = (
    f"https://{ROUTER['host']}:{ROUTER['restconf_port']}"
    "/restconf/data/ietf-interfaces:interfaces"
)

AUDIT_FILE = Path(LOG_DIR) / "config_audit.jsonl"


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

    return session


def get_interface(session, interface_name):

    url = f"{BASE_URL}/interface={interface_name}"

    response = session.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    interface = data.get("ietf-interfaces:interface")

    if isinstance(interface, list):
        interface = next(
            (
                item for item in interface
                if item.get("name") == interface_name
            ),
            None
        )

    if not isinstance(interface, dict):
        raise RuntimeError("Interface configuration not found.")

    return interface


def update_description(session, interface_name, description):

    url = f"{BASE_URL}/interface={interface_name}"

    payload = {
        "ietf-interfaces:interface": {
            "name": interface_name,
            "description": description
        }
    }

    response = session.patch(
        url,
        json=payload,
        timeout=30
    )

    response.raise_for_status()


def save_audit_record(record):

    Path(LOG_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    with open(AUDIT_FILE, "a", encoding="utf-8") as audit:
        audit.write(json.dumps(record) + "\n")

    os.chmod(AUDIT_FILE, 0o600)


def run_configuration_audit():

    session = None
    record = None
    change_attempted = False
    success = False

    try:

        print("\n========== CONFIGURATION CHANGE AUDIT ==========")

        session = connect_restconf()

        interface_name = input(
            "Enter interface name (example: Loopback30): "
        ).strip()

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "router": ROUTER["host"],
            "interface": interface_name,
            "original_description": None,
            "requested_description": None,
            "status": "IN_PROGRESS"
        }

        # Empty interface name check
        if not interface_name:

            record["status"] = "REJECTED"
            record["reason"] = "Empty interface name"

            print("[ERROR] Interface name cannot be empty.")
            return False

        # Protected interface check
        if interface_name in PROTECTED_INTERFACES:

            record["status"] = "BLOCKED"
            record["reason"] = "Protected interface"

            print("[BLOCKED] This is a protected interface.")
            return False

        # Allowlist check
        if interface_name not in MANAGED_INTERFACES:

            record["status"] = "BLOCKED"
            record["reason"] = "Interface not in approved list"

            print("[BLOCKED] Interface is not approved for management.")
            return False

        original_interface = get_interface(
            session,
            interface_name
        )

        original_description = original_interface.get(
            "description", ""
        )

        record["original_description"] = original_description

        print("\nCurrent description:", original_description)

        new_description = input(
            "Enter new description: "
        ).strip()

        record["requested_description"] = new_description

        if not new_description:

            record["status"] = "REJECTED"
            record["reason"] = "Empty description"

            print("[ERROR] Description cannot be empty.")
            return False

        if new_description == original_description:

            record["status"] = "NO_CHANGE"

            print("[INFO] No change required.")
            success = True
            return True

        print("\nApplying configuration change...")

        change_attempted = True

        update_description(
            session,
            interface_name,
            new_description
        )

        verified_interface = get_interface(
            session,
            interface_name
        )

        actual_description = verified_interface.get(
            "description", ""
        )

        if actual_description != new_description:
            raise RuntimeError("Configuration verification failed.")

        record["status"] = "SUCCESS"

        print("[OK] Configuration change verified.")

        success = True
        return True

    except Exception as error:

        print("\n[ERROR] Configuration operation failed.")
        print("Reason:", error)

        if record is not None:
            record["error"] = str(error)

        if change_attempted and record is not None:

            try:

                print("\nAttempting automatic rollback...")

                update_description(
                    session,
                    record["interface"],
                    record["original_description"]
                )

                restored_interface = get_interface(
                    session,
                    record["interface"]
                )

                restored_description = restored_interface.get(
                    "description", ""
                )

                if restored_description != record["original_description"]:
                    raise RuntimeError("Rollback verification failed.")

                record["status"] = "ROLLED_BACK"

                print("[OK] Original configuration restored.")

            except Exception as rollback_error:

                record["status"] = "ROLLBACK_FAILED"
                record["rollback_error"] = str(rollback_error)

                print("[CRITICAL] Automatic rollback failed.")
                print("Reason:", rollback_error)

        return False

    finally:

        if record is not None:

            try:

                save_audit_record(record)

                print("\n[OK] Configuration audit record saved.")

            except Exception as audit_error:

                print("[ERROR] Could not save audit record:", audit_error)

        if session:
            session.close()
            print("[OK] RESTCONF session closed.")
