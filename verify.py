"""Rebuild the local dataset and run the SQL and Python checks."""
import subprocess
import sys
import sysconfig
from pathlib import Path

from grid_data import generate


def main() -> None:
    generate(Path("data"))
    dbt = Path(sysconfig.get_path("scripts")) / ("dbt.exe" if sys.platform == "win32" else "dbt")
    subprocess.run(
        [dbt, "--no-use-colors", "--no-send-anonymous-usage-stats", "build", "--profiles-dir", "."],
        check=True,
    )
    subprocess.run([sys.executable, "-m", "pytest", "-q"], check=True)


if __name__ == "__main__":
    main()
