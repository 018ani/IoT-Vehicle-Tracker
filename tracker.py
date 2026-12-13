"""Entry point for Project #54: IoT-Based Vehicle Tracking and Accident Detection System."""

from __future__ import annotations

import argparse
from pathlib import Path
import time

from app.detector import AccidentDetector, DetectionConfig
from app.server import create_server
from app.simulator import VehicleSimulator
from app.storage import TelemetryStorage


def main() -> None:
    parser = argparse.ArgumentParser(
        description="IoT-Based Vehicle Tracking and Accident Detection Server"
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind address")
    parser.add_argument("--port", type=int, default=8054, help="HTTP port (default: 8054)")
    parser.add_argument(
        "--db",
        default="data/vehicle_tracker.db",
        help="SQLite database path",
    )
    parser.add_argument(
        "--no-sim",
        action="store_true",
        help="Disable built-in vehicle simulator (use external ESP32 hardware only)",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    db_path = Path(args.db)
    if not db_path.is_absolute():
        db_path = base_dir / db_path

    storage = TelemetryStorage(db_path=db_path)
    detector = AccidentDetector(storage=storage, config=DetectionConfig())
    simulator = None if args.no_sim else VehicleSimulator(detector=detector, vehicle_id="VEH-101")

    server = create_server(
        host=args.host,
        port=args.port,
        detector=detector,
        simulator=simulator,
        web_dir=base_dir / "web",
    )

    if simulator is not None:
        simulator.start()

    print(f"Project #54 Vehicle Tracking & Accident Detection System")
    print(f"Dashboard URL : http://{args.host}:{args.port}")
    print(f"Database      : {db_path}")
    print(f"Simulator     : {'ENABLED (VEH-101)' if simulator else 'DISABLED'}")
    print("Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        if simulator is not None:
            simulator.stop()
        server.shutdown()
        server.server_close()
        storage.close()
        time.sleep(0.1)


if __name__ == "__main__":
    main()
