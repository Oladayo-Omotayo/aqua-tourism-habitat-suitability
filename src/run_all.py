"""Run the full pipeline: climate download -> AHP -> suitability -> SQL
-> figures. The climate step uses the cached CSV in results/ if the NASA
POWER API is unreachable."""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
STEPS = ["download_climate.py", "ahp.py", "suitability.py",
         "sql_analysis.py", "make_figures.py"]

if __name__ == "__main__":
    for step in STEPS:
        print(f"\n=== {step} ===")
        subprocess.run([sys.executable, str(SRC / step)], check=True)
    print("\nAll steps complete. See results/ and figures/.")
