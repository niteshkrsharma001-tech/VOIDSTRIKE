
"""
VOID//STRIKE
Master CLI Entry Point

Authorized Red Team & Security Assessment Framework
"""

import argparse
import json
import logging
import os
import sys

from pathlib import Path

from config import settings
from core.engine import VoidStrikeEngine
from database.db_manager import DatabaseManager


# ============================================================
# LOGGER
# ============================================================

LOGGER = logging.getLogger("VOIDSTRIKE_CLI")


# ============================================================
# INPUT VALIDATORS
# ============================================================

def positive_int(value):
    """Validate positive integer arguments."""

    try:
        number = int(value)

        if number <= 0:
            raise ValueError

        return number

    except ValueError:
        raise argparse.ArgumentTypeError(
            "Value must be a positive integer."
        )


# ============================================================
# COMMAND REGISTRY
# ============================================================

COMMAND_GROUPS = {

    "Framework Management": {
        "info": "Display framework details",
        "version": "Display version and build details",
        "check": "Run system health checks",
        "doctor": "Diagnose configuration problems",
        "init": "Initialize framework",
        "shutdown": "Gracefully shut down framework services",
        "restart": "Restart framework services",
        "settings": "View application settings",
    },

    "Module Management": {
        "modules": "List all available modules",
        "module-info": "Display module details",
        "module-check": "Validate a module",
        "module-search": "Search available modules",
        "module-categories": "Display module categories",
        "module-status": "Show module availability",
        "module-config": "View module configuration",
    },

    "Target and Scope Management": {
        "targets": "List registered targets",
        "target-add": "Add an authorized target",
        "target-info": "Display target information",
        "target-remove": "Remove a registered target",
        "scope": "Display assessment scope",
        "scope-check": "Verify target against assessment scope",
        "scope-import": "Import an approved scope file",
        "scope-export": "Export scope configuration",
    },

    "Scan Management": {
        "scans": "Display active scan records",
        "scan-info": "Display detailed scan information",
        "scan-search": "Search scan history",
        "scan-filter": "Filter scan records",
        "scan-export": "Export scan history",
        "scan-summary": "Display scan statistics",
        "scan-compare": "Compare historical scan results",
        "scan-cleanup": "Manage old scan records",
    },

    "Monitoring and Logging": {
        "logs": "View application logs",
        "logs-search": "Search application logs",
        "logs-clear": "Clear archived logs",
        "audit": "View audit history",
        "events": "Display framework events",
        "health": "Display framework health overview",
        "diagnostics": "Generate diagnostic information",
    },

    "Database Management": {
        "trash": "Display deleted scan records",
        "restore": "Restore a scan from Trash",
        "delete": "Permanently delete a scan from Trash",
        "db-status": "Display database status",
        "db-stats": "Display database statistics",
        "db-check": "Check database integrity",
        "db-backup": "Create a database backup",
        "db-restore": "Restore a database backup",
        "db-export": "Export database records",
        "db-vacuum": "Optimize the database",
    },

    "Security and Authorization": {
        "security-check": "Check security configuration",
        "authorization": "Display authorization status",
        "safe-mode": "Display safe-mode status",
        "permissions": "Check required permissions",
        "dependency-check": "Verify installed dependencies",
        "config-audit": "Audit security settings",
        "integrity": "Verify project file integrity",
    },

    "Reports and Workspace": {
        "reports": "List generated reports",
        "report-info": "Display report details",
        "report-export": "Export a report",
        "workspace": "Display workspace information",
        "workspace-clean": "Clean temporary workspace files",
        "history": "Display recent framework activity",
        "export": "Export selected framework data",
    },

    "Terminal Experience": {
        "dashboard": "Display terminal overview",
        "menu": "Open interactive command menu",
        "banner": "Display VOID//STRIKE banner",
        "clear": "Clear terminal screen",
        "theme": "Change terminal theme",
        "about": "Display framework introduction",
        "completion": "Display shell autocomplete guidance",
    },
}


# ============================================================
# COMMANDS WITH REQUIRED ARGUMENTS
# ============================================================

COMMAND_ARGUMENTS = {

    "restore": [
        ("scan_id", positive_int, "Scan ID to restore")
    ],

    "delete": [
        ("scan_id", positive_int, "Scan ID to permanently delete")
    ],

    "module-info": [
        ("module_name", str, "Module name")
    ],

    "module-check": [
        ("module_name", str, "Module name")
    ],

    "module-config": [
        ("module_name", str, "Module name")
    ],

    "target-add": [
        ("target", str, "Authorized target")
    ],

    "target-info": [
        ("target", str, "Target identifier")
    ],

    "target-remove": [
        ("target", str, "Target identifier")
    ],

    "scope-check": [
        ("target", str, "Target to validate")
    ],

    "scan-info": [
        ("scan_id", positive_int, "Scan record ID")
    ],

    "scan-search": [
        ("query", str, "Search query")
    ],

    "module-search": [
        ("query", str, "Module search query")
    ],

    "logs-search": [
        ("query", str, "Log search query")
    ],

    "scope-import": [
        ("path", str, "Approved scope file path")
    ],

    "scope-export": [
        ("path", str, "Scope export file path")
    ],

    "report-info": [
        ("path", str, "Report identifier or path")
    ],

    "report-export": [
        ("path", str, "Report export path")
    ],
}


# ============================================================
# IMPLEMENTED COMMANDS
# ============================================================

IMPLEMENTED_COMMANDS = {
    "status",
    "scans",
    "trash",
    "restore",
    "delete",
    "info",
    "version",
    "settings",
    "about",
    "banner",
    "clear",
    "check",
    "doctor",
    "health",
    "init",
    "logs",
    "logs-search",
}


# ============================================================
# ARGUMENT PARSER
# ============================================================

def create_parser():

    parser = argparse.ArgumentParser(

        prog="VOID//STRIKE",

        description=(
            "VOID//STRIKE — RED TEAM FRAMEWORK\n"
            "HUNT THE UNKNOWN. EXPOSE THE INVISIBLE."
        ),

        formatter_class=argparse.RawDescriptionHelpFormatter,

        epilog="""
EXAMPLES:

  python main.py
  python main.py --version
  python main.py info
  python main.py status
  python main.py check
  python main.py doctor
  python main.py modules
  python main.py targets
  python main.py scans
  python main.py scan-info 1
  python main.py trash
  python main.py restore 1
  python main.py delete 1
  python main.py logs
  python main.py health
  python main.py db-status
  python main.py security-check
  python main.py reports
  python main.py dashboard

GLOBAL OPTIONS:

  --verbose       Enable verbose output
  --quiet         Reduce informational output
  --json          Request JSON output where supported
  --version       Display framework version

Use COMMAND --help for command-specific information.
        """
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {settings.APP_VERSION}"
    )

    output_group = parser.add_mutually_exclusive_group()

    output_group.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    output_group.add_argument(
        "--quiet",
        action="store_true",
        help="Reduce informational output"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Request JSON output where supported"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Available Commands",
        metavar="COMMAND"
    )

    # Register all commands

    for category, commands in COMMAND_GROUPS.items():

        for command, description in commands.items():

            command_parser = subparsers.add_parser(
                command,
                help=description,
                description=f"{category}: {description}"
            )

            # Register required arguments

            for argument in COMMAND_ARGUMENTS.get(command, []):

                name, argument_type, help_text = argument

                command_parser.add_argument(
                    name,
                    type=argument_type,
                    help=help_text
                )

    return parser


# ============================================================
# OUTPUT HELPERS
# ============================================================

def output_json(data):

    print(
        json.dumps(
            data,
            indent=4,
            default=str
        )
    )


def display_status(engine, json_output=False):

    status = engine.get_status()

    if json_output:
        output_json(status)
        return

    print("\n[ SYSTEM STATUS ]")

    for key, value in status.items():

        print(
            f"{key.upper():15}: {value}"
        )


# ============================================================
# FRAMEWORK MANAGEMENT
# ============================================================

def run_status(json_output=False):

    engine = VoidStrikeEngine()

    try:

        engine.initialize()
        engine.start()

        display_status(
            engine,
            json_output=json_output
        )

    except Exception:

        engine.logger.exception(
            "Status command failed"
        )

    finally:

        if engine.status == "RUNNING":
            engine.stop()


def run_framework(quiet=False, json_output=False):

    engine = VoidStrikeEngine()

    try:

        engine.initialize()

        if not quiet and not json_output:
            engine.display_banner()

        engine.start()

        if json_output:
            output_json(engine.get_status())

        else:

            display_status(engine)

            if not quiet:
                print("\n[ SYSTEM ]")
                print("VOID//STRIKE is operational.")

    except Exception:

        engine.logger.exception(
            "Framework startup failed"
        )

    finally:

        if engine.status == "RUNNING":
            engine.stop()


def run_init():

    engine = VoidStrikeEngine()

    try:

        engine.initialize()

        print(
            "\n[ SUCCESS ] Framework initialization completed."
        )

    except Exception:

        engine.logger.exception(
            "Framework initialization failed"
        )


def run_info(json_output=False):

    information = {

        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "safe_mode": settings.SAFE_MODE,
        "authorization_required": settings.REQUIRE_AUTHORIZATION,
        "destructive_tests_allowed": settings.ALLOW_DESTRUCTIVE_TESTS,

    }

    if json_output:
        output_json(information)
        return

    print("\n[ FRAMEWORK INFORMATION ]")

    for key, value in information.items():

        print(
            f"{key.upper():30}: {value}"
        )


def run_settings(json_output=False):

    # Only display non-secret application settings.

    safe_settings = {

        "APP_NAME": settings.APP_NAME,
        "APP_VERSION": settings.APP_VERSION,
        "APP_DESCRIPTION": settings.APP_DESCRIPTION,
        "LOG_LEVEL": settings.LOG_LEVEL,
        "SAFE_MODE": settings.SAFE_MODE,
        "REQUIRE_AUTHORIZATION": settings.REQUIRE_AUTHORIZATION,
        "ALLOW_DESTRUCTIVE_TESTS": settings.ALLOW_DESTRUCTIVE_TESTS,
        "TRASH_RETENTION_DAYS": settings.TRASH_RETENTION_DAYS,

    }

    if json_output:
        output_json(safe_settings)
        return

    print("\n[ APPLICATION SETTINGS ]")

    for key, value in safe_settings.items():

        print(
            f"{key:30}: {value}"
        )


def run_check():

    checks = {

        "SAFE_MODE": settings.SAFE_MODE is True,

        "REQUIRE_AUTHORIZATION":
            settings.REQUIRE_AUTHORIZATION is True,

        "ALLOW_DESTRUCTIVE_TESTS":
            settings.ALLOW_DESTRUCTIVE_TESTS is False,

    }

    print("\n[ FRAMEWORK CONFIGURATION CHECK ]")

    for name, passed in checks.items():

        result = "PASS" if passed else "FAIL"

        print(
            f"{name:35}: {result}"
        )

    if all(checks.values()):

        print("\n[ SUCCESS ] Configuration checks passed.")

    else:

        print("\n[ WARNING ] Configuration checks failed.")


def run_version():

    print(
        f"{settings.APP_NAME} {settings.APP_VERSION}"
    )


def run_about():

    print("\nVOID//STRIKE")
    print("RED TEAM FRAMEWORK")
    print("HUNT THE UNKNOWN. EXPOSE THE INVISIBLE.")
    print(settings.APP_DESCRIPTION)


def run_banner():

    engine = VoidStrikeEngine()
    engine.display_banner()


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_database():

    db = DatabaseManager()
    db.initialize()

    return db


# ============================================================
# SCAN MANAGEMENT
# ============================================================

def run_scans(json_output=False, quiet=False):

    try:

        db = initialize_database()
        scans = db.get_scans()

        if json_output:

            output_json([
                {
                    "id": scan[0],
                    "target": scan[1],
                    "scan_type": scan[2],
                    "status": scan[3],
                    "started_at": scan[4],
                    "finished_at": scan[5]
                }
                for scan in scans
            ])

            return

        if not quiet:
            print("\n[ ACTIVE SCANS ]")

        if not scans:

            print("No active scan records found.")
            return

        print(
            f"{'ID':<6}"
            f"{'TARGET':<25}"
            f"{'TYPE':<16}"
            f"{'STATUS':<12}"
        )

        print("-" * 59)

        for scan in scans:

            scan_id, target, scan_type, status = scan[:4]

            print(
                f"{scan_id:<6}"
                f"{target:<25}"
                f"{scan_type:<16}"
                f"{status:<12}"
            )

        if not quiet:

            print(
                f"\nTotal active records: {len(scans)}"
            )

    except Exception as error:

        print(
            f"\n[ ERROR ] Unable to retrieve scans: {error}"
        )


# ============================================================
# TRASH MANAGEMENT
# ============================================================

def run_trash(json_output=False, quiet=False):

    try:

        db = initialize_database()
        records = db.get_trash()

        if json_output:

            output_json([
                {
                    "id": record[0],
                    "target": record[1],
                    "scan_type": record[2],
                    "status": record[3],
                    "started_at": record[4],
                    "finished_at": record[5],
                    "deleted_at": record[7]
                }
                for record in records
            ])

            return

        if not quiet:
            print("\n[ TRASH ]")

        if not records:

            print("Trash is empty.")
            return

        print(
            f"{'ID':<6}"
            f"{'TARGET':<22}"
            f"{'TYPE':<14}"
            f"{'STATUS':<12}"
            f"{'DELETED AT':<22}"
        )

        print("-" * 76)

        for record in records:

            print(
                f"{record[0]:<6}"
                f"{record[1]:<22}"
                f"{record[2]:<14}"
                f"{record[3]:<12}"
                f"{(record[7] or 'Unknown'):<22}"
            )

        if not quiet:

            print(
                f"\nTotal Trash records: {len(records)}"
            )

            print(
                f"Retention period: {settings.TRASH_RETENTION_DAYS} days"
            )

    except Exception as error:

        print(
            f"\n[ ERROR ] Unable to retrieve Trash: {error}"
        )


# ============================================================
# RESTORE SCAN
# ============================================================

def run_restore(scan_id):

    try:

        db = initialize_database()
        restored = db.restore_scan(scan_id)

        if restored:

            print(
                f"\n[ SUCCESS ] Scan {scan_id} restored successfully."
            )

        else:

            print(
                f"\n[ FAILED ] Scan {scan_id} could not be restored."
            )

            print(
                "It may not exist in Trash or its retention period "
                "may have expired."
            )

    except Exception as error:

        print(
            f"\n[ ERROR ] Restore operation failed: {error}"
        )


# ============================================================
# PERMANENT DELETE
# ============================================================

def run_delete(scan_id):

    try:

        db = initialize_database()
        trash_records = db.get_trash()

        record_exists = any(
            record[0] == scan_id
            for record in trash_records
        )

        if not record_exists:

            print(
                f"\n[ FAILED ] Scan {scan_id} was not found in Trash."
            )

            return

        print(
            f"\nWARNING: Scan {scan_id} will be permanently deleted."
        )

        confirmation = input(
            "Confirm permanent deletion? [y/N]: "
        ).strip().lower()

        if confirmation not in ("y", "yes"):

            print(
                "\n[ CANCELLED ] Deletion cancelled."
            )

            return

        deleted = db.permanently_delete(scan_id)

        if deleted:

            print(
                f"\n[ SUCCESS ] Scan {scan_id} permanently deleted."
            )

        else:

            print(
                f"\n[ FAILED ] Scan {scan_id} could not be deleted."
            )

    except KeyboardInterrupt:

        print(
            "\n\n[ CANCELLED ] Operation interrupted."
        )

    except Exception as error:

        print(
            f"\n[ ERROR ] Permanent deletion failed: {error}"
        )


# ============================================================
# LOG MANAGEMENT
# ============================================================

def read_log_file():

    log_path = Path(settings.LOG_FILE)

    if not log_path.exists():
        return []

    with log_path.open(
        "r",
        encoding="utf-8",
        errors="replace"
    ) as log_file:

        return log_file.readlines()


def run_logs(query=None):

    try:

        lines = read_log_file()

        if not lines:

            print("\nNo application logs found.")
            return

        if query:

            lines = [
                line for line in lines
                if query.lower() in line.lower()
            ]

        print("\n[ APPLICATION LOGS ]")

        if not lines:

            print("No matching log entries found.")
            return

        for line in lines[-50:]:

            print(line.rstrip())

    except Exception as error:

        print(
            f"\n[ ERROR ] Unable to read logs: {error}"
        )


# ============================================================
# TERMINAL OPERATIONS
# ============================================================

def run_clear():

    os.system(
        "cls" if os.name == "nt" else "clear"
    )


# ============================================================
# PLACEHOLDER HANDLER
# ============================================================

def run_unimplemented(command):

    print(
        f"\n[ NOT IMPLEMENTED ] Command: {command}"
    )

    print(
        "This command is registered in the CLI, "
        "but its backend functionality is not available yet."
    )

    print(
        "It will be implemented in a future development phase."
    )


# ============================================================
# COMMAND DISPATCHER
# ============================================================

def execute_command(args):

    command = args.command

    if command is None:

        run_framework(
            quiet=args.quiet,
            json_output=args.json
        )

    elif command == "status":

        run_status(
            json_output=args.json
        )

    elif command == "info":

        run_info(
            json_output=args.json
        )

    elif command == "version":

        run_version()

    elif command == "settings":

        run_settings(
            json_output=args.json
        )

    elif command == "check" or command == "doctor" or command == "health":

        run_check()

    elif command == "init":

        run_init()

    elif command == "scans":

        run_scans(
            json_output=args.json,
            quiet=args.quiet
        )

    elif command == "trash":

        run_trash(
            json_output=args.json,
            quiet=args.quiet
        )

    elif command == "restore":

        run_restore(args.scan_id)

    elif command == "delete":

        run_delete(args.scan_id)

    elif command == "logs":

        run_logs()

    elif command == "logs-search":

        run_logs(query=args.query)

    elif command == "about":

        run_about()

    elif command == "banner":

        run_banner()

    elif command == "clear":

        run_clear()

    else:

        run_unimplemented(command)


# ============================================================
# MAIN ENTRY POINT
# ============================================================

def main():

    parser = create_parser()
    args = parser.parse_args()

    if args.verbose:

        logging.basicConfig(
            level=logging.DEBUG,
            format="%(levelname)s | %(message)s"
        )

    elif args.quiet:

        logging.basicConfig(
            level=logging.ERROR
        )

    try:

        execute_command(args)

    except KeyboardInterrupt:

        print(
            "\n\n[ CANCELLED ] User interrupted execution."
        )

    except Exception:

        LOGGER.exception(
            "Unexpected CLI error"
        )

        sys.exit(1)


if __name__ == "__main__":

    main()
