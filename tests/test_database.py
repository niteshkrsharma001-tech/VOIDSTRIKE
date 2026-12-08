"""
VOID//STRIKE
Database Manager Tests
"""

import pytest

from database.db_manager import DatabaseManager


def test_database_initialization():

    db = DatabaseManager()

    db.initialize()

    assert db.database_path.exists()

def test_create_scan():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.10",
        "NETWORK"
    )

    assert isinstance(scan_id, int)
    assert scan_id > 0

def test_scan_status_transition():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.20",
        "NETWORK"
    )

    result = db.update_scan_status(
        scan_id,
        "RUNNING"
    )

    assert result is True

def test_reject_invalid_status_transition():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.30",
        "NETWORK"
    )

    db.update_scan_status(scan_id, "RUNNING")
    db.update_scan_status(scan_id, "COMPLETED")

    result = db.update_scan_status(
        scan_id,
        "RUNNING"
    )

    assert result is False

def test_move_scan_to_trash():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.40",
        "NETWORK"
    )

    result = db.move_to_trash(scan_id)

    active_scans = db.get_scans()

    trash_scans = db.get_trash()

    assert result is True
    assert all(scan[0] != scan_id for scan in active_scans)
    assert any(scan[0] == scan_id for scan in trash_scans)

def test_restore_scan():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.50",
        "NETWORK"
    )

    db.move_to_trash(scan_id)

    result = db.restore_scan(scan_id)

    active_scans = db.get_scans()

    trash_scans = db.get_trash()

    assert result is True
    assert any(scan[0] == scan_id for scan in active_scans)
    assert all(scan[0] != scan_id for scan in trash_scans)

def test_permanently_delete_scan():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.60",
        "NETWORK"
    )

    db.move_to_trash(scan_id)

    result = db.permanently_delete(scan_id)

    active_scans = db.get_scans()
    trash_scans = db.get_trash()

    assert result is True
    assert all(scan[0] != scan_id for scan in active_scans)
    assert all(scan[0] != scan_id for scan in trash_scans)

def test_cleanup_expired_trash():

    db = DatabaseManager()

    db.initialize()

    scan_id = db.create_scan(
        "192.168.1.70",
        "NETWORK"
    )

    db.move_to_trash(scan_id)

    connection = db.connect()

    try:
        connection.execute("""
            UPDATE scan_history
            SET deleted_at = datetime('now', '-31 days')
            WHERE id = ?
        """, (scan_id,))

        connection.commit()

    finally:
        connection.close()

    deleted_count = db.cleanup_expired_trash()

    trash_scans = db.get_trash()

    assert deleted_count >= 1
    assert all(scan[0] != scan_id for scan in trash_scans)

import pytest

def test_reject_empty_target():

    db = DatabaseManager()

    db.initialize()

    with pytest.raises(ValueError):
        db.create_scan("", "NETWORK")


def test_reject_empty_scan_type():

    db = DatabaseManager()

    db.initialize()

    with pytest.raises(ValueError):
        db.create_scan("192.168.1.80", "")
