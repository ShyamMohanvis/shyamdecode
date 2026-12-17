"""Reusable components. Topic-specific geometry can extend ILLUSTRATIONS."""
from PIL import ImageDraw

from .theme import LAYOUT, PALETTE, field, guides, outro, put, progress


def box(draw, xy, color, radius=18):
    draw.rounded_rectangle(xy, radius=radius, fill=PALETTE[color])


def arrow(draw, start, end, color="accent"):
    draw.line((start,end), fill=PALETTE[color], width=5)
    x,y=end
    draw.polygon(((x,y),(x-18,y-11),(x-18,y+11)), fill=PALETTE[color])


def cache_illustration(im, draw, local):
    # A cutaway shelf: first request travels to computation, second goes straight to the copy.
    box(draw,(95,462,625,590),"secondary")
    put(im,"REQUEST",487,"label","caption_text",185,155)
    put(im,"RESULT",487,"label","caption_text",540,150)
    arrow(draw,(265,530),(451,530))
    box(draw,(214,719,508,884),"neutral")
    put(im,"Saved answer",768,"label","ink")
    draw.line((360,590,360,719),fill=PALETTE["highlight"],width=5)
    draw.line((360,684,540,684,540,591),fill=PALETTE["highlight"],width=5)


ILLUSTRATIONS = {"cache-shelf": cache_illustration}


def component(im, beat, local):
    d=ImageDraw.Draw(im)
    mode=beat["component"]
    labels=beat.get("labels",[])
    if mode=="illustration":
        ILLUSTRATIONS[beat["illustration"]](im,d,local)
    elif mode in {"document","evidence","before_after","comparison"}:
        centers=[360] if len(labels)==1 else [187,533]
        for i,label in enumerate(labels):
            x=centers[i]
            w=250 if len(labels)==1 else 147
            box(d,(x-w,514,x+w,770),"neutral")
            put(im,label,604,"label","ink",x,2*w-32)
            if mode=="evidence" and i==0:
                d.line((x-w+20,704,x+w-20,565),fill=PALETTE["warning"],width=9)
    elif mode in {"cause_effect","diagram","process","question"}:
        for i,label in enumerate(labels):
            x=111+i*166 if len(labels)>1 else 360
            if local >= i*5:
                box(d,(x-74,548,x+74,655),"secondary")
                put(im,label,580,"label","caption_text",x,136)
                if i:
                    arrow(d,(x-92,600),(x-75,600))
    elif mode=="counter":
        goal=int(beat["count"])
        put(im,str(round(goal*progress(local,"emphasize"))),518,"emphasis","highlight")
    if beat.get("annotation"):
        put(im,beat["annotation"],920,"label","accent")


def render_frame(ep, frame, overlay=False):
    if frame >= ep.outro_start:
        image=outro(frame-ep.outro_start)
        return guides(image) if overlay else image
    beat=ep.beat(min(frame,ep.education-1))
    treatment=ep.treatment
    index=ep.starts.index(beat["frame"])
    if treatment:
        end=(ep.starts+[ep.education])[index+1]
        image=treatment.background(index,min(frame,ep.education-1)-beat["frame"],end-beat["frame"])
    else:
        image=field(beat["palette"]).copy()
    lines=beat["headline"].split("|")
    for i,line in enumerate(lines):
        put(image,line,145+i*93,"headline" if i==0 else "emphasis",
            "caption_text" if i==0 else "highlight")
    component(image,beat,frame-beat["frame"])
    for obj,pose in ep.objects(frame):
        if not pose.visible:
            continue
        d=ImageDraw.Draw(image)
        x,y=pose.xy
        r=round(obj.get("radius",36)*pose.scale)
        rect=(round(x-r),round(y-r),round(x+r),round(y+r))
        if obj["shape"]=="disc":
            d.ellipse(rect,fill=PALETTE[obj["color"]])
        elif obj["shape"]=="tile":
            box(d,rect,obj["color"])
        if pose.value:
            put(image,pose.value,y-15,"label","ink",x,2*r-10)
    if treatment:
        image=treatment.finish(image,index)
    cue=ep.caption(frame)
    if cue:
        x0,y0,x1,y1=LAYOUT["caption"]
        box(ImageDraw.Draw(image),(x0,y0,x1,y1),"caption_bg")
        for i,line in enumerate(cue["lines"]):
            put(image,line,y0+24+i*53,"caption",
                "highlight" if i==cue.get("accent") else "caption_text",(x0+x1)/2,x1-x0-28)
    return guides(image) if overlay else image
