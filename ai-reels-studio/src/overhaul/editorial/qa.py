"""Technical QA and decoded boundary sampling."""
import json
import subprocess

from PIL import Image, ImageDraw

from .theme import FPS, W, H


def probe(path):
    data = subprocess.check_output(["ffprobe","-v","error","-count_frames",
                                    "-show_streams","-of","json",str(path)])
    return json.loads(data)["streams"]


def validate(path, count, size, audio):
    streams=probe(path)
    video=next(stream for stream in streams if stream["codec_type"]=="video")
    sound=[stream for stream in streams if stream["codec_type"]=="audio"]
    if (video["codec_name"]!="h264" or (video["width"],video["height"])!=size
            or video["avg_frame_rate"]!=f"{FPS}/1" or int(video["nb_read_frames"])!=count
            or abs(float(video["duration"])-count/FPS)>1/FPS):
        raise ValueError("Decoded video geometry, duration or frame count differs from the manifest")
    if len(sound)!=int(audio) or sound and (sound[0]["codec_name"]!="aac"
            or abs(float(sound[0]["duration"])-count/FPS)>1/FPS):
        raise ValueError("Unexpected soundtrack or A/V duration mismatch")
    scan=subprocess.run(["ffmpeg","-hide_banner","-nostats","-xerror","-i",str(path),
                         "-vf","blackdetect=d=0:pix_th=0.03","-f","null","-"],
                        capture_output=True,text=True,check=True)
    if "black_start:" in scan.stderr:
        raise ValueError("Unexpected black frames in decoded video")
    return streams


def decoded_frames(path, frames, width=180):
    height=width*H//W
    expr="+".join(f"eq(n,{frame})" for frame in frames)
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-vf",
                                f"select='{expr}',scale={width}:{height}",
                                "-fps_mode","passthrough","-an","-pix_fmt","rgb24",
                                "-f","rawvideo","-"])
    size=width*height*3
    if len(raw)!=size*len(frames):
        raise ValueError("Could not decode every requested boundary frame")
    return [Image.frombytes("RGB",(width,height),raw[i:i+size]) for i in range(0,len(raw),size)]


def sheet(rows, path):
    width,height=rows[0][0][1].size
    columns=max(map(len,rows))
    canvas=Image.new("RGB",(width*columns,(height+24)*len(rows)),"#101826")
    draw=ImageDraw.Draw(canvas)
    for j,row in enumerate(rows):
        for i,(label,image) in enumerate(row):
            x,y=i*width,j*(height+24)
            draw.text((x+7,y+6),label,fill="white")
            canvas.paste(image,(x,y+24))
    canvas.save(path)
