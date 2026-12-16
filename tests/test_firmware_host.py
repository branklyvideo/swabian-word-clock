"""Compile the firmware's pure-logic modules with the tests in firmware/test and run them on the PC."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "firmware" / "wordclock" / "src"
TEST = ROOT / "firmware" / "test"


def test_host_tests(tmp_path):
    sources = sorted((SRC / "core").glob("*.cpp")) + sorted(TEST.glob("*.cpp"))
    exe = tmp_path / ("host_tests.exe" if os.name == "nt" else "host_tests")
    build = subprocess.run(
        [sys.executable, "-m", "ziglang", "c++", "-std=c++17", "-O1", "-Wall", "-Werror",
         "-I", str(SRC), "-I", str(TEST), "-o", str(exe), *map(str, sources)],
        capture_output=True, text=True)
    assert build.returncode == 0, build.stdout + build.stderr
    env = dict(os.environ, WORDS_GOLDEN=str(TEST / "golden_words.txt"))
    run = subprocess.run([str(exe)], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert run.returncode == 0, run.stdout + run.stderr
