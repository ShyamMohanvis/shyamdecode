import hashlib
import json
import os
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
SKILLS_DIR = STUDIO / ".agents" / "skills"
LOCK_FILE = STUDIO / "skills-lock.json"

def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    fm_raw = parts[1]
    res = {}
    current_key = None
    current_val_lines = []

    for raw_line in fm_raw.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if not raw_line.startswith(" ") and not raw_line.startswith("\t") and ":" in raw_line:
            if current_key:
                val = " ".join(v for v in current_val_lines if v).strip().strip('"').strip("'")
                res[current_key] = val
            k, val_part = raw_line.split(":", 1)
            current_key = k.strip()
            val_part = val_part.strip()
            if val_part in (">", ">-", "|", "|-"):
                current_val_lines = []
            elif val_part:
                current_val_lines = [val_part]
            else:
                current_val_lines = []
        else:
            if current_key:
                current_val_lines.append(line)

    if current_key:
        val = " ".join(v for v in current_val_lines if v).strip().strip('"').strip("'")
        res[current_key] = val

    return res

def compute_folder_hash(folder: Path) -> str:
    h = hashlib.sha256()
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in sorted(dirs) if d not in {".git", "__pycache__", "node_modules", ".pytest_cache"}]
        for fname in sorted(files):
            if fname.endswith(".pyc") or fname == ".DS_Store":
                continue
            fpath = Path(root) / fname
            rel = fpath.relative_to(folder).as_posix()
            h.update(rel.encode("utf-8"))
            try:
                raw = fpath.read_bytes()
                if fpath.suffix.lower() in {".md", ".py", ".json", ".txt", ".js", ".mjs", ".ts", ".tsx", ".css", ".html", ".yml", ".yaml", ".sh", ".ps1"}:
                    raw = raw.replace(b"\r\n", b"\n")
                h.update(raw)
            except Exception:
                pass
    return h.hexdigest()

def audit():
    print(f"Auditing skills in {SKILLS_DIR}...")
    issues = []
    audited = {}
    
    for skill_folder in sorted(SKILLS_DIR.iterdir()):
        if not skill_folder.is_dir():
            continue
        skill_name = skill_folder.name
        skill_md = skill_folder / "SKILL.md"
        
        if not skill_md.exists():
            issues.append(f"{skill_name}: MISSING SKILL.md")
            continue
            
        content = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)
        
        if not fm.get("name"):
            issues.append(f"{skill_name}: missing or invalid 'name' in frontmatter")
        if not fm.get("description"):
            issues.append(f"{skill_name}: missing or invalid 'description' in frontmatter")
            
        f_hash = compute_folder_hash(skill_folder)
        audited[skill_name] = {
            "name": fm.get("name", skill_name),
            "description": fm.get("description", ""),
            "hash": f_hash
        }
        
    print(f"Total skills audited: {len(audited)}")
    print(f"Total issues detected: {len(issues)}")
    for iss in issues:
        print("  ->", iss)
        
    lock_data = {
        "version": 3,
        "skills_count": len(audited),
        "skills": {}
    }
    for s_name, s_info in audited.items():
        desc = s_info["description"]
        if len(desc) > 120:
            desc = desc[:117] + "..."
        lock_data["skills"][s_name] = {
            "name": s_info["name"],
            "computedHash": s_info["hash"],
            "description": desc
        }
    
    LOCK_FILE.write_text(json.dumps(lock_data, indent=2), encoding="utf-8")
    print(f"Updated {LOCK_FILE.name} with all {len(audited)} skills.")
    return audited, issues

if __name__ == "__main__":
    audit()
