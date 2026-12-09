import argparse
import os
from pathlib import Path
import shlex
import subprocess

parser = argparse.ArgumentParser(description="Run the soil reader's host math checks.")
parser.add_argument("--compiler", default="c++", help='C++ compiler command, e.g. "python -m ziglang c++"')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
output = root / ".pio" / "host-tests"
output.mkdir(parents=True, exist_ok=True)
command = shlex.split(args.compiler, posix=os.name != "nt")

tests = [
    ("ph-offset-test", "tests/ph_offset_test.cpp", "pH offset checks"),
    ("calibration-math-test", "tests/calibration_math_test.cpp", "moisture & pH calibration math checks"),
]

for name, source, label in tests:
    binary = output / (f"{name}.exe" if os.name == "nt" else name)
    subprocess.run(
        command + ["-std=c++11", "-Wall", "-Wextra", "-Werror", "-Iinclude", source, "-o", str(binary)],
        cwd=root,
        check=True,
    )
    subprocess.run([str(binary)], cwd=root, check=True)
    print(f"PASS: {label}")
