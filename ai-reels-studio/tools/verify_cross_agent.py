"""Offline cross-agent verification using the studio's existing test commands."""
import argparse
import csv
import json
import os
import runpy
import tempfile
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="Optional path for a JSON report")
    args = parser.parse_args()
    clause = (ROOT / "CLAUDE.md").read_text(encoding="utf-8-sig")
    routes = (ROOT / "AGENTS.md").read_text(encoding="utf-8-sig")
    compatibility = ROOT / "review/cross-agent/SKILL_COMPATIBILITY_MATRIX.csv"
    with compatibility.open(encoding="utf-8", newline="") as stream:
        names = [row["name"] for row in csv.DictReader(stream)]
    locked = json.loads((ROOT / "skills-lock.json").read_text(encoding="utf-8-sig"))["skills"]
    results = {
        "shared_import": "PASS" if clause.splitlines().count("@AGENTS.md") == 1 and not re.search(r"(?m)^@CLAUDE.md", routes) else "FAIL",
        "compatibility_inventory": "PASS" if sorted(names) == sorted(locked) else "FAIL",
    }
    commands = {
        "canonical_integrity": [sys.executable, "-B", "-m", "unittest", "tests.test_skills_integrity", "-q"],
        "claude_sync": [sys.executable, "-B", "tools/sync_claude_skills.py"],
        "security_fixtures": [sys.executable, "-B", "-m", "unittest", "tests.test_provider_boundary", "-q"],
        "python_regression": [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-q"],
        "typescript": ["node", "node_modules/typescript/bin/tsc", "--noEmit"],
        "eslint": ["node", "node_modules/eslint/bin/eslint.js", "src", "--ext", ".ts,.tsx"],
        "motion_preflight": ["node", "tools/lint-motion.mjs", "production/scene-manifest.json", "src"],
    }
    for name, command in commands.items():
        try:
            if os.environ.get("VIDEO_RESET_GUARD_ACTIVE") == "1":
                run = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=180)
            else:
                location = Path(os.environ.get("VIDEO_STORAGE_MANAGER_HOME", r"D:\Video maker"))
                helper = runpy.run_path(str(location / "core-baseline/operations.py"))
                control = location / "temp"
                if helper["linked"](control):
                    raise ValueError("Verification temporary root is linked.")
                with tempfile.TemporaryDirectory(prefix="shyam-offline-verification-", dir=control) as scratch:
                    run = subprocess.run(command, cwd=ROOT, env=helper["offline_env"](Path(scratch)),
                                         capture_output=True, timeout=180)
            results[name] = {"status": "PASS" if run.returncode == 0 else "FAIL", "exit_code": run.returncode, "command": command}
        except (OSError, subprocess.TimeoutExpired) as error:
            results[name] = {"status": "BLOCKED", "error": type(error).__name__, "command": command}
    failed = any((result["status"] if isinstance(result, dict) else result) != "PASS" for result in results.values())
    results["readiness"] = {
        "offline": "FAIL" if failed else "PASS",
        "authorized_synthesis": "BLOCKED",
        "runtime_activation": "BLOCKED",
        "agent_native_security": "NOT_VERIFIED",
        "media_recovery": "NOT_VERIFIED",
    }
    report = json.dumps(results, indent=2) + "\n"
    print(report, end="")
    if args.json:
        with args.json.open("x", encoding="utf-8") as stream:
            stream.write(report)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
