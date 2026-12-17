"""Stage-specific CLI. Run via python -m src.overhaul.render editorial."""
import argparse
import hashlib
import json
import math
import os
import runpy
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .qa import decoded_frames, sheet, validate
from .scenes import render_frame
from .speech import generate
from .theme import BRAND, FPS
from .timeline import Episode


def write_json(path, data):
    with path.open("x",encoding="utf-8") as file:
        json.dump(data,file,indent=2,ensure_ascii=False)
        file.write("\n")


def initialize(script, folder):
    lines = [line.strip() for line in script.read_text(encoding="utf-8-sig").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if not lines:
        raise ValueError("Supply a script with spoken text")
    folder.mkdir(parents=True)
    shutil.copyfile(script,folder/"script.txt")
    write_json(folder/"episode.json",{"schema":1,"brand":BRAND["version"],"id":folder.name,
               "fps":FPS,"script":"script.txt","narration":None,"mode":"narrated",
               "screen_language":"en","approvals":{},
               "beats":[{"spoken":line,"purpose":"hook" if i==0 else
                         ("takeaway" if i==len(lines)-1 else "body"),
                         "frame":None,"visual":"","support":"","headline":"","action":"",
                         "transition":"","audio_cue":"","understanding":"",
                         "component":"headline","palette":"blue"} for i,line in enumerate(lines)]})


def align(folder,timing):
    data=json.loads(timing.read_text(encoding="utf-8-sig"))
    a=data["alignment"]
    text="".join(a["characters"])
    import re
    words=[{"word":m.group(),"start_frame":math.floor(a["character_start_times_seconds"][m.start()]*FPS),
            "end_frame":math.ceil(a["character_end_times_seconds"][m.end()-1]*FPS)}
           for m in re.finditer(r"\S+",text)]
    write_json(folder/"alignment-draft.json",{"source":timing.name,"fps":FPS,
               "status":"review word audio and author translated phrase cues","words":words})


def encode(ep,start,stop,size,stage,target,scratch=None):
    if target.exists():
        raise ValueError("Choose a new versioned output path")
    with TemporaryDirectory(dir=scratch or target.parent) as tmp:
        result=Path(tmp)/"output.mp4"
        cmd=["ffmpeg","-v","error","-f","rawvideo","-pixel_format","rgb24",
             "-video_size",f"{size[0]}x{size[1]}","-framerate",str(FPS),"-i","-"]
        if ep.speech:
            cmd += ["-ss",f"{start/FPS:.9f}","-i",str(ep.speech),"-map","0:v",
                    "-map","1:a","-af","apad","-c:a","aac","-b:a","160k"]
        if ep.treatment:
            cmd += ["-vf","scale=out_color_matrix=bt709:out_range=tv",
                    "-color_range","tv","-colorspace","bt709",
                    "-color_primaries","bt709","-color_trc","iec61966-2-1",
                    "-bsf:v","h264_metadata=colour_primaries=1:transfer_characteristics=13:"
                             "matrix_coefficients=1:video_full_range_flag=0"]
        cmd += ["-t",f"{(stop-start)/FPS:.9f}","-c:v","libx264","-pix_fmt","yuv420p",
                "-crf","17" if stage=="publication" else "20","-movflags","+faststart",str(result)]
        from PIL import Image
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
            try:
                for index in range(start,stop):
                    image=render_frame(ep,index).resize(size,Image.Resampling.LANCZOS)
                    process.stdin.write(image.tobytes())
            finally:
                process.stdin.close()
            if process.wait():
                raise RuntimeError("FFmpeg did not finish rendering")
        streams=validate(result,stop-start,size,bool(ep.speech))
        if ep.treatment:
            video=next(s for s in streams if s["codec_type"]=="video")
            expected={"color_range":"tv","color_space":"bt709",
                      "color_primaries":"bt709","color_transfer":"iec61966-2-1"}
            if any(video.get(key)!=value for key,value in expected.items()):
                raise ValueError("Graded export is missing the delivery color tags")
        result.rename(target)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("init","voice","align","storyboard","proof","animatic","publication","boundaries"))
    parser.add_argument("episode",type=Path)
    parser.add_argument("--script",type=Path)
    parser.add_argument("--timing",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--video",type=Path)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--frames",type=int,default=300)
    parser.add_argument("--guides",action="store_true")
    args=parser.parse_args(argv)
    folder=args.episode.resolve()
    if args.stage=="init":
        if not args.script:
            parser.error("init requires --script")
        initialize(args.script,folder)
        return
    if args.stage=="voice":
        source=generate(folder)
        target=folder/"narration"/source.name
        if not target.exists():
            with TemporaryDirectory(dir=folder) as tmp:
                copy=Path(tmp)/source.name
                shutil.copytree(source,copy)
                target.parent.mkdir(exist_ok=True)
                copy.rename(target)
        print(target)
        return
    if args.stage=="align":
        if not args.timing:
            parser.error("align requires --timing")
        align(folder,args.timing)
        return
    ep=Episode(folder/"episode.json")
    target=(args.output or (folder/"outputs"/(args.stage+(".png" if args.stage in
                  {"storyboard","boundaries"} else ".mp4")))).resolve()
    if not target.is_relative_to(folder) or target.exists():
        parser.error("Choose a new output inside this episode directory")
    target.parent.mkdir(parents=True,exist_ok=True)
    if args.stage=="boundaries":
        if not args.video:
            parser.error("boundaries requires a full-timeline --video")
        cuts=ep.starts[1:]+[ep.outro_start]
        frames=sorted({n for cut in cuts for n in (cut-1,cut,cut+1)})
        indexed=dict(zip(frames,decoded_frames(args.video,frames,360)))
        sheet([[(f"Frame {n}",indexed[n]) for n in (cut-1,cut,cut+1)] for cut in cuts],target)
        return
    ep.require(args.stage)
    if args.stage=="storyboard":
        frames=[(a+b)//2 for a,b in zip(ep.starts,ep.starts[1:]+[ep.education])]
        frames.append(ep.outro_start+36)
        from PIL import Image
        stills=[(f"Frame {n}",render_frame(ep,n,args.guides).resize((240,426),
                        Image.Resampling.LANCZOS)) for n in frames]
        sheet([stills[i:i+4] for i in range(0,len(stills),4)],target)
        return
    start=0
    stop=ep.frames
    if args.stage=="proof":
        start=args.start
        stop=min(ep.frames,start+args.frames)
        if args.frames>10*FPS or not 0<=start<stop:
            parser.error("Proof must cover up to ten seconds inside the episode")
    size=(1080,1920) if args.stage=="publication" else (540,960)
    manager_root = Path(os.environ.get("VIDEO_STORAGE_MANAGER_HOME", r"D:\Video maker"))
    helper = manager_root / ".agents/skills/video-storage-manager/scripts/managed_job.py"
    open_job = runpy.run_path(str(helper))["managed_render"]
    with open_job(target, require_delivery=bool(ep.data.get("require_delivery_confirmation"))) as scratch:
        encode(ep,start,stop,size,args.stage,target,scratch=scratch)


if __name__=="__main__":
    main()
