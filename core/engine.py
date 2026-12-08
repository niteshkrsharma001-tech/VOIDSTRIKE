
"""
VOID//STRIKE
Core Engine
"""

from datetime import datetime

from core.logger import get_logger
from config import settings
from modules.validation.config_validator import validate_config


class VoidStrikeEngine:

    def __init__(self):
        self.name = settings.APP_NAME
        self.version = settings.APP_VERSION
        self.status = "CREATED"

        self.start_time = None
        self.stop_time = None

        self.logger = get_logger(self.name)
        self.logger.info("Engine object created")

    def initialize(self):

        if self.status != "CREATED":
            self.logger.warning("Engine initialization skipped")
            return

        try:
            self.logger.info(f"Initializing {self.name}...")

            # Validate framework configuration
            validation = validate_config()

            if not validation["valid"]:
                for error in validation["errors"]:
                    self.logger.error(error)

                raise ValueError("Configuration validation failed")

            self.logger.info("Configuration validation passed")

            # Update engine state
            self.start_time = datetime.now()
            self.status = "INITIALIZED"

            self.logger.info("Engine initialized successfully")

        except Exception:
            self.status = "FAILED"
            self.logger.exception("Engine initialization failed")
            raise

    def start(self):

        if self.status != "INITIALIZED":
            self.logger.warning("Engine cannot start in current state")
            return

        self.status = "RUNNING"
        self.logger.info(f"{self.name} engine is now running")

    def stop(self):

        if self.status != "RUNNING":
            self.logger.warning("Engine is not running")
            return

        self.status = "STOPPED"
        self.stop_time = datetime.now()

        self.logger.info(f"{self.name} engine stopped")

    def get_status(self):

        return {
            "name": self.name,
            "version": self.version,
            "status": self.status,
            "started_at": (
                self.start_time.strftime("%Y-%m-%d %H:%M:%S")
                if self.start_time else None
            ),
            "stopped_at": (
                self.stop_time.strftime("%Y-%m-%d %H:%M:%S")
                if self.stop_time else None
            )
        }

    def display_banner(self):

        print("=" * 55)
        print("       VOID//STRIKE — RED TEAM FRAMEWORK")
        print("       HUNT THE UNKNOWN. EXPOSE THE INVISIBLE.")
        print("=" * 55)
        print(f"Version : {self.version}")
        print(f"Status  : {self.status}")
        print("=" * 55)

        self.logger.info("Startup banner displayed")
