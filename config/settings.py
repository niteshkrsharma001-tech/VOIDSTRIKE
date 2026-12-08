
"""
VOID//STRIKE
Central Configuration Manager
"""

from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent


# Framework Information
APP_NAME = "VOID//STRIKE"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Authorized Red Team & Security Assessment Framework"


# Directory Configuration
LOG_DIR = BASE_DIR / "logs"
REPORT_DIR = BASE_DIR / "reports"
DATABASE_DIR = BASE_DIR / "database"


# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = LOG_DIR / "voidstrike.log"


# Security Configuration
SAFE_MODE = True
REQUIRE_AUTHORIZATION = True
ALLOW_DESTRUCTIVE_TESTS = False


# Framework Configuration
DEBUG_MODE = False


# Database Configuration
DATABASE_FILE = DATABASE_DIR / "voidstrike.db"

# Trash Configuration
TRASH_RETENTION_DAYS = 30