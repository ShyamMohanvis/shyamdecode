from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import cairosvg, json, zipfile, math, os, shutil, subprocess, hashlib
R=Path('/mnt/data/shyam_brandkit');R.mkdir(exist_ok=True)
for d in ['01_LOGOS','02_PROFILE','03_YOUTUBE','04_FACEBOOK','05_INSTAGRAM','06_REEL_TEMPLATES','07_OUTRO','08_BRAND_GUIDE','09_PREVIEWS']: (R/d).mkdir(exist_ok=True)
INK='#171B1C'; PAPER='#F5F4EE'; LIME='#C7ED73'; MUTED='#737B77'; SOFT='#E5E7DB'; WHITE='#FFFFFF';DARK='#101415'
FONT='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; REG='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; MED='/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
COLORS={'ink':INK,'paper':PAPER,'accent_lime':LIME,'muted':MUTED,'soft_line':SOFT,'white':WHITE,'deep_ink':DARK}
def F(sz,b=True): return ImageFont.truetype(FONT if b else REG,round(sz))
def rect(d,xy,fill,rad=0,outline=None,width=1): d.rounded_rectangle(tuple(map(int,xy)),radius=int(rad),fill=fill,outline=outline,width=width)
def txt(d,xy,t,size,color,b=True,anchor=None):d.text(xy,t,font=F(size,b),fill=color,anchor=anchor,stroke_width=0)
def mark(draw,x,y,size,color=INK,accent=LIME):
    # A compact, custom editorial monogram: two opposing corners and the 'decode' cut.
    q=size/100
    draw.line([(x+15*q,y+42*q),(x+15*q,y+15*q),(x+45*q,y+15*q)],fill=color,width=max(2,round(9*q)),joint='curve')
    draw.line([(x+85*q,y+58*q),(x+85*q,y+85*q),(x+55*q,y+85*q)],fill=color,width=max(2,round(9*q)),joint='curve')
    draw.line([(x+28*q,y+70*q),(x+69*q,y+29*q)],fill=color,width=max(2,round(11*q)))
    draw.ellipse((x+68*q,y+11*q,x+85*q,y+28*q),fill=accent)
def label(draw,x,y,s,sz,col=INK):txt(draw,(x,y),s,sz,col)
def canvas(w,h,bg):return Image.new('RGB',(w,h),bg)
def wordmark(draw,x,y,h,col=INK,accent=LIME,mini=False):
    # y top, h line height; measure to avoid any split handle bugs
    font=F(h)
    a='shyam';b='.decode'
    draw.text((x,y),a,font=font,fill=col)
    aw=draw.textbbox((0,0),a,font=font)[2];draw.text((x+aw,y),b,font=font,fill=col)
    return aw+draw.textbbox((0,0),b,font=font)[2]
def brandline(draw,w,y,scale=1,align='center',fg=INK,accent=LIME):
    text='shyam.decode';font=F(scale)
    box=draw.textbbox((0,0),text,font=font);tw=box[2]
    x=(w-tw)/2 if align=='center' else 0
    draw.text((x,y),text,font=font,fill=fg);return x,tw

def save(img,path):p=R/path;p.parent.mkdir(parents=True,exist_ok=True);img.save(p,optimize=True)
def svgsave(name,w,h,body,bg=None):
    content=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+(f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else '')+body+'</svg>'
    (R/name).write_text(content,encoding='utf-8')
    return content

def marksvg(x,y,s,c=INK,a=LIME):
    k=s/100
    return f'<g transform="translate({x} {y}) scale({k})" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="square" stroke-linejoin="miter"><path d="M45 15 H15 V42"/><path d="M55 85 H85 V58"/><path stroke-width="11" d="M28 70 L69 29"/></g><circle cx="{x+s*.765}" cy="{y+s*.195}" r="{s*.085}" fill="{a}"/>'

def export_svg_to_png(path,filename=None):
    p=R/path;dst=p.with_suffix('.png') if filename is None else R/filename
    cairosvg.svg2png(url=str(p),write_to=str(dst));return dst

# pure vector logos
svgsave('01_LOGOS/symbol_ink.svg',512,512,marksvg(36,36,440))
svgsave('01_LOGOS/symbol_light.svg',512,512,marksvg(36,36,440,WHITE,LIME))
svgsave('01_LOGOS/symbol_ink_on_paper.svg',512,512,marksvg(36,36,440),PAPER)
svgsave('01_LOGOS/symbol_light_on_ink.svg',512,512,marksvg(36,36,440,WHITE,LIME),INK)
for f in ['symbol_ink.svg','symbol_light.svg','symbol_ink_on_paper.svg','symbol_light_on_ink.svg']:export_svg_to_png('01_LOGOS/'+f)
for nm,c,bg in [('dark',WHITE,INK),('light',INK,PAPER)]:
    # symbol + wordmark, SVG editable text with fallback and no embedded fonts
    s=marksvg(32,25,102,c,LIME)
    t=f'<text x="155" y="106" font-family="Inter Display,Inter,Arial,sans-serif" font-weight="750" font-size="68" letter-spacing="-3.8" fill="{c}">shyam.decode</text>'
    svgsave(f'01_LOGOS/wordmark_{nm}.svg',790,154,s+t,bg);export_svg_to_png(f'01_LOGOS/wordmark_{nm}.svg')

# Transparent logo grid with PIL for high reliability
for nm,c in [('ink',INK),('white',WHITE)]:
    im=Image.new('RGBA',(1600,440),(0,0,0,0));d=ImageDraw.Draw(im);mark(d,40,36,358,c,LIME)
    f=F(145);d.text((465,123),'shyam.decode',font=f,fill=c)
    save(im,f'01_LOGOS/horizontal_{nm}_transparent.png')

# profile avatars
for name,bg,fg in [('profile_dark',INK,WHITE),('profile_light',PAPER,INK)]:
    im=canvas(1024,1024,bg);d=ImageDraw.Draw(im)
    # generous safe area for circle crop
    mark(d,233,228,560,fg,LIME)
    save(im,f'02_PROFILE/{name}_1024.png')
    save(im.resize((320,320),Image.Resampling.LANCZOS),f'02_PROFILE/{name}_320.png')

# Abstract subtle pattern from structured / marks, not techno slop
def tickgrid(d,w,h,step=100,light=False,region=None):
    c='#353B37' if not light else '#DEDFD7'
    x0,y0,x1,y1=region if region else (0,0,w,h)
    for x in range(x0+step//2,x1,step):
        for y in range(y0+step//2,y1,step):
            if (x//step+3*y//step)%4==0:d.line((x-7,y,x+7,y),fill=c,width=1)
def divider(d,x,y,w,c=MUTED):d.line((x,y,x+w,y),fill=c,width=2)
# youtube 2560x1440 all important text in 1544x423 center (x=508..2052,y=509..932)
im=canvas(2560,1440,INK);d=ImageDraw.Draw(im);tickgrid(d,2560,1440,120)
# two architecture sidelines, outside safe core
for j in range(6):
    c='#303732';d.line((115+j*57,160,115+j*57,1270),fill=c,width=2)
for j in range(8):d.line((2210+j*44,120,2210+j*44,1350),fill='#29312C',width=2)
# center band
rect(d,(510,532,2050,908),INK,4)
mark(d,560,626,202,WHITE,LIME)
txt(d,(792,617),'shyam.decode',146,WHITE)
txt(d,(804,804),'AI + TECH, EXPLAINED CLEARLY.',38,LIME)
save(im,'03_YOUTUBE/youtube_banner_2560x1440.png')
# safer area guides
im2=im.copy();dd=ImageDraw.Draw(im2);dd.rectangle((508,508,2052,931),outline='#FF8C7E',width=6);txt(dd,(525,455),'SAFE AREA — GUIDES ONLY',32,'#FF8C7E');save(im2,'03_YOUTUBE/youtube_banner_SAFE_GUIDE.png')
# youtube 1280x720 thumbnail template
im=canvas(1280,720,PAPER);d=ImageDraw.Draw(im)
rect(d,(44,42,1236,678),PAPER,2,outline='#CFCFC4',width=2)
rect(d,(76,75,188,117),INK,3);txt(d,(91,79),'TECH  /  001',25,WHITE)
txt(d,(80,190),'YOUR BIG',110,INK);txt(d,(80,303),'EDITORIAL',110,INK);txt(d,(80,416),'HEADLINE',110,INK)
rect(d,(870,167,1175,558),INK,8);mark(d,922,237,210,WHITE,LIME)
rect(d,(82,604,536,612),LIME,1)
save(im,'03_YOUTUBE/youtube_thumbnail_EDIT_HEADLINE_1280x720.png')
# FB banner master 1640x624 (851x315 ratio)
im=canvas(1640,624,PAPER);d=ImageDraw.Draw(im);tickgrid(d,1640,624,90,True)
mark(d,156,202,218,INK,LIME);txt(d,(410,193),'shyam.decode',111,INK);txt(d,(422,350),'AI  /  TECH  /  EXPLAINERS',34,MUTED)
d.line((415,411,1180,411),fill=LIME,width=9)
save(im,'04_FACEBOOK/facebook_cover_1640x624.png')
im2=im.copy();dg=ImageDraw.Draw(im2);dg.rectangle((210,140,1430,500),outline='#E05B50',width=5);txt(dg,(210,85),'CHECK MOBILE + DESKTOP CROPS',25,'#D8574B');save(im2,'04_FACEBOOK/facebook_cover_CROP_GUIDE.png')
# facebook post 1200x630
im=canvas(1200,630,INK);d=ImageDraw.Draw(im);mark(d,78,86,164,WHITE,LIME);txt(d,(288,92),'shyam.decode',100,WHITE);txt(d,(295,245),'EXPLAINING THE TOOLS',48,LIME);txt(d,(295,307),'BEHIND THE HYPE.',48,LIME);divider(d,295,412,690,'#4B5550');save(im,'04_FACEBOOK/facebook_share_1200x630.png')
# Instagram profile tile 1080 x 1080
im=canvas(1080,1080,PAPER);d=ImageDraw.Draw(im);mark(d,296,245,495,INK,LIME);txt(d,(235,814),'shyam.decode',78,INK);save(im,'05_INSTAGRAM/instagram_square_brand_1080.png')
# story background + story promo
def story_base(bg=INK):
    im=canvas(1080,1920,bg);d=ImageDraw.Draw(im);tickgrid(d,1080,1920,98,bg!=INK);return im,d
im,d=story_base();txt(d,(84,186),'TECH,',154,WHITE);txt(d,(84,340),'WITHOUT',154,WHITE);txt(d,(84,494),'THE NOISE.',154,LIME)
mark(d,210,858,660,WHITE,LIME);txt(d,(125,1680),'shyam.decode',90,WHITE);txt(d,(130,1790),'NEW EXPLAINERS  /  WEEKLY',29,LIME)
save(im,'05_INSTAGRAM/instagram_story_brand_1080x1920.png')
# highlights icons multiple covers
icons={'AI':'AI','TOOLS':'<>','CODE':'{ }','GUIDES':'//','NEWS':'!'}
for name,chars in icons.items():
    im=canvas(640,640,INK);d=ImageDraw.Draw(im)
    d.ellipse((54,54,586,586),outline='#3C4841',width=4)
    f=F(140 if len(chars)<3 else 100)
    bb=d.textbbox((0,0),chars,font=f);xx=320-(bb[2]-bb[0])/2;yy=302-(bb[3]-bb[1])/2-bb[1]
    d.text((xx,yy),chars,font=f,fill=WHITE)
    d.ellipse((447,117,485,155),fill=LIME)
    save(im,f'05_INSTAGRAM/highlight_{name.lower()}_640.png')
# 1080x1920 editable reel cover template. Headline in grid-safe 240-1680
def reel_cover(title,sub,variant):
    im=canvas(1080,1920, PAPER if variant=='light' else INK);d=ImageDraw.Draw(im)
    dark=variant=='dark';fg=WHITE if dark else INK;soft='#87938A' if dark else MUTED
    tickgrid(d,1080,1920,110,not dark)
    rect(d,(75,260,345,324),LIME,7);txt(d,(97,271),'SHYAM  /  TECH',31,INK)
    y=475
    for line in title.split('|'):txt(d,(74,y),line,134,fg);y+=151
    txt(d,(84,1120),sub,41,soft,False)
    # engineered graphic: two precisely aligned planes
    rect(d,(88,1330,957,1556), '#252B29' if dark else '#DFE1D4',12)
    rect(d,(140,1387,527,1498), LIME,7);txt(d,(165,1415),'01  /  INPUT',32,INK)
    d.line((546,1442,661,1442),fill=fg,width=6);d.polygon([(672,1442),(650,1427),(650,1458)],fill=fg)
    txt(d,(695,1414),'OUTPUT',40,fg)
    save(im,f'06_REEL_TEMPLATES/reel_cover_{variant}_1080x1920.png')
reel_cover('YOUR|STRONG|HOOK','TOPIC  /  NEW REEL','dark')
reel_cover('YOUR|STRONG|HOOK','TOPIC  /  NEW REEL','light')
# Topic-agnostic 1080x1350 feed post
im=canvas(1080,1350,PAPER);d=ImageDraw.Draw(im);txt(d,(76,119),'ONE IDEA.',119,INK);txt(d,(76,256),'MADE CLEAR.',119,INK);rect(d,(76,450,1004,1000),INK,12);mark(d,334,547,420,WHITE,LIME);txt(d,(79,1162),'shyam.decode',65,INK);save(im,'06_REEL_TEMPLATES/instagram_feed_1080x1350.png')
# blank title overlays with transparent background
for name,color in [('dark',INK),('light',WHITE)]:
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    txt(d,(70,94),'YOUR HOOK',102,color)
    save(im,f'06_REEL_TEMPLATES/title_overlay_{name}_transparent.png')
# outro frame sequence, fixed 2.4sec, 30 fps, text-only centered handle, no other element; render at 720x1280 then high-res keyframes. Minimal elegant.
OUT_W,OUT_H=720,1280;duration=72
font=F(72)
dummy=ImageDraw.Draw(Image.new('RGB',(1,1)))
handle='@shyam.decode';bbox=dummy.textbbox((0,0),handle,font=font);tw=bbox[2];tx=(OUT_W-tw)//2;ty=OUT_H//2-52
for i in range(duration):
    im=canvas(OUT_W,OUT_H,INK);d=ImageDraw.Draw(im)
    # reveal completes at 22 frames, then hold
    p=max(0,min(1,(i-3)/21));p=p*p*(3-2*p)
    textlayer=Image.new('RGBA',(OUT_W,OUT_H),(0,0,0,0));dd=ImageDraw.Draw(textlayer);dd.text((tx,ty),handle,font=font,fill=WHITE)
    mask=Image.new('L',(OUT_W,OUT_H),0);md=ImageDraw.Draw(mask);md.rectangle((tx,0,tx+round(tw*p),OUT_H),fill=255)
    im.paste(textlayer,(0,0),Image.composite(textlayer.getchannel('A'),Image.new('L',(OUT_W,OUT_H),0),mask))
    if i in [0,6,12,18,24,71]:save(im,f'07_OUTRO/keyframe_{i:03d}.png')
    # use direct frames in temp, delete after video encode
    (R/'07_OUTRO'/'frames').mkdir(exist_ok=True)
    im.save(R/'07_OUTRO'/'frames'/f'frame_{i:03d}.png')
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','30','-i',str(R/'07_OUTRO'/'frames'/'frame_%03d.png'),'-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-t','2.4','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','fast','-c:a','aac','-b:a','128k','-shortest',str(R/'07_OUTRO'/'handle_only_720x1280_2p4s.mp4')]
subprocess.run(cmd,check=True);shutil.rmtree(R/'07_OUTRO'/'frames')
# SVG outro editable
svgsave('07_OUTRO/outro_handle_editable.svg',1080,1920,f'<text x="540" y="980" text-anchor="middle" fill="{WHITE}" font-family="Inter Display, Inter, sans-serif" font-size="106" font-weight="750" letter-spacing="-3">@shyam.decode</text>',INK)
# brand colors CSS / json
cfg={'brand':'Shyam.Decoded','handle':'@shyam.decode','style':'editorial minimalism; typography before effects','colors':COLORS,'fonts':{'headlines':'Inter Display Bold','body':'Inter Regular','backup_devanagari':'Noto Sans Devanagari'},'design':{'stroke':'crisp geometric marks; no decorative neon glows','logo':'abstract corner brackets + diagonal decode slash; lime registration dot','reel_outro_sec':2.4,'reel_outro_fps':30,'outro_text':'@shyam.decode','educational_watermark':False},'social_sizes':{'youtube_banner':[2560,1440],'youtube_safe_zone':[1544,423],'facebook_cover':[1640,624],'instagram_story':[1080,1920],'instagram_reel_cover':[1080,1920],'profile_avatar':[1024,1024]}}
(R/'08_BRAND_GUIDE'/'brand_tokens.json').write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf-8')
(R/'08_BRAND_GUIDE'/'colors.css').write_text(':root {\n'+''.join(f'  --sd-{k.replace("_","-")}: {v};\n' for k,v in COLORS.items())+'}\n',encoding='utf-8')
(R/'08_BRAND_GUIDE'/'README.md').write_text('''# SHYAM.DECODED — BRAND KIT V1

**Official handle: `@shyam.decode`**

## Identity
Editorial minimalism, not generic AI art. Strong typesetting, precise geometric decoding mark, near-black and warm paper with one lime signal accent. No robots, glowing brains, floating dashboards, excessive gradients, or stock graphics.

## Files
- `01_LOGOS`: editable SVG symbols/wordmarks, transparent PNG logos, dark/light variants.
- `02_PROFILE`: 1024px and 320px avatars for Instagram, YouTube and Facebook; circular safe area.
- `03_YOUTUBE`: channel art 2560×1440, safe-zone guide, 1280×720 thumbnail starting template.
- `04_FACEBOOK`: cover master 1640×624, crop guide, 1200×630 share image.
- `05_INSTAGRAM`: profile square art, story graphic, highlight icons.
- `06_REEL_TEMPLATES`: dark/light 1080×1920 covers, feed template, transparent text overlays.
- `07_OUTRO`: handle-only 2.4s silent MP4, six reveal stills, editable SVG.
- `08_BRAND_GUIDE`: tokens JSON, CSS variables, this guide.
- `09_PREVIEWS`: a contact sheet of the exported assets.

## Typography
Use *Inter Display Bold* for short headlines, *Inter Regular* for informational text. For narration and any Hindi on-screen text use correctly shaped Devanagari (e.g., Noto Sans Devanagari) and test at phone width. Font binaries are **not included**; install freely available typefaces through your normal licensed font workflow.

## Colors
Ink `#171B1C` · Warm paper `#F5F4EE` · Acid-lime signal `#C7ED73` · Muted `#737B77` · Hairline `#E5E7DB`.

## Platform guidance
- YouTube: full banner 2560×1440; put critical identity in center ~1544×423 region. Upload the file without SAFE_GUIDE in its name.
- Facebook Page: use the 1640×624 cover, but inspect actual desktop/mobile preview; the crop guide is illustrative and not a guaranteed universal safe area.
- Instagram: 1080×1920 Reel cover, keep the title within the central 1080×1440 grid crop, and inspect Reels action UI before publishing.
- Profile: use `profile_dark_1024.png` across all three platforms; it is designed for circular cropping.
- Never upload any *_GUIDE file as the final image.

## Video identity rules
- Narrator is the project-approved Viraj preset; this kit does not alter voice settings.
- Educational frames have no watermark/handle. Only final outro shows **@shyam.decode**.
- Outro MP4 is a silent, 30 FPS, 2.40s **720×1280** preview; upscale or re-render with the supplied vector/layout for final 1080×1920.
- Any other image generated for episode covers should be scene-specific and use these tokens, not the same hero illustration for each upload.

## Editing
SVG sources are editable vector shapes/text. Keep mark proportions; do not stretch. Re-render with the available renderer/CairoSVG after edits. For live use, verify font fallback in your editor. Text in SVG is editable, not converted to curves.

## Required publishing QA
Review: actual channel banner previews, circular avatar crop, every final cover on device, correct @shyam.decode spelling, outro end-frame readability, and platform UI overlays. Do not claim those reviews complete without accessing platform previews.
''',encoding='utf-8')
# contact sheet
thumbs=[('ICON','02_PROFILE/profile_dark_1024.png'),('WORDMARK','01_LOGOS/wordmark_light.png'),('YOUTUBE BANNER','03_YOUTUBE/youtube_banner_2560x1440.png'),('FACEBOOK COVER','04_FACEBOOK/facebook_cover_1640x624.png'),('IG STORY','05_INSTAGRAM/instagram_story_brand_1080x1920.png'),('REEL COVER','06_REEL_TEMPLATES/reel_cover_dark_1080x1920.png'),('REEL COVER LIGHT','06_REEL_TEMPLATES/reel_cover_light_1080x1920.png'),('OUTRO','07_OUTRO/keyframe_071.png')]
sheet=canvas(1600,2080,'#F1F0EB');dr=ImageDraw.Draw(sheet);txt(dr,(58,38),'SHYAM.DECODED',84,INK);txt(dr,(62,134),'ASSET REVIEW  /  V1    •    @shyam.decode',29,MUTED)
for i,(title,rel) in enumerate(thumbs):
    c=i%2;r=i//2;bx=50+c*780;by=226+r*450
    rect(dr,(bx,by,bx+735,by+423),WHITE,12)
    txt(dr,(bx+24,by+16),title,24,INK)
    img=Image.open(R/rel).convert('RGBA');img.thumbnail((680,355),Image.Resampling.LANCZOS)
    x=bx+(735-img.width)//2;y=by+50+(350-img.height)//2
    sheet.paste(img,(x,y),img)
save(sheet,'09_PREVIEWS/brand_kit_overview.png')
# manifest and sanity
files=[p for p in R.rglob('*') if p.is_file()]
sha={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(R/'08_BRAND_GUIDE'/'asset_manifest_sha256.json').write_text(json.dumps(sha,indent=2),encoding='utf-8')
zipfile_path=Path('/mnt/data/Shyam_Decoded_Professional_Brand_Kit_V1.zip')
with zipfile.ZipFile(zipfile_path,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for p in R.rglob('*'):
        if p.is_file():z.write(p,arcname='Shyam_Decoded_Brand_Kit/'+str(p.relative_to(R)))
print('ZIP',zipfile_path,zipfile_path.stat().st_size,'files',len(list(R.rglob('*'))))
print('PREVIEW',R/'09_PREVIEWS/brand_kit_overview.png')
