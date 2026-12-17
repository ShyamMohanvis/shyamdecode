from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
packs_dir = STUDIO.parent / "scratch_motion_skills" / "packs"
all_skills = []

# Exclude packs that are marketing/freelance business or image generation
excluded_packs = {"freelance-motion-skills", "ad-video-skills", "ecommerce-video-skills"}

for pack_dir in sorted(packs_dir.iterdir()):
    if not pack_dir.is_dir() or pack_dir.name in excluded_packs:
        continue
    s_dir = pack_dir / "skills"
    if not s_dir.exists():
        continue
    for sk in sorted(s_dir.iterdir()):
        if not sk.is_dir():
            continue
        md = sk / "SKILL.md"
        if not md.exists():
            continue
        
        lines = md.read_text(encoding="utf-8").splitlines()
        fm = {}
        if lines and lines[0].strip() == "---":
            for line in lines[1:30]:
                if line.strip() == "---":
                    break
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip().strip("\"'")
        
        all_skills.append({
            "pack": pack_dir.name,
            "folder": sk.name,
            "fm_name": fm.get("name", sk.name),
            "desc": fm.get("description", "")[:70],
            "path": sk
        })

print(f"Total pure animation code skills found: {len(all_skills)}")
for s in all_skills:
    print(f"{s['folder']:<28} | {s['fm_name']:<28} | {s['pack']}")
