"""Skydiver · fast desktop QA walkthroughs with outcome checks."""
import argparse
import json
import os
from pathlib import Path
import plistlib
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
CODES = {"PASS": 0, "FAIL": 1, "BLOCKED": 2}
STEPS = """1. Start with 50, 120 and 30. Check that the total is 200.
2. Sort the amounts from high to low.
3. Undo once. Check the original order and the total.
4. Edit the first amount from 50 to 75. Expect a total of 225."""


class Blocked(Exception):
    """The action or evidence could not be confirmed."""


def check(trace):
    start = [50, 120, 30]
    checks = [
        ("Start with 50, 120 and 30 and an automatic total", "before", start),
        ("Sort amounts from high to low", "sorted", sorted(start, reverse=True)),
        ("Undo once", "undone", start),
        ("Change the first amount from 50 to 75", "edited", [75, 120, 30]),
    ]
    if not isinstance(trace, dict):
        return "BLOCKED", "The trace must be a JSON object."
    for step, key, expected in checks:
        state = trace.get(key)
        if not isinstance(state, dict):
            return "BLOCKED", f"Missing observation for step **{step}**."
        amounts, total = state.get("amounts"), state.get("total")
        if (not isinstance(amounts, list) or any(type(n) is not int for n in amounts)
                or type(total) is not int):
            return "BLOCKED", f"Incomplete observation for step **{step}**."
        if amounts != expected:
            if key == "undone":
                return "FAIL", "Undo did not restore the original amounts in their original order."
            return "BLOCKED", f"Could not confirm the setup or action for step **{step}**."
        if total != sum(expected):
            if key == "before":
                return "BLOCKED", "The initial total was already incorrect."
            return "FAIL", f"**{step}**. Expected a total of **{sum(expected)}**, observed **{total}**."
    return "PASS", "Undo restored the amounts and the next edit updated the total to 225."


def load_trace(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        raise Blocked("The JSON trace is missing or unreadable.")


def skydive(*args):
    try:
        proc = subprocess.run(["skydive", *args], capture_output=True, text=True, timeout=110)
        result = json.loads(proc.stdout)
    except FileNotFoundError:
        raise Blocked("Install Wangnov/skydive-cli and add skydive to PATH.")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise Blocked("No confirmed CLI response. Inspect the desktop before retrying.")
    if isinstance(result, dict) and proc.returncode and result.get("state") in {
            "unconfirmed", "window_unavailable", "capture_failed", "timeout"}:
        raise Blocked(f"Skydive returned {result['state']}. Inspect the desktop before retrying.")
    if not isinstance(result, dict) or proc.returncode:
        raise Blocked("Skydive did not confirm completion. Inspect the desktop before retrying.")
    return result


def preflight():
    status = skydive("status")
    if status.get("state") != "idle" or status.get("screen_access") is not True:
        raise Blocked("Check Skydive status and screen recording permission.")


def capture(bundle, task, out):
    if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", bundle):
        raise Blocked("Provide a macOS app bundle ID.")
    result = skydive("frame", bundle, task)
    path = result.get("path")
    if (result.get("state") != "frame_ready" or result.get("target") != bundle
            or not isinstance(path, str) or not Path(path).is_file()):
        raise Blocked("Window capture unavailable. Inspect the desktop before retrying.")
    with open(path, "rb") as png:
        if png.read(8) != b"\x89PNG\r\n\x1a\n":
            raise Blocked("The captured frame is invalid.")
    shutil.copyfile(path, out / "frame.png")


def lab(out, fixed):
    preflight()
    trace = out / "trace.json"
    tag = secrets.token_hex(2).upper()
    bundle = "dev.skydiver.Lab.run" + tag
    with tempfile.TemporaryDirectory() as tmp:
        contents = Path(tmp) / "Skydiver Lab.app" / "Contents"
        binary = contents / "MacOS" / "SkydiverLab"
        binary.parent.mkdir(parents=True)
        info = dict(CFBundleExecutable=binary.name, CFBundleIdentifier=bundle,
                    CFBundleName="Skydiver Lab", CFBundlePackageType="APPL")
        (contents / "Info.plist").write_bytes(plistlib.dumps(info))
        subprocess.run(["swiftc", str(HERE / "Lab.swift"), "-o", str(binary)], check=True)
        subprocess.run(["/usr/bin/open", "-n", str(contents.parent), "--args",
                        str(trace), "fixed" if fixed else "stale", tag], check=True)
        deadline = time.monotonic() + 8
        while not trace.exists():
            if time.monotonic() > deadline:
                raise Blocked("The local test window did not start.")
            time.sleep(0.05)
        task = (f"Use only the Skydiver Lab {tag} window. Click the three buttons in order: "
                "1. Sort, 2. Undo, 3. Edit 50 to 75. Click each once. "
                "Stop if that window is missing. Do not use other windows or shortcuts.")
        capture(bundle, task, out)
        return check(load_trace(trace))


def run(args, out):
    if args.file is not None and os.path.lexists(args.file):
        raise Blocked("Expected a new output file. The selected path already exists.")
    preflight()
    capture(args.bundle, args.task, out)
    if args.file is None:
        raise Blocked("Frame saved for manual review. No independent outcome check was provided.")
    if args.file.is_symlink() or not args.file.is_file():
        raise Blocked("The new output file was not observed.")
    try:
        content = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise Blocked("Could not read the new file as UTF-8.")
    if content != args.equals:
        return "FAIL", "The new file differs from the expected text."
    return "PASS", "The new file matches the expected text."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("demo", "Replay a synthetic trace offline."),
                             ("live", "Let Skydive operate a temporary Mac test window.")]:
        cmd = commands.add_parser(name, help=help_text)
        cmd.add_argument("--fixed", action="store_true", help="Use the corrected example.")
    commands.add_parser("check", help="Check a sort/undo trace.").add_argument("trace", type=Path)
    custom = commands.add_parser("run", help="Send one Mac walkthrough to Skydive.")
    custom.add_argument("bundle")
    custom.add_argument("task")
    custom.add_argument("--file", type=Path, help="New UTF-8 file to verify after the step.")
    custom.add_argument("--equals", help="Expected exact text of the new file.")
    args = parser.parse_args()
    if args.command == "run" and (args.file is None) != (args.equals is None):
        parser.error("--file and --equals must be used together")

    started = time.monotonic()
    out = None
    steps = STEPS
    mode = args.command
    if mode in ("demo", "live"):
        mode += " / " + ("fixed" if args.fixed else "seeded bug")
    if args.command == "run":
        steps = "Requested step\n\n" + "\n".join("    " + line for line in args.task.splitlines())
    try:
        if args.command in ("demo", "check"):
            path = args.trace if args.command == "check" else HERE.parent / "examples" / (
                "healthy.json" if args.fixed else "stale.json")
            verdict, detail = check(load_trace(path))
        else:
            root = Path.home() / ".skydiver" / "runs"
            root.mkdir(parents=True, exist_ok=True, mode=0o700)
            out = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=root))
            verdict, detail = lab(out, args.fixed) if args.command == "live" else run(args, out)
    except Blocked as error:
        verdict, detail = "BLOCKED", str(error)
    except (OSError, subprocess.SubprocessError):
        verdict, detail = "BLOCKED", "Check local permissions, files and required tools."

    seconds = time.monotonic() - started
    report = (f"# {verdict} · Skydiver\n\n{detail}\n\n"
              f"Mode · {mode} · {seconds:.3f} s\n\n{steps}\n")
    if out:
        if (out / "frame.png").exists():
            report += "\n[Final window](frame.png)\n"
        if (out / "trace.json").exists():
            report += "\n[Observed values](trace.json)\n"
        (out / "report.md").write_text(report, encoding="utf-8")
        print(out / "report.md", file=sys.stderr)
    print(report)
    return CODES[verdict]


if __name__ == "__main__":
    sys.exit(main())
