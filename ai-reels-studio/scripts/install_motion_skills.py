import os
import shutil
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
STUDIO_SKILLS = STUDIO / ".agents" / "skills"
GLOBAL_SKILLS = Path(r"C:\Users\SHYAM MOHAN\.gemini\config\skills")
PACKS_DIR = STUDIO.parent / "scratch_motion_skills" / "packs"

EXCLUDED_PACKS = {"freelance-motion-skills", "ad-video-skills", "ecommerce-video-skills"}

def install():
    installed = []
    
    for pack_dir in sorted(PACKS_DIR.iterdir()):
        if not pack_dir.is_dir() or pack_dir.name in EXCLUDED_PACKS:
            continue
        skills_subdir = pack_dir / "skills"
        if not skills_subdir.exists():
            continue
            
        for skill_folder in sorted(skills_subdir.iterdir()):
            if not skill_folder.is_dir():
                continue
            skill_md = skill_folder / "SKILL.md"
            if not skill_md.exists():
                continue
                
            skill_name = skill_folder.name
            # Resolve collision for lower-thirds
            if pack_dir.name == "lower-thirds-skills" and skill_name == "lower-thirds":
                target_name = "lower-thirds-transparent"
            else:
                target_name = skill_name
                
            dest_studio = STUDIO_SKILLS / target_name
            dest_global = GLOBAL_SKILLS / target_name
            
            # Copy to studio
            if dest_studio.exists():
                shutil.rmtree(dest_studio)
            shutil.copytree(skill_folder, dest_studio)
            
            # Copy to global
            if dest_global.exists():
                shutil.rmtree(dest_global)
            shutil.copytree(skill_folder, dest_global)
            
            # If renamed, update SKILL.md frontmatter name
            if target_name != skill_name:
                for target_dest in [dest_studio, dest_global]:
                    target_md = target_dest / "SKILL.md"
                    content = target_md.read_text(encoding="utf-8")
                    content = content.replace("name: lower-thirds", "name: lower-thirds-transparent", 1)
                    target_md.write_text(content, encoding="utf-8")
                    
            # Remove any unwanted .git or cache files
            for target_dest in [dest_studio, dest_global]:
                for root, dirs, files in os.walk(target_dest, topdown=False):
                    for d in dirs:
                        if d in {".git", "__pycache__", ".pytest_cache"}:
                            shutil.rmtree(Path(root) / d, ignore_errors=True)
                    for f in files:
                        if f.endswith(".pyc") or f == ".DS_Store":
                            (Path(root) / f).unlink(missing_ok=True)
                            
            installed.append((target_name, pack_dir.name))
            
    print(f"Successfully installed {len(installed)} animation code skills into studio and global catalogs:")
    for name, pack in installed:
        print(f"  + {name} (from {pack})")
        
    return installed

if __name__ == "__main__":
    install()
