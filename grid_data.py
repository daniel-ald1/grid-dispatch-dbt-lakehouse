"""Generate deterministic quarter-hour inputs for a three-zone grid."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ZONES = {"Coast": (85, 22), "Metro": (25, 55), "Valley": (55, 37)}
START = datetime(2025, 7, 1)
INTERVALS = 7 * 96


def generate(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    rng = random.Random(42)
    fields = ["interval_start", "zone", "available_mw", "forecast_mw", "export_limit_mw"]
    with (directory / "telemetry.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        for step in range(INTERVALS):
            timestamp = START + timedelta(minutes=15 * step)
            hour = timestamp.hour
            for zone, (renewable, load) in ZONES.items():
                solar = max(0, 6 - abs(hour - 12)) * 5
                export_limit = 10 if 11 <= hour < 15 else 30
                writer.writerow([
                    timestamp.isoformat(sep=" "), zone, renewable + solar + rng.randint(-8, 8),
                    load + rng.randint(-5, 5), export_limit,
                ])
    with (directory / "tariffs.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["zone", "valid_from", "valid_to", "rate_per_mwh"])
        for zone, rate in zip(ZONES, (35, 60, 45)):
            writer.writerow([zone, "2025-07-01", "2025-07-04", rate])
            writer.writerow([zone, "2025-07-04", "", rate + 5])


if __name__ == "__main__":
    generate(Path("data"))
