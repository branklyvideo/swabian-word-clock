"""Build, flash and release the word clock firmware.

    python firmware/tools/fw.py compile [--hwtest] [--test-piece] [--dev-cap] [--crash-test] [--dcf-inject] [--soak]
    python firmware/tools/fw.py upload --port COM5      first flash over USB (writes the partition table)
    python firmware/tools/fw.py upload --ip 192.168.4.1 over WiFi, through the clock's upload page
    python firmware/tools/fw.py monitor --port COM5
    python firmware/tools/fw.py release [--local]       tag v<version>; --local also publishes from this PC
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKETCH = ROOT / "firmware" / "wordclock"
OUT = ROOT / "out" / "fw"
BUILD = OUT / "build"
FQBN = "esp32:esp32:nologo_esp32c3_super_mini"
MAX_APP = 1966080  # one 0x1E0000 app slot of partitions.csv (min_spiffs)
FLAGS = {"test_piece": "WORDCLOCK_TEST_PIECE", "dev_cap": "WORDCLOCK_DEV_CAP", "hwtest": "WORDCLOCK_HWTEST",
         "crash_test": "WORDCLOCK_CRASH_TEST", "dcf_inject": "WORDCLOCK_DCF_INJECT", "soak": "WORDCLOCK_SOAK"}


def cli() -> str:
    if os.environ.get("ARDUINO_CLI"):
        return os.environ["ARDUINO_CLI"]
    local = ROOT / ".tools" / "arduino-cli" / ("arduino-cli.exe" if os.name == "nt" else "arduino-cli")
    if local.exists():
        return str(local)
    found = shutil.which("arduino-cli")
    if not found:
        sys.exit("arduino-cli not found: see Task 1 of the firmware plan")
    return found


def version() -> str:
    text = (SKETCH / "src" / "app" / "version_info.h").read_text(encoding="utf-8")
    return re.search(r'#define WORDCLOCK_VERSION "([^"]+)"', text).group(1)


def run(cmd: list[str], **kw) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def compile_(a) -> None:
    defines = [f"-D{name}=1" for key, name in FLAGS.items() if getattr(a, key, False)]
    cmd = [cli(), "compile", "--fqbn", FQBN, "--output-dir", str(BUILD),
           "--build-property", f"upload.maximum_size={MAX_APP}", "--warnings", "default"]
    if defines:
        cmd += ["--build-property", "compiler.cpp.extra_flags=" + " ".join(defines)]
    run(cmd + [str(SKETCH)])
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BUILD / "wordclock.ino.bin", OUT / "firmware.bin")
    (OUT / "version.txt").write_text(version() + "\n", encoding="utf-8", newline="\n")
    print(f"firmware.bin {(OUT / 'firmware.bin').stat().st_size} bytes, version {version()}")


def upload(a) -> None:
    if a.port:
        run([cli(), "upload", "--fqbn", FQBN, "--input-dir", str(BUILD), "--port", a.port, str(SKETCH)])
        return
    data = (OUT / "firmware.bin").read_bytes()
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"firmware\"; filename=\"firmware.bin\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"http://{a.ip}/update", data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        print(r.status, r.read().decode(errors="replace"))


def monitor(a) -> None:
    run([cli(), "monitor", "--port", a.port, "--config", "baudrate=115200"])


def release(a) -> None:
    if subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, cwd=ROOT).stdout.strip():
        sys.exit("the working tree is not clean")
    tag = "v" + version()
    run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    compile_(argparse.Namespace())
    run(["git", "tag", tag], cwd=ROOT)
    run(["git", "push", "origin", tag], cwd=ROOT)
    if a.local:
        run(["gh", "release", "create", tag, str(OUT / "firmware.bin"), str(OUT / "version.txt"),
             "--title", tag, "--notes", f"Firmware {tag}"], cwd=ROOT)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="fw.py")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compile")
    for key in FLAGS:
        c.add_argument("--" + key.replace("_", "-"), dest=key, action="store_true")
    c.set_defaults(func=compile_)
    u = sub.add_parser("upload")
    g = u.add_mutually_exclusive_group(required=True)
    g.add_argument("--port")
    g.add_argument("--ip")
    u.set_defaults(func=upload)
    m = sub.add_parser("monitor")
    m.add_argument("--port", required=True)
    m.set_defaults(func=monitor)
    r = sub.add_parser("release")
    r.add_argument("--local", action="store_true")
    r.set_defaults(func=release)
    a = p.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
