#!/usr/bin/env python3
"""Run native AX scenarios in bounded children; verify runtime and exact-PID crashes."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

SCENARIOS = ("list_reset", "table_remove_selected", "table_teardown")
COMPONENTS = ("QtCore", "QtGui", "QtWidgets", "qcocoa")

def digest(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()

def read_ips(path):
    raw = path.read_text(errors="replace")
    decoder = json.JSONDecoder()
    first, offset = decoder.raw_decode(raw)
    rest = raw[offset:].lstrip()
    return decoder.raw_decode(rest)[0] if rest else first

def exact_crash(pid, started_wall, timeout=20):
    directory = Path.home() / "Library/Logs/DiagnosticReports"
    deadline = time.monotonic() + timeout
    while True:
        candidates = sorted(directory.glob("*.ips"), key=lambda p: p.stat().st_mtime, reverse=True)[:60]
        for path in candidates:
            if path.stat().st_mtime < started_wall - 2:
                continue
            try:
                report = read_ips(path)
            except (OSError, ValueError):
                continue
            if report.get("pid") != pid:
                continue
            threads = report.get("threads", [])
            index = report.get("faultingThread", 0)
            frames = threads[index].get("frames", []) if index < len(threads) else []
            frames += report.get("lastExceptionBacktrace", [])
            names = [str(frame.get("symbol", "")) for frame in frames]
            expected = any("QMacAccessibilityElement dealloc" in name for name in names) or (
                any("QAccessibleCache::removeAccessibleElement" in name for name in names) and
                any("QAccessibleCache::deleteInterface" in name for name in names))
            return {"path": str(path), "sha256": digest(path), "pid": pid,
                    "capture_time": report.get("captureTime"), "exception": report.get("exception"),
                    "expected_ownership_frames": expected, "frames": names[:45]}
        if time.monotonic() >= deadline:
            return {"pid": pid, "expected_ownership_frames": False,
                    "error": "No fresh diagnostic report for this exact child PID within20seconds."}
        time.sleep(0.5)

def runtime_evidence(log, expected):
    loaded = None
    for line in log.splitlines():
        marker = "LOADED_RUNTIME_JSON "
        if marker in line:
            try:
                loaded = json.loads(line.split(marker, 1)[1])
            except ValueError:
                pass
    if not isinstance(loaded, dict):
        return False, {}, "Child did not report actual loaded runtime images."
    errors = []
    for name in COMPONENTS:
        item = loaded.get(name, {})
        try:
            actual = Path(item["path"]).resolve(strict=True)
            item["canonical_path"] = str(actual)
            item["sha256"] = digest(actual)
            if str(actual) != expected[name]["path"] or item["sha256"] != expected[name]["sha256"]:
                errors.append(name + " path/hash differs from the intended runtime")
            if not item.get("uuid"):
                errors.append(name + " has no loaded-image UUID")
        except (KeyError, OSError) as exc:
            errors.append(name + ": " + str(exc))
    return not errors, loaded, "; ".join(errors)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--timeout", type=float, default=40)
    parser.add_argument("--expect", choices=("baseline-failure", "pass"), default="pass")
    parser.add_argument("--platform-plugin-dir", type=Path)
    parser.add_argument("--framework-dir", type=Path)
    parser.add_argument("--expected-framework-dir", type=Path, required=True)
    parser.add_argument("--expected-cocoa-plugin", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.iterations <= 1000 or not 0 < args.timeout <= 120:
        parser.error("iterations must be1..1000; timeout must be0..120seconds")
    binary = args.binary.resolve(strict=True)
    expected = {}
    for name in COMPONENTS:
        path = args.expected_cocoa_plugin if name == "qcocoa" else args.expected_framework_dir / (name + ".framework") / name
        path = path.resolve(strict=True)
        expected[name] = {"path": str(path), "sha256": digest(path)}
    args.output_dir.mkdir(parents=True, exist_ok=False)
    environment = os.environ.copy()
    environment["QT_QPA_PLATFORM"] = "cocoa"
    if args.platform_plugin_dir:
        environment["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(args.platform_plugin_dir.resolve(strict=True))
    if args.framework_dir:
        environment["DYLD_FRAMEWORK_PATH"] = str(args.framework_dir.resolve(strict=True))
    records = []
    for scenario in SCENARIOS:
        start = time.monotonic()
        started_wall = time.time()
        stdout_path = args.output_dir / (scenario + ".stdout.log")
        stderr_path = args.output_dir / (scenario + ".stderr.log")
        timed_out = False
        command = [str(binary), "--scenario", scenario, "--iterations", str(args.iterations)]
        print("START", scenario, flush=True)
        with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
            process = subprocess.Popen(command, stdout=stdout, stderr=stderr,
                                       env=environment, start_new_session=True)
            try:
                returncode = process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    returncode = process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    returncode = process.wait(timeout=3)
        text = stderr_path.read_text(errors="replace")
        runtime_ok, loaded, runtime_error = runtime_evidence(text, expected)
        crash = exact_crash(process.pid, started_wall) if returncode < 0 and not timed_out else None
        matched = bool(runtime_ok and crash and crash.get("expected_ownership_frames"))
        record = {"scenario": scenario, "pid": process.pid, "returncode": returncode, "timed_out": timed_out,
                  "elapsed_seconds": round(time.monotonic()-start, 3), "runtime_verified": runtime_ok,
                  "runtime_error": runtime_error, "loaded_runtime": loaded,
                  "passed": runtime_ok and returncode == 0 and "SCENARIO_PASS " + scenario in text,
                  "matched_ownership_crash": matched, "crash": crash,
                  "stdout": str(stdout_path.resolve()), "stderr": str(stderr_path.resolve())}
        records.append(record)
        print("RESULT", json.dumps({key: record[key] for key in ("scenario", "pid", "returncode", "timed_out", "runtime_verified", "passed", "matched_ownership_crash")}), flush=True)
    result = {"created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "binary": str(binary), "binary_sha256": digest(binary), "expected_runtime": expected,
              "iterations": args.iterations, "per_scenario_timeout_seconds": args.timeout,
              "expectation": args.expect, "results": records}
    (args.output_dir / "results.json").write_text(json.dumps(result, indent=2)+"\n")
    # Signals from startup/dyld/other defects are not this regression. Baseline
    # requires the exact child's ownership stack AND the intended loaded runtime.
    expected_result = any(r["matched_ownership_crash"] for r in records) if args.expect == "baseline-failure" else all(r["passed"] for r in records)
    print("EXPECTATION_MET" if expected_result else "EXPECTATION_NOT_MET", args.expect, flush=True)
    return 0 if expected_result else 1

if __name__ == "__main__":
    raise SystemExit(main())
