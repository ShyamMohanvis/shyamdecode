"""Linear-sRGB fields, localized layer lighting and display-referred grading."""
import json
from functools import lru_cache

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

from .theme import ROOT, W, H, progress

CONFIG = json.loads((ROOT/"config/shyam_brand.v1.1.json").read_text(encoding="utf-8-sig"))


def to_linear(x):
    x = np.asarray(x, dtype=np.float32)
    return np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4)


def to_srgb(x):
    x = np.maximum(x, 0)
    return np.where(x <= .0031308, 12.92*x, 1.055*x**(1/2.4)-.055)


LUT = to_linear(np.arange(256)/255)
LUMA = np.array((.2126,.7152,.0722), dtype=np.float32)


def color(value):
    return LUT[np.array(ImageColor.getrgb(value))]


@lru_cache(maxsize=4)
def grid(size):
    width, height = size
    y,x = np.ogrid[:height,:width]
    return x.astype(np.float32)/max(width-1,1), y.astype(np.float32)/max(height-1,1)


@lru_cache(maxsize=4)
def noise(size):
    width,height = size
    rng=np.random.default_rng(417)
    random=rng.random((height,width),dtype=np.float32)
    padded=np.pad(random,1,mode="edge")
    surrounding=sum(padded[y:y+height,x:x+width] for x,y in ((0,1),(2,1),(1,0),(1,2)))/4
    return (random-surrounding)*.95


def gradient(spec, size=(W,H), position=0):
    x,y=grid(size)
    kind=spec.get("kind","linear")
    if kind=="linear":
        a,b=spec.get("start",(0,0))
        c,d=spec.get("end",(1,1))
        span=(c-a)**2+(d-b)**2
        if not span:
            raise ValueError("Linear gradient needs distinct endpoints")
        t=((x-a)*(c-a)+(y-b)*(d-b))/span
    elif kind in {"radial","ellipse"}:
        a,b=spec.get("center",(.5,.5))
        da,db=spec.get("travel",(0,0))
        rx,ry=spec.get("radius",(.5,.5))
        if kind=="radial":
            ry=rx*size[0]/size[1]
        if min(rx,ry)<=0:
            raise ValueError("Gradient radii must be positive")
        t=np.hypot((x-a-da*position)/rx,(y-b-db*position)/ry)
    else:
        raise ValueError(f"Unknown gradient geometry: {kind}")
    stops=spec["stops"]
    locations=[s[0] for s in stops]
    if len(stops)<2 or locations!=sorted(set(locations)) or locations[0]<0 or locations[-1]>1:
        raise ValueError("Gradient needs two or more strictly ascending stops in [0,1]")
    colors=np.stack([color(s[1]) for s in stops])
    ix=np.clip(np.searchsorted(locations,t,side="right")-1,0,len(stops)-2)
    loc=np.asarray(locations,dtype=np.float32)
    p=np.clip((t-loc[ix])/(loc[ix+1]-loc[ix]),0,1)[...,None]
    return colors[ix]+(colors[ix+1]-colors[ix])*p


def field_linear(spec, size=(W,H), position=0):
    base=gradient(spec["base"],size,position)
    x,y=grid(size)
    for light in spec.get("lights",[]):
        cx,cy=light["center"]
        dx,dy=light.get("travel",(0,0))
        rx,ry=light["radius"]
        distance=np.hypot((x-cx-dx*position)/rx,(y-cy-dy*position)/ry)
        mask=np.clip(1-distance,0,1)
        mask=(mask*mask*(3-2*mask))[...,None]*light["opacity"]
        base=base*(1-mask)+color(light["color"])*mask
    edge=np.clip(((x-.5)/.71)**2+((y-.5)/.72)**2,0,1)
    return base*(1-spec.get("edge",0)*edge[...,None])


@lru_cache(maxsize=16)
def endpoint(spec, position):
    return field_linear(json.loads(spec),position=position)


def field(spec, p, previous=None, blend=1):
    key=json.dumps(spec,sort_keys=True)
    a,b=endpoint(key,0),endpoint(key,1)
    pixels=a+(b-a)*p
    if previous is not None and blend<1:
        prior=endpoint(json.dumps(previous,sort_keys=True),1)
        pixels=prior+(pixels-prior)*blend
    return quantize(pixels,.75)


def quantize(pixels, dither):
    h,w=pixels.shape[:2]
    srgb=to_srgb(pixels)*255
    return Image.fromarray(np.clip(np.rint(srgb+noise((w,h))[...,None]*dither),0,255).astype(np.uint8))


def grade(image, tweaks):
    g={**CONFIG["grade"],**tweaks}
    x=LUT[np.asarray(image)]
    x=np.maximum((x-g["black"])/max(.0001,g["white"]-g["black"]),0)
    x*=2**g["exposure"]
    balance=np.array((1+.1*g["temperature"]+.035*g["tint"],1-.07*g["tint"],
                      1-.1*g["temperature"]+.035*g["tint"]),dtype=np.float32)
    x*=balance
    l=(x[...,0]*LUMA[0]+x[...,1]*LUMA[1]+x[...,2]*LUMA[2])[...,None]
    x=l+(x-l)*g["saturation"]
    x*=1-g["shadow_depth"]*(1-np.clip(l/.22,0,1))
    x=np.maximum((x-.18)*g["contrast"]+.18,0)
    if g["accent_amount"]:
        aim=color(g["accent"])
        normalized=x/(np.max(x,axis=-1,keepdims=True)+.0001)
        dist=np.mean((normalized-aim/max(aim))**2,axis=-1,keepdims=True)
        x*=1+g["accent_amount"]*np.exp(-13*dist)*(1-np.clip(l,0,1))
    over=np.maximum(x-.65,0)
    x=np.minimum(x,.65)+over/(1+g["rolloff"]*over)
    x+=noise(image.size)[...,None]*g["grain"]*.001*(.2+.8*np.clip(l,0,1))
    return quantize(x,g["dither"])


def composite(image, layer, xy, *, depth=False, rim=None):
    """Straight-alpha masked layers over the affected destination in linear light."""
    rgba=layer.convert("RGBA")
    x,y=xy
    pad=22 if depth or rim else 0
    left,top=max(0,x-pad),max(0,y-pad)
    right,bottom=min(image.width,x+rgba.width+pad),min(image.height,y+rgba.height+pad)
    if left>=right or top>=bottom:
        return
    size=(right-left,bottom-top)
    x,y=x-left,y-top
    base=LUT[np.asarray(image.crop((left,top,right,bottom)))]
    mask=rgba.getchannel("A")
    if depth:
        for ox,oy,blur,weight in ((1,6,2,.33),(4,12,12,.31)):
            shadow=Image.new("L",size)
            shadow.paste(mask,(x+ox,y+oy))
            base*=1-np.asarray(shadow.filter(ImageFilter.GaussianBlur(blur)))[...,None]*(weight/255)
    if rim:
        edge=Image.new("L",size)
        edge.paste(mask,(x-2,y-2))
        m=np.asarray(edge.filter(ImageFilter.GaussianBlur(2)))[...,None]*(.35/255)
        base=base*(1-m)+color(rim)*m
    surface=Image.new("RGBA",size)
    surface.paste(rgba,(x,y))
    raw=np.asarray(surface)
    alpha=raw[...,3:4].astype(np.float32)/255
    linear=base*(1-alpha)+LUT[raw[...,:3]]*alpha
    image.paste(quantize(linear,.55),(left,top))


class Treatment:
    def __init__(self, path):
        self.data=json.loads(path.read_text(encoding="utf-8-sig"))
        if self.data["version"]!=1 or self.data["brand"]!=CONFIG["version"]:
            raise ValueError("Unsupported grading preset")
        self.shots=self.data["shots"]

    def background(self, beat_index, local, duration):
        spec=self.shots[beat_index]
        p=progress(local,"reframe",max(1,duration-1))
        cross=spec.get("blend_frames",0)
        previous=self.shots[beat_index-1] if beat_index and cross else None
        blend=progress(local,"reveal",cross) if cross else 1
        return field(spec,p,previous,blend)

    def finish(self, image, beat_index):
        return grade(image,{**self.data.get("grade",{}),**self.shots[beat_index].get("grade",{})})
