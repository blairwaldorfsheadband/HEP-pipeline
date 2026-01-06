# run_pipeline.py
# Runner script for HEP pipeline
# Runs 00 -> 01 sequentially and stops on error

# to run paste: python hep_pipeline.py 028_baseline.bdf

import subprocess
import sys

PIPELINE_STEPS = [
    "0.1_plugin_check.py",
    "01_early_preprocessing.py",
    "02_auto_bad_channels.py",
    "03_ica_clean.py",
    "04_create_hep.py",
]

def run_step(script_name: str, bdf_filename: str):
    print("\n" + "=" * 60)
    print(f"Running: {script_name}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, script_name, bdf_filename],
        check=False
    )

    if result.returncode != 0:
        print(f"\n Pipeline stopped: {script_name} failed.")
        sys.exit(result.returncode)

    print(f" Finished: {script_name}")

def main() -> None:
    # Expect exactly one argument: the BDF filename
    if len(sys.argv) != 2:
        print("Usage: python 0_pipeline.py <bdf_filename>")
        print("Example: python 0_pipeline.py 028_baseline.bdf")
        sys.exit(1)

    bdf_filename = sys.argv[1]

    print("\n🫀 Starting HEP pipeline\n")

    bdf_filename = sys.argv[1]

    for step in PIPELINE_STEPS:
        run_step(step, bdf_filename)

    print("\n🎉 Pipeline completed successfully.")

if __name__ == "__main__":
    main()
