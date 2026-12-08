# Python 3 | Lower lookbook panel for the GitHub profile | Pillow / NumPy
from functools import lru_cache
import math
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from animate_engraving import ART

@lru_cache(maxsize=2)
def portraits(side):
    image = Image.open(ART / 'velvet-lookbook-source.webp').convert('RGBA')
    half = image.width // 2
    tile = image.crop((side * half, 0, (side + 1) * half, image.height))
    tile = tile.crop(tile.getchannel('A').getbbox())
    return tile

def cover_study(width, height, t, side):
    # Periodic opposing camera moves and light passes, instead of bouncing sprites.
    beat = math.tau * t
    polarity = 1 - 2 * side
    breathe = .5 - .5 * math.cos(beat + .48 * side)
    tilt = math.sin(beat) * polarity
    scale = height * (1.29 + .10 * breathe)
    model = portraits(side)
    model = model.resize((round(model.width * scale / model.height), round(scale)), Image.Resampling.LANCZOS)
    model = model.rotate(1.8 * tilt, Image.Resampling.BICUBIC, expand=True)
    y, x = np.mgrid[:height, :width]
    ux = x / width
    vy = y / height
    key = np.exp(-((ux - (.54 + .32*tilt))/.34)**2 - ((vy-.38)/.62)**2)
    rng = np.random.default_rng(13 + side)
    grain = rng.normal(0, .72, (height, width))
    dark = np.uint8(np.clip(12 + 19*key + grain, 0, 255))
    card = Image.fromarray(np.dstack((dark+1, dark, dark-1, np.full_like(dark,255))))
    dx = round((width-model.width)/2 + polarity*width*.035 + tilt*width*.08)
    dy = round(-height*(.024 + .039*breathe))
    card.alpha_composite(model,(dx,dy))
    values = np.asarray(card.convert('L')).astype(np.float32)
    # A chromed moving softbox, limited to existing texture; no white wipe over text.
    shine = np.exp(-((ux + .19*vy - (.56 + .43*tilt))/.21)**2)
    edge = np.clip((vy-.77)/.28,0,1)**2
    tone = np.uint8(np.clip(values*(1 + .22*shine - .62*edge) + grain*.75,0,254))
    result = Image.fromarray(np.dstack((tone+1,tone,np.maximum(tone,1)-1,np.full_like(tone,255))))
    pen=ImageDraw.Draw(result)
    pen.rectangle((0,0,width-1,height-1),outline='#625b53')
    for sx, sy in ((1,1),(-1,1),(1,-1),(-1,-1)):
        cx=0 if sx==1 else width-1
        cy=0 if sy==1 else height-1
        pen.line((cx,cy+sy*8,cx,cy,cx+sx*8,cy),fill='#a8a092')
    return result
