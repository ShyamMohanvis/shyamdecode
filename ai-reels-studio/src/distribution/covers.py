"""Original covers using the existing editorial palette and typography."""
from PIL import ImageDraw

from src.overhaul.editorial.theme import field, put


def create(variant, destination):
    im=field(variant["palette"]).copy()
    d=ImageDraw.Draw(im)
    lines=variant["headline"].split("|")
    for i,line in enumerate(lines):
        put(im,line,245+i*95,"headline",width=532)
    labels=variant["labels"]
    if variant["design"]=="stack":
        for i,label in enumerate(labels):
            x=112+35*i;y=515+109*i
            d.polygon(((x,y),(x+406,y),(x+438,y+21),(x+32,y+21)),fill="#95b9e5")
            d.polygon(((x+32,y+21),(x+438,y+21),(x+438,y+85),(x+32,y+85)),fill="#263e65")
            put(im,label,y+34,"label","caption_text",x+235,340)
    else:
        for i,label in enumerate(labels):
            x=130+113*i;y=510+96*i
            d.ellipse((x-40,y,x+40,y+80),outline="#88d6cf",width=5)
            put(im,str(i+1),y+15,"label","highlight",x,72)
            put(im,label,y+19,"label","caption_text",x+140,230)
    im.resize((1080,1920)).save(destination)
