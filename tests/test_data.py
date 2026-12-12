import csv

from grid_data import INTERVALS, ZONES, generate


def test_input_is_repeatable_and_has_one_row_per_interval_and_zone(tmp_path):
    generate(tmp_path)
    path = tmp_path / "telemetry.csv"
    original = path.read_bytes()
    generate(tmp_path)
    assert path.read_bytes() == original
    with path.open(newline="", encoding="utf-8") as handle:
        keys = {(row["interval_start"], row["zone"]) for row in csv.DictReader(handle)}
    assert len(keys) == INTERVALS * len(ZONES)
