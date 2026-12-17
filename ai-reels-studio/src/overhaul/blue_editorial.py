"""Original code-drawn Blue Editorial animatic for Episode 001."""
from PIL import Image, ImageDraw

from .brand import BrandOutro
from .engine import W, H, cubic, ease_in_out, ease_out, font, lerp, rounded
from .timeline import EVENTS, FPS, SHOTS

NAVY = "#10233F"
BLUE = "#123759"
INK = "#122C4B"
SKY = "#55BBFF"
PALE = "#E8F5FF"
SOFT = "#A6CBE9"
CORAL = "#FF998A"
OUTRO = BrandOutro()


def panel(draw, bounds, fill, radius=32):
    rounded(draw, tuple(round(v) for v in bounds), fill, radius=radius)


def label(draw, xy, text, size, fill=PALE, anchor="mm"):
    draw.text(xy, text, font=font(size), fill=fill, anchor=anchor)


def heading(draw, first, second=None):
    label(draw, (83, 235), first, 90, anchor="lm")
    if second:
        label(draw, (83, 352), second, 88, "#8BD6FF", "lm")


def captions(draw, text):
    if not text:
        return
    words = text.split()
    f = font(65)
    if f.getlength(text) <= 860:
        lines = [text]
    else:
        split = min(range(1, len(words)), key=lambda i: abs(
            f.getlength(" ".join(words[:i])) - f.getlength(" ".join(words[i:]))))
        lines = [" ".join(words[:split]), " ".join(words[split:])]
    for i, line in enumerate(lines):
        label(draw, (540, 1602 + i * 86), line, 65, PALE if i == 0 else "#9ADFFF")


def chip(draw, word, center, size, fill=SKY, ink=INK, text_size=88):
    x, y = center
    width, height = size
    panel(draw, (x-width/2, y-height/2, x+width/2, y+height/2), fill)
    label(draw, (x, y), word, text_size, ink)


def prompt(draw, y=578, height=327, condensed=False, context=False):
    panel(draw, (99, y, 981, y+height), "#D6E9FA")
    label(draw, (157, y+45), "MODEL CONTEXT" if context else "PROMPT", 36, "#204567", "lm")
    if condensed:
        label(draw, (157, y+109), "Explain this technology.", 57, INK, "lm")
    else:
        label(draw, (157, y+174), "Explain this", 86, INK, "lm")
        label(draw, (157, y+261), "technology.", 86, INK, "lm")


def blue_token_sequence(canvas, draw, state):
    f = state.frame
    origin = EVENTS["blue_editorial"]["proof_origin"]
    context = EVENTS["blue_editorial"]["context"]
    choices = EVENTS["blue_editorial"]["candidates"]
    dock = EVENTS["dock"]
    repeat = EVENTS["repeat"]
    heading(draw, "How does a reply", "get its next token?" if f < repeat else "keep growing?")
    reply_y = 1349
    growth = ease_in_out((f-repeat)/16)
    top = lerp(1178, 1030, growth)
    panel(draw, (99, top, 981, 1450), PALE)
    label(draw, (154, top+61), "REPLY", 36, "#305A7C", "lm")
    if state.tokens:
        label(draw, (911, top+61), f"{len(state.tokens)} TOKEN" + ("S" if len(state.tokens) > 1 else ""),
              35, "#23577D", "rm")
    else:
        panel(draw, (582, 1280, 907, 1413), "#D0E5F4")

    fold = ease_in_out((f-origin-25)/12)
    if f < EVENTS["travel"] + 7:
        layer = canvas.crop((0,0,W,925))
        context_draw = ImageDraw.Draw(layer)
        y = lerp(578, 488, fold)
        height = lerp(327, 155, fold)
        prompt(context_draw, y, height, condensed=f >= origin+30, context=f >= context)
        if f >= context:
            end = min(lerp(750, 933, ease_out((f-context)/7))-84, 805)
            begin = y+height
            context_draw.line((540, begin, 540, end), fill=SKY, width=10)
            if end > begin+21:
                context_draw.polygon(((525,end-7),(555,end-7),(540,end+13)), fill=SKY)
        opacity = 1-ease_in_out((f-(EVENTS["travel"]-10))/17)
        canvas.paste(Image.blend(canvas.crop((0,0,W,925)),layer,opacity),(0,0))

    if f < context:
        return
    if f < dock:
        flight = ease_in_out((f-EVENTS["travel"])/(dock-EVENTS["travel"]))
        emerge = ease_out((f-context)/7)
        focus = ease_out((f-EVENTS["select"])/10)
        if choices <= f < EVENTS["withdraw_end"]:
            leave = ease_in_out((f-EVENTS["select"])/(EVENTS["withdraw_end"]-EVENTS["select"]))
            for x, word in ((234,"code"), (848,"useful")):
                if leave < .82:
                    chip(draw, word, (x,960+42*leave), (228,112), "#2C527A", SOFT, 48)
        x,y = cubic((540,lerp(750,933,emerge)),(550,1060),(720,1120),(732,reply_y),flight)
        lift = (f-(EVENTS["travel"]-6))/6
        if 0 < lift < 1:
            y -= 18 * (4*lift*(1-lift))
        chip(draw, EVENTS["token"]["text"], (x,y), (lerp(267+95*focus,300,flight),
             lerp(168+24*focus,119,flight)), text_size=round(lerp(126,91,flight)))
        return

    # Keep the first tile in its exact dock position through the repeat boundary.
    # The following words appear in reading order on a second line of the same sheet.
    chip(draw, state.tokens[0], (lerp(732,260,growth),lerp(reply_y,1220,growth)),
         (lerp(300,190,growth),119), text_size=91)
    if f < repeat:
        return
    positions = ((399,1220),(533,1220),(399,1340),(553,1340))
    for word, pos in zip(state.tokens[1:], positions):
        label(draw, pos, word, 61, INK, "lm")
    if state.active_cycle:
        start, end, word = state.active_cycle
        flight = ease_in_out((f-start)/(end-start))
        target_x, target_y = positions[len(state.tokens)-1]
        width = font(61).getlength(word)
        x,y = lerp(540,target_x+width/2,flight),lerp(690,target_y,flight)
        rgb_mix = lambda a,b: tuple(round(lerp(i,j,flight)) for i,j in zip(a,b))
        chip(draw, word, (x,y), (lerp(width+62,width+8,flight),lerp(116,79,flight)),
             rgb_mix((44,82,122),(232,245,255)),rgb_mix((232,245,255),(18,44,75)),61)


def draw_frame(state, phrase):
    index = state.shot_index
    t = state.local_time
    f = state.frame
    docked = EVENTS["dock"] <= f < EVENTS["end"]
    im = Image.new("RGB",(W,H),BLUE if docked else NAVY)
    d = ImageDraw.Draw(im)
    if index == 0:
        heading(d, "ChatGPT replies", "how so fast?")
        p = ease_out((t-.25)/.8)
        panel(d,(95,535,985,1115),PALE)
        label(d,(151,647),"HOW A REPLY BUILDS",43,INK,"lm")
        for j, word in enumerate(("One","token","at a time")):
            if p > .25*j:
                label(d,(150,772+125*j),word,102,INK,"lm")
        label(d,(540,1300),"One piece follows another.",49,SOFT)
    elif index == 1:
        heading(d,"Start with","a prompt")
        prompt(d)
        p = ease_in_out((t-.55)/1.0)
        if p > 0:
            d.line((540,903,540,lerp(903,1134,p)),fill=SKY,width=13)
            if p > .7:
                d.polygon(((507,1107),(573,1107),(540,1150)),fill=SKY)
                label(d,(540,1240),"The model receives the text",54)
    elif index == 2:
        heading(d,"Text breaks","into tokens")
        p = ease_in_out((t-.43)/.95)
        for j,(word,x,width) in enumerate((("Explain",223,265),("this",517,185),("technology.",822,325))):
            center = lerp(260+230*j,x,p)
            chip(d,word,(center,780+85*p*(j%2)),(lerp(width*.85,width,p),155),
                 SKY if j==1 else "#D6E9FA",INK,53)
        label(d,(540,1180),"These pieces are the input.",57,SOFT)
    elif index == 3:
        heading(d,"A token can be","a word or a piece")
        p=ease_out((t-.6)/.8)
        chip(d,"model",(540,680),(540,188),PALE,INK,103)
        label(d,(540,840),"Illustrative whole word",43,SOFT)
        if p>.2:
            chip(d,"teach",(385,1065),(310,155),SKY,INK,81)
            chip(d,"ing",(703,1065),(177,155),"#C8E3FA",INK,77)
            label(d,(540,1243),"Illustrative word pieces",43,SOFT)
    elif index == 4:
        heading(d,"An example","to follow")
        prompt(d)
        label(d,(540,1119),"The prompt gives the model context.",53,SOFT)
    elif EVENTS["start"] <= f < EVENTS["end"]:
        blue_token_sequence(im,d,state)
    elif index == 8:
        heading(d,"The pieces become","a reply")
        panel(d,(94,535,986,1160),PALE)
        rows = (" ".join(state.tokens[:3])," ".join(state.tokens[3:])+".")
        for j,line in enumerate(rows):
            label(d,(151,746+j*158),line,102,INK,"lm")
        label(d,(540,1323),"Built one token at a time.",54,SOFT)
    elif index == 9:
        heading(d,"Fluent answers","can be wrong")
        panel(d,(99,525,981,1080),PALE)
        label(d,(151,636),"ILLUSTRATIVE CLAIM",43,INK,"lm")
        label(d,(151,809),"The Sun orbits",89,INK,"lm")
        label(d,(151,938),"the Earth.",89,INK,"lm")
        if t >= 1.2:
            panel(d,(140,1150,938,1310),"#77382F")
            label(d,(540,1228),"That claim is incorrect.",58,CORAL)
    elif index == 10:
        heading(d,"Verify the claim","before you use it")
        panel(d,(95,537,985,1270),PALE)
        for j,(title,sub) in enumerate((("Source","Who published it?"),("Date","Is it current?"),("Cross-check","Does another source agree?"))):
            y=660+j*224
            if t >= .65*j:
                label(d,(156,y),title,75,INK,"lm")
                label(d,(156,y+92),sub,49,"#305A7C","lm")
    else:
        heading(d,"From prompt","to verified answer")
        for j,(name,x,y) in enumerate((("Prompt",270,705),("Predict",806,705),("Reply",270,1120),("Verify",806,1120))):
            if t >= .16*j:
                chip(d,name,(x,y),(355,145),SKY if j==3 else PALE,INK,67)

    if f >= round((SHOTS[-1]["end"]-2.5)*FPS):
        elapsed = (f-round((SHOTS[-1]["end"]-2.5)*FPS))/FPS
        im = Image.blend(im, Image.new("RGB",(W,H),NAVY), ease_out(elapsed/.42))
        OUTRO.draw(im, elapsed,
                   [(270,705),(806,705),(270,1120),(806,1120),(540,900)])
    else:
        captions(d,phrase)
    return im

