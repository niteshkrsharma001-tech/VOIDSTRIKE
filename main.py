
"""
VOID//STRIKE
Main Entry Point
"""

from core.engine import VoidStrikeEngine


def main():

    engine = VoidStrikeEngine()

    try:
        # Initialize framework
        engine.initialize()

        # Display startup banner
        engine.display_banner()

        # Start framework
        engine.start()

        # Display current status
        status = engine.get_status()

        print("\n[ SYSTEM STATUS ]")

        for key, value in status.items():
            print(f"{key.upper():12}: {value}")

        print("\n[ SYSTEM ]")
        print("VOID//STRIKE is operational.")

    except Exception:
        engine.logger.exception("Framework startup failed")

    finally:
        # Stop engine safely if it is running
        if engine.status == "RUNNING":
            engine.stop()


if __name__ == "__main__":
    main()
