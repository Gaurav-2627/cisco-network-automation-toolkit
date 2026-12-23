
from pathlib import Path
from datetime import datetime
import os

from config import ROUTER, BACKUP_DIR
from modules.ssh_manager import connect_to_router


def run_configuration_backup():

    connection = None

    try:
        connection = connect_to_router()

        print("\nRetrieving running configuration...")

        configuration = connection.send_command(
            "show running-config",
            read_timeout=60
        )

        Path(BACKUP_DIR).mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now().strftime(
            "%Y-%m-%d_%H-%M-%S"
        )

        backup_path = (
            Path(BACKUP_DIR)
            / f"running_config_{timestamp}.cfg"
        )

        with open(backup_path, "w") as backup:
            backup.write(configuration)

        # Restrict access because configurations may contain secrets
        os.chmod(backup_path, 0o600)

        print("\n[OK] Configuration backup completed.")
        print("Router:", ROUTER["host"])
        print("File:", backup_path)
        print("File permissions: 600")

        return True

    except Exception as error:

        print("\n[ERROR] Backup failed:", error)
        return False

    finally:

        if connection:
            connection.disconnect()
            print("\n[OK] SSH connection closed.")
