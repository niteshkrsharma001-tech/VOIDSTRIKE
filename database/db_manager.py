
"""
VOID//STRIKE
Database Manager
"""

import sqlite3

from config import settings
from core.logger import get_logger


class DatabaseManager:

    def __init__(self):
        self.database_path = settings.DATABASE_FILE
        self.logger = get_logger("VOIDSTRIKE_DATABASE")
        self.retention_days = settings.TRASH_RETENTION_DAYS

    def connect(self):

        try:
            # Create database directory if missing
            self.database_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Establish SQLite connection
            connection = sqlite3.connect(self.database_path)

            # Enable foreign key support
            connection.execute("PRAGMA foreign_keys = ON")

            self.logger.info("Database connection established")

            return connection

        except sqlite3.Error:
            self.logger.exception("Database connection failed")
            raise

    def initialize(self):

        connection = None

        try:
            connection = self.connect()

            # Create scan history table
            connection.execute("""
                CREATE TABLE IF NOT EXISTS scan_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target TEXT NOT NULL,
                    scan_type TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING',
                    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    finished_at TEXT
                )
            """)

            # Check existing scan history columns
            columns = connection.execute(
                "PRAGMA table_info(scan_history)"
            ).fetchall()

            column_names = [column[1] for column in columns]

            # Add soft delete flag if missing
            if "is_deleted" not in column_names:
                connection.execute("""
                    ALTER TABLE scan_history
                    ADD COLUMN is_deleted INTEGER NOT NULL DEFAULT 0
                """)

            # Add deletion timestamp if missing
            if "deleted_at" not in column_names:
                connection.execute("""
                    ALTER TABLE scan_history
                    ADD COLUMN deleted_at TEXT
                """)

            connection.commit()

            self.logger.info("Database tables initialized successfully")
            self.logger.info("Soft delete columns verified")

        except sqlite3.Error:
            self.logger.exception("Database initialization failed")
            raise

        finally:
            if connection is not None:
                connection.close()
                self.logger.info("Database connection closed")

        # Automatically clean expired trash records
        self.cleanup_expired_trash()

    def create_scan(self, target, scan_type):

        # Validate target input
        if not isinstance(target, str) or not target.strip():
            raise ValueError("Target cannot be empty")

        # Validate scan type input
        if not isinstance(scan_type, str) or not scan_type.strip():
            raise ValueError("Scan type cannot be empty")

        connection = None

        try:
            connection = self.connect()

            # Insert new scan record
            cursor = connection.execute("""
                INSERT INTO scan_history (
                    target,
                    scan_type
                )
                VALUES (?, ?)
            """, (target.strip(), scan_type.strip()))

            # Get generated scan ID
            scan_id = cursor.lastrowid

            connection.commit()

            self.logger.info(
                f"New scan record created. Scan ID: {scan_id}"
            )

            return scan_id

        except sqlite3.Error:
            self.logger.exception("Failed to create scan record")
            raise

        finally:
            if connection is not None:
                connection.close()

    def get_scans(self):

        connection = None

        try:
            connection = self.connect()

            # Retrieve active scan records
            cursor = connection.execute("""
                SELECT
                    id,
                    target,
                    scan_type,
                    status,
                    started_at,
                    finished_at
                FROM scan_history
                WHERE is_deleted = 0
                ORDER BY started_at DESC
            """)

            scans = cursor.fetchall()

            self.logger.info(
                f"Retrieved {len(scans)} scan records"
            )

            return scans

        except sqlite3.Error:
            self.logger.exception("Failed to retrieve scan history")
            raise

        finally:
            if connection is not None:
                connection.close()

    def update_scan_status(self, scan_id, status):

        # Allowed scan statuses
        allowed_statuses = [
            "PENDING",
            "RUNNING",
            "COMPLETED",
            "FAILED"
        ]

        # Validate status input
        if not isinstance(status, str) or status not in allowed_statuses:
            raise ValueError("Invalid scan status")

        connection = None

        try:
            connection = self.connect()

            # Retrieve current scan status
            current_scan = connection.execute("""
                SELECT status
                FROM scan_history
                WHERE id = ?
                AND is_deleted = 0
            """, (scan_id,)).fetchone()

            # Check whether scan exists
            if current_scan is None:
                self.logger.warning(
                    f"Scan {scan_id} not found"
                )
                return False

            current_status = current_scan[0]

            # Define allowed status transitions
            allowed_transitions = {
                "PENDING": ["RUNNING", "FAILED"],
                "RUNNING": ["COMPLETED", "FAILED"],
                "COMPLETED": [],
                "FAILED": []
            }

            # Validate status transition
            if status not in allowed_transitions.get(current_status, []):
                self.logger.warning(
                    f"Invalid status transition: "
                    f"{current_status} -> {status}"
                )
                return False

            # Update status and completion timestamp
            cursor = connection.execute("""
                UPDATE scan_history
                SET status = ?,
                    finished_at = CASE
                        WHEN ? IN ('COMPLETED', 'FAILED')
                        THEN CURRENT_TIMESTAMP
                        ELSE NULL
                    END
                WHERE id = ?
                AND is_deleted = 0
            """, (status, status, scan_id))

            connection.commit()

            if cursor.rowcount == 0:
                self.logger.warning(
                    f"Scan {scan_id} status update failed"
                )
                return False

            self.logger.info(
                f"Scan {scan_id} status updated: "
                f"{current_status} -> {status}"
            )

            return True

        except sqlite3.Error:
            self.logger.exception("Failed to update scan status")
            raise

        finally:
            if connection is not None:
                connection.close()

    def move_to_trash(self, scan_id):

        connection = None

        try:
            connection = self.connect()

            cursor = connection.execute("""
                UPDATE scan_history
                SET is_deleted = 1,
                    deleted_at = CURRENT_TIMESTAMP
                WHERE id = ?
                AND is_deleted = 0
            """, (scan_id,))

            connection.commit()

            if cursor.rowcount == 0:
                self.logger.warning(
                    f"Scan {scan_id} not found or already in Trash"
                )
                return False

            self.logger.info(f"Scan {scan_id} moved to Trash")
            return True

        except sqlite3.Error:
            self.logger.exception("Failed to move scan to Trash")
            raise

        finally:
            if connection is not None:
                connection.close()

    def get_trash(self):

        connection = None

        try:
            connection = self.connect()

            cursor = connection.execute("""
                SELECT *
                FROM scan_history
                WHERE is_deleted = 1
                ORDER BY deleted_at DESC
            """)

            return cursor.fetchall()

        except sqlite3.Error:
            self.logger.exception("Failed to retrieve Trash")
            raise

        finally:
            if connection is not None:
                connection.close()

    def restore_scan(self, scan_id):

        connection = None

        try:
            connection = self.connect()

            cursor = connection.execute("""
                UPDATE scan_history
                SET is_deleted = 0,
                    deleted_at = NULL
                WHERE id = ?
                AND is_deleted = 1
                AND datetime(deleted_at) >
                    datetime('now', ?)
            """, (scan_id, f"-{self.retention_days} days"))

            connection.commit()

            if cursor.rowcount == 0:
                self.logger.warning(
                    f"Scan {scan_id} could not be restored"
                )
                return False

            self.logger.info(f"Scan {scan_id} restored successfully")
            return True

        except sqlite3.Error:
            self.logger.exception("Failed to restore scan")
            raise

        finally:
            if connection is not None:
                connection.close()

    def permanently_delete(self, scan_id):

        connection = None

        try:
            connection = self.connect()

            cursor = connection.execute("""
                DELETE FROM scan_history
                WHERE id = ?
                AND is_deleted = 1
            """, (scan_id,))

            connection.commit()

            if cursor.rowcount == 0:
                self.logger.warning(
                    f"Scan {scan_id} not found in Trash"
                )
                return False

            self.logger.info(
                f"Scan {scan_id} permanently deleted by user"
            )

            return True

        except sqlite3.Error:
            self.logger.exception("Permanent deletion failed")
            raise

        finally:
            if connection is not None:
                connection.close()

    def cleanup_expired_trash(self):

        connection = None

        try:
            connection = self.connect()

            cursor = connection.execute("""
                DELETE FROM scan_history
                WHERE is_deleted = 1
                AND datetime(deleted_at) <=
                    datetime('now', ?)
            """, (f"-{self.retention_days} days",))

            deleted_count = cursor.rowcount

            connection.commit()

            self.logger.info(
                f"Automatic Trash cleanup completed. "
                f"Records permanently deleted: {deleted_count}"
            )

            return deleted_count

        except sqlite3.Error:
            self.logger.exception("Automatic Trash cleanup failed")
            raise

        finally:
            if connection is not None:
                connection.close()
