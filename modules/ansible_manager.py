
import subprocess
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
ANSIBLE_DIR = PROJECT_DIR / "ansible"
PLAYBOOK = ANSIBLE_DIR / "site.yml"


def run_ansible_automation():

    print("\n========== ANSIBLE AUTOMATION ==========")

    if not PLAYBOOK.exists():
        print("[ERROR] Ansible playbook not found:", PLAYBOOK)
        return False

    command = [
        "ansible-playbook",
        str(PLAYBOOK),
        "--ask-pass",
        "-e",
        "ansible_become=false"
    ]

    print("\nStarting Ansible automation...")
    print("Router:", "10.10.20.48")

    try:

        result = subprocess.run(
            command,
            cwd=ANSIBLE_DIR,
            check=False
        )

        if result.returncode == 0:

            print("\n[OK] Ansible automation completed.")
            return True

        print("\n[ERROR] Ansible playbook failed.")
        print("Exit code:", result.returncode)

        return False

    except FileNotFoundError:

        print("[ERROR] Ansible is not installed or not in PATH.")
        return False

    except Exception as error:

        print("[ERROR] Ansible execution failed:", error)
        return False
