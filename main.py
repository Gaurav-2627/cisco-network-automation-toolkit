from modules.configuration_auditor import run_configuration_audit
from modules.ssh_manager import run_ssh_discovery
from modules.health_monitor import run_health_monitor
from modules.backup_manager import run_configuration_backup
from modules.netconf_manager import run_netconf_discovery
from modules.restconf_manager import run_restconf_discovery
from modules.ansible_manager import run_ansible_automation

from modules.logger import setup_logger, log_operation


def display_menu():

    print("\n")
    print("=" * 50)
    print("       CISCO NETWORK AUTOMATION TOOLKIT")
    print("=" * 50)

    print("\n1. SSH Device Discovery")
    print("2. Interface Health Monitoring")
    print("3. Running Configuration Backup")
    print("4. NETCONF Interface Discovery")
    print("5. RESTCONF Interface Discovery")
    print("6. Ansible Automation")
    print("7. Configuration Change Audit")
    print("8. Exit")

    print("\n" + "=" * 50)


def main():

    logger = setup_logger()

    logger.info("Cisco Network Automation Toolkit started.")

    operations = {
        "1": ("SSH Device Discovery", run_ssh_discovery),
        "2": ("Interface Health Monitoring", run_health_monitor),
        "3": ("Running Configuration Backup", run_configuration_backup),
        "4": ("NETCONF Interface Discovery", run_netconf_discovery),
        "5": ("RESTCONF Interface Discovery", run_restconf_discovery),
        "6": ("Ansible Automation", run_ansible_automation),
	"7": ("Configuration Change Audit", run_configuration_audit)
    }

    while True:

        display_menu()

        choice = input("Select an option: ").strip()

        if choice == "8":

            logger.info("Application exited.")

            print("\nExiting application.")
            break

        elif choice in operations:

            operation, function = operations[choice]

            log_operation(
                logger,
                operation,
                function
            )

        else:

            print("\nInvalid option. Try again.")
            logger.warning("Invalid menu selection: %s", choice)


if __name__ == "__main__":
    main()
