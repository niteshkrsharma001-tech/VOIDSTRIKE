
"""
VOID//STRIKE
Main Entry Point
"""

import argparse

from config import settings
from core.engine import VoidStrikeEngine
from database.db_manager import DatabaseManager


def positive_int(value):

    try:
        number = int(value)

        if number <= 0:
            raise ValueError

        return number

    except ValueError:
        raise argparse.ArgumentTypeError(
            "Scan ID must be a positive integer."
        )


def create_parser():

    parser = argparse.ArgumentParser(
        prog="VOID//STRIKE",
        description=(
            "Authorized Red Team & Security Assessment Framework"
        ),
        epilog=(
            "Examples:\n"
            "  python main.py status\n"
            "  python main.py scans\n"
            "  python main.py trash\n"
            "  python main.py restore 1\n"
            "  python main.py delete 1"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {settings.APP_VERSION}"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="Available Commands",
        metavar="COMMAND"
    )

    # Status command
    subparsers.add_parser(
        "status",
        help="Display framework status",
        description="Display current VOID//STRIKE engine status."
    )

    # Active scans command
    subparsers.add_parser(
        "scans",
        help="Display active scan records",
        description="Display all active scan history records."
    )

    # Trash command
    subparsers.add_parser(
        "trash",
        help="Display deleted scan records",
        description="Display scan records currently in Trash."
    )

    # Restore command
    restore_parser = subparsers.add_parser(
        "restore",
        help="Restore a scan from Trash",
        description="Restore a scan record from Trash."
    )

    restore_parser.add_argument(
        "scan_id",
        type=positive_int,
        help="ID of the scan to restore"
    )

    # Permanent delete command
    delete_parser = subparsers.add_parser(
        "delete",
        help="Permanently delete a scan from Trash",
        description=(
            "Permanently delete a scan record after confirmation."
        )
    )

    delete_parser.add_argument(
        "scan_id",
        type=positive_int,
        help="ID of the scan to permanently delete"
    )

    return parser


def display_status(engine):

    status = engine.get_status()

    print("\n[ SYSTEM STATUS ]")

    for key, value in status.items():
        print(f"{key.upper():12}: {value}")


def run_status():

    engine = VoidStrikeEngine()

    try:
        engine.initialize()
        engine.start()

        display_status(engine)

    except Exception:
        engine.logger.exception("Status command failed")

    finally:
        if engine.status == "RUNNING":
            engine.stop()


def initialize_database():

    db = DatabaseManager()
    db.initialize()

    return db


def run_scans():

    try:
        db = initialize_database()
        scans = db.get_scans()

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

        print(f"\nTotal active records: {len(scans)}")

    except Exception as error:
        print(f"\n[ ERROR ] Unable to retrieve scans: {error}")


def run_trash():

    try:
        db = initialize_database()
        records = db.get_trash()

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

            scan_id = record[0]
            target = record[1]
            scan_type = record[2]
            status = record[3]
            deleted_at = record[7] or "Unknown"

            print(
                f"{scan_id:<6}"
                f"{target:<22}"
                f"{scan_type:<14}"
                f"{status:<12}"
                f"{deleted_at:<22}"
            )

        print(f"\nTotal Trash records: {len(records)}")
        print(
            f"Retention period: {settings.TRASH_RETENTION_DAYS} days"
        )

    except Exception as error:
        print(f"\n[ ERROR ] Unable to retrieve Trash: {error}")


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
        print(f"\n[ ERROR ] Restore operation failed: {error}")


def run_delete(scan_id):

    try:
        db = initialize_database()

        # Check whether the record exists in Trash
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
            print("\n[ CANCELLED ] Deletion cancelled.")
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
        print("\n\n[ CANCELLED ] Operation interrupted.")

    except Exception as error:
        print(f"\n[ ERROR ] Permanent deletion failed: {error}")


def run_framework():

    engine = VoidStrikeEngine()

    try:
        engine.initialize()
        engine.display_banner()
        engine.start()

        display_status(engine)

        print("\n[ SYSTEM ]")
        print("VOID//STRIKE is operational.")

    except Exception:
        engine.logger.exception("Framework startup failed")

    finally:
        if engine.status == "RUNNING":
            engine.stop()


def main():

    parser = create_parser()
    args = parser.parse_args()

    if args.command == "status":
        run_status()

    elif args.command == "scans":
        run_scans()

    elif args.command == "trash":
        run_trash()

    elif args.command == "restore":
        run_restore(args.scan_id)

    elif args.command == "delete":
        run_delete(args.scan_id)

    else:
        run_framework()


if __name__ == "__main__":
    main()
