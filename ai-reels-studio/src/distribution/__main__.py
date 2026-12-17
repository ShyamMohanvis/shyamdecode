"""Prepare assets without making account or platform changes."""
import argparse
import hashlib
import json
import subprocess
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from .covers import create
from .qa import blockers
from .seo import PLATFORMS,build
from .vendor.verifier import DistributionVerifier

STATES=("DRAFT","QA_READY","APPROVED","SCHEDULED","PUBLISHED","VERIFIED")
APPROVALS=("video","caption","cover","claims","resource","connection","publication")


def digest(path):
    return DistributionVerifier.calculate_sha256(str(path))


def identity(episode,platform,asset_hash):
    return hashlib.sha256(f"{episode}|{platform}|{asset_hash}".encode()).hexdigest()


def dry_run(brief, platform, metadata, asset_hash, issues):
    missing=[key for key in APPROVALS if brief.get("approvals",{}).get(key) is not True]
    return {"platform":platform,"state":"DRAFT" if issues else "QA_READY",
            "mode":"dry-run","upload_called":False,"post_id":None,"published_url":None,
            "idempotency_key":identity(brief["episode"],platform,asset_hash),
            "blockers":[*issues,*[f"{key} approval missing" for key in missing]],
            "metadata":metadata}


def inspect_read_only(client, delay):
    """Optional adapter seam. Retry read-only rate limits; never submit writes."""
    for i in range(3):
        status, retry_after=client.preflight()
        if status==429 and i<2:
            delay(min(60,max(0,retry_after)))
            continue
        return {"status":status,"eligible":status==200,"upload_called":False}


def asset(root, name):
    p=(root/name).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError(f"Missing episode asset: {name}")
    return p


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


def prepare(folder, platforms, version="distribution-preview"):
    folder=folder.resolve()
    if not platforms or len(set(platforms))!=len(platforms) or any(p not in PLATFORMS for p in platforms):
        raise ValueError("Use distinct supported platform names")
    if not version or Path(version).name!=version or version in (".",".."):
        raise ValueError("Use a simple output directory name")
    brief=json.loads((folder/"publication.json").read_text(encoding="utf-8-sig"))
    video=asset(folder,brief["video"])
    script=asset(folder,brief["script"])
    guide=asset(folder,brief["resource"]["local_pdf"])
    if digest(script)!=brief["script_sha256"]:
        raise ValueError("Locked script hash mismatch")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                               "-show_format","-of","json",str(video)]))
    width,height=next((s["width"],s["height"]) for s in probe["streams"] if s["codec_type"]=="video")
    if width*16!=height*9:
        raise ValueError("Expected 9:16 video")
    sha=digest(video)
    result=folder/version
    if result.exists():
        raise ValueError("Use a new package version")
    packages={k:v for k,v in build(brief,brief["official_resources"]).items() if k in platforms}
    issues=blockers(brief,packages)
    if brief.get("video_status")!="publication-master":
        issues.append("Selected media is review-only or unconfirmed")
    if brief.get("media_matches_script") is not True:
        issues.append("Selected video does not match the exact-word script")
    with TemporaryDirectory(dir=folder) as tmp:
        working=Path(tmp)/"package"
        working.mkdir()
        shutil.copyfile(guide,working/"resource-guide.pdf")
        if len(brief["covers"])!=2:
            raise ValueError("Two cover options are required")
        for i,cover in enumerate(brief["covers"],1):
            filename=f"cover-{i}.png"
            create(cover,working/filename)
            if not (working/filename).is_file(): raise ValueError("Missing cover")
        for platform,meta in packages.items():
            meta["cover_file"]="cover-2.png" if platform=="youtube" else "cover-1.png"
            save(working/(platform+".json"),meta)
        save(working/"resource-and-cta.json",{"resource":brief["resource"],
          "official_links":brief["official_resources"],"guide_sha256":digest(guide),
          "proposal":{"keyword":brief["cta_keyword"],"enabled":False,
             "test":["Confirm authorized account and supported trigger","Verify public guide on mobile",
                     "Test actual delivery with an eligible account","Check duplicate suppression and opt-out"]}})
        save(working/"dry-run.json",{"lifecycle":STATES,"requested_publication_date":brief.get("publication_date"),
          "video_sha256":sha,"size":[width,height],"seconds":float(probe["format"]["duration"]),
          "script_sha256":digest(script),"platforms":[dry_run(brief,k,v,sha,issues) for k,v in packages.items()]})
        working.rename(result)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--episode",required=True,type=Path)
    parser.add_argument("--platforms",default=",".join(PLATFORMS))
    parser.add_argument("--version",default="distribution-preview")
    args=parser.parse_args()
    print(prepare(args.episode,args.platforms.split(","),args.version))
