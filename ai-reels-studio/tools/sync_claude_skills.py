"""Synchronize approved Shyam skills from .agents/skills to Claude Code."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path


SKILLS = (
    "shyam-reels-scripting",
    "shyam-audio-editor",
    "shyam-motion-director",
    "shyam-reference-motion",
    "shyam-release-gate",
    "shyam-sound-qa",
    "shyam-visual-qa",
    "shyam-self-improving",
    "shyam-self-repairing",
)
MANIFEST = Path("review/cross-agent/CLAUDE_SKILL_SYNC_MANIFEST.json")


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hash(folder: Path) -> dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): file_hash(path)
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--apply", action="store_true", help="Copy canonical skills into .claude/skills")
    args = parser.parse_args()
    root = args.project_root.resolve()
    manifest_path = root / MANIFEST
    results = []
    for name in SKILLS:
        source = root / ".agents" / "skills" / name
        target = root / ".claude" / "skills" / name
        source_files = tree_hash(source)
        if "SKILL.md" not in source_files:
            print(f"FAIL missing canonical SKILL.md: {name}")
            return 1
        if args.apply and tree_hash(target) != source_files:
            target.parent.mkdir(parents=True, exist_ok=True)
            staging = target.with_name(target.name + ".sync-tmp")
            if staging.exists():
                shutil.rmtree(staging)
            shutil.copytree(source, staging)
            if target.exists():
                shutil.rmtree(target)
            staging.replace(target)
        target_files = tree_hash(target) if target.exists() else {}
        results.append({
            "name": name,
            "canonical": f".agents/skills/{name}",
            "claude": f".claude/skills/{name}",
            "canonical_files": source_files,
            "claude_files": target_files,
            "status": "PASS" if source_files == target_files else "DRIFT",
        })
    manifest = {
        "schema_version": 1,
        "canonical_root": ".agents/skills",
        "generated_root": ".claude/skills",
        "mode": "apply" if args.apply else "check",
        "skills": results,
    }
    if args.apply:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    failed = [item["name"] for item in results if item["status"] != "PASS"]
    print(f"Claude skill sync: {len(results) - len(failed)}/{len(results)} PASS")
    if failed:
        print("Drift or missing packages: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
