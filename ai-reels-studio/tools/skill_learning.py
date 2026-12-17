"""Local incident bookkeeping and narrowly scoped mirror maintenance."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from scripts.audit_and_fix_skills import compute_folder_hash
from tools.sync_claude_skills import SKILLS, tree_hash

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("skill", "routing", "code", "tool", "dependency", "input", "external")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid_hash(value):
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("Expected a SHA-256 digest.")
    return value


def atomic_write(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def writer(directory):
    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / ".writer"
    lock.mkdir()
    try:
        yield
    finally:
        lock.rmdir()


def record(directory, kind, signature=None, *, evidence=None, session=None, candidate=None, blocked=False):
    """Record hashes only. A stable signature identifies the same root cause."""
    if signature is None:
        return "NO_CHANGE"
    if kind not in KINDS:
        raise ValueError("Unknown incident category.")
    signature, evidence = valid_hash(signature), valid_hash(evidence or "")
    if candidate:
        candidate, session = valid_hash(candidate), valid_hash(session or "")
    with writer(directory):
        path = directory / (signature + ".json")
        records = [json.loads(p.read_text(encoding="utf-8")) for p in directory.glob("*.json")]
        item = next((r for r in records if r["signature"] == signature), None)
        if item and item["evidence"] == evidence and item["status"] == "BLOCKED":
            return "BLOCKED"
        if item and item["evidence"] == evidence and not candidate:
            return "NO_CHANGE"
        if item is None:
            item = {"signature": signature, "kind": kind, "attempts": [], "observations": []}
        attempts = item["attempts"]
        if candidate and not blocked:
            session_total = sum(a["session"] == session for r in records for a in r["attempts"])
            if len(attempts) >= 2 or session_total >= 2 or any(a["candidate"] == candidate for a in attempts):
                return "BLOCKED"
            attempts.append({"candidate": candidate, "session": session})
        status = "BLOCKED" if blocked else "PROPOSED"
        item["observations"].append({"evidence": evidence, "status": status})
        item.update(evidence=evidence, status=status)
        atomic_write(path, (json.dumps(item, indent=2) + "\n").encode())
        return status


def restore_mirror_file(root, skill, relative, expected, validate, *, authorized=False):
    """Restore one stale, existing mirror file from its verified canonical bytes."""
    if not authorized or skill not in SKILLS or skill in {"shyam-self-improving", "shyam-self-repairing"}:
        raise PermissionError("Explicit scoped maintenance authorization required.")
    relative = Path(relative)
    if relative.is_absolute() or relative.drive or ".." in relative.parts or not relative.parts:
        raise ValueError("Expected a package-relative path.")
    source = root / ".agents/skills" / skill
    target = root / ".claude/skills" / skill
    for leaf in (source / relative, target / relative):
        for path in (leaf, *leaf.parents):
            if path == root:
                break
            if path.is_symlink() or path.is_junction():
                raise ValueError("Linked package paths are outside maintenance scope.")
    lock = json.loads((root / "skills-lock.json").read_text(encoding="utf-8"))["skills"][skill]
    if compute_folder_hash(source) != lock["computedHash"]:
        raise ValueError("Unknown canonical drift.")
    canonical = source / relative
    mirror = target / relative
    before, after = mirror.read_bytes(), canonical.read_bytes()
    if digest(before) != valid_hash(expected):
        raise ValueError("Mirror preimage changed.")
    if before == after:
        return "NO_CHANGE"
    with writer(root / "review/skill-learning/incidents"):
        if mirror.read_bytes() != before or compute_folder_hash(source) != lock["computedHash"]:
            raise ValueError("Concurrent package modification.")
        atomic_write(mirror, after)
        try:
            if tree_hash(source) != tree_hash(target) or not validate():
                raise ValueError("Mirror validation failed.")
        except Exception:
            if mirror.read_bytes() != after:
                raise RuntimeError("Concurrent edit prevented rollback.")
            atomic_write(mirror, before)
            if mirror.read_bytes() != before:
                raise RuntimeError("Rollback verification failed.")
            return "ROLLED_BACK"
    return "APPLIED"


def lesson_bucket(root, category, skill, context):
    for value in (category, skill, context):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", value):
            raise ValueError("Scope values must be lowercase slugs.")
    directory = root / "review/skill-learning/lessons"
    return directory / (digest("|".join((category, skill, context)).encode()) + ".json")


def skill_version(root, skill):
    lock = json.loads((root / "skills-lock.json").read_text(encoding="utf-8"))["skills"]
    if skill not in lock:
        raise ValueError("Unknown canonical skill.")
    return compute_folder_hash(root / ".agents/skills" / skill)


def save_lesson(root, category, skill, context, defect, signature, check, validation, status):
    """Index a reviewed workflow check. Records never confer approval to edit."""
    if defect not in KINDS or status not in {"VALIDATED", "REJECTED", "OBSOLETE"}:
        raise ValueError("Invalid defect or review status.")
    signature, validation = valid_hash(signature), valid_hash(validation)
    check = " ".join(check.split())
    if not check or len(check) > 400:
        raise ValueError("Supply a short, sanitized workflow check.")
    journal = root / "review/skill-learning/incidents" / (signature + ".json")
    incident = json.loads(journal.read_text(encoding="utf-8"))
    if incident["kind"] != defect or incident["status"] != "PROPOSED" or not incident["attempts"]:
        raise ValueError("A recorded candidate for this defect is required.")
    version = skill_version(root, skill)
    locked = json.loads((root / "skills-lock.json").read_text(encoding="utf-8"))["skills"][skill]
    if version != locked["computedHash"]:
        raise ValueError("Unknown canonical drift.")
    path = lesson_bucket(root, category, skill, context)
    key = digest((defect + "|" + check.casefold()).encode())
    with writer(path.parent):
        rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        rows[key] = dict(category=category, skill=skill, context=context, defect=defect,
                         check=check, version=version, status=status, incident=signature,
                         candidate=incident["attempts"][-1]["candidate"],
                         evidence=incident["evidence"], validation=validation)
        atomic_write(path, (json.dumps(rows, indent=2) + "\n").encode())
    return status


def retrieve_lessons(root, category, skill, context, defect=None):
    """Read only one relevant scope and return at most five current checks."""
    if defect is not None and defect not in KINDS:
        raise ValueError("Unknown defect category.")
    path = lesson_bucket(root, category, skill, context)
    if not path.is_file():
        return []
    version = skill_version(root, skill)
    incidents = root / "review/skill-learning/incidents"
    found = []
    rows = json.loads(path.read_text(encoding="utf-8"))
    for row in reversed(list(rows.values())):
        if row["status"] != "VALIDATED" or row["version"] != version or (defect and defect != row["defect"]):
            continue
        journal = incidents / (valid_hash(row["incident"]) + ".json")
        if not journal.is_file():
            continue
        incident = json.loads(journal.read_text(encoding="utf-8"))
        if (incident["status"] == "PROPOSED" and incident["evidence"] == row["evidence"]
                and incident["attempts"] and incident["attempts"][-1]["candidate"] == row["candidate"]):
            found.append(row)
        if len(found) == 5:
            break
    return found


def main():
    if len(os.sys.argv) > 1 and os.sys.argv[1] in {"retrieve", "lesson"}:
        command = os.sys.argv[1]
        parser = argparse.ArgumentParser(description=__doc__)
        for field in ("category", "skill", "context"):
            parser.add_argument(field)
        if command == "retrieve":
            parser.add_argument("--defect", choices=KINDS)
        else:
            for field in ("defect", "signature", "check", "validation", "status"):
                parser.add_argument(field)
        args = vars(parser.parse_args(os.sys.argv[2:]))
        result = (retrieve_lessons if command == "retrieve" else save_lesson)(ROOT, **args)
        print(json.dumps(result, indent=2))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument("--signature")
    parser.add_argument("--evidence")
    parser.add_argument("--session")
    parser.add_argument("--candidate")
    parser.add_argument("--blocked", action="store_true")
    args = parser.parse_args()
    print(record(ROOT / "review/skill-learning/incidents", **vars(args)))


if __name__ == "__main__":
    main()
