# Python 3 / Pillow: rasterize the seven Profile README motion badges.
"""Each badge moves once; the last frame is the same as the first."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageSequence
FONTS = Path('/usr/share/fonts/truetype/dejavu')
def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)
LABEL_FONT = font('DejaVuSansMono-Bold.ttf', 21)
GLYPH_FONT = font('DejaVuSans-Bold.ttf', 15)
COLORS = [
 ('python','PYTHON','#83b8fa'), ('cpp','C++','#a6affc'),
 ('csharp','C#','#deabf5'), ('php','PHP','#bdbcf6'),
 ('go','GO','#76d4e5'), ('html','HTML','#ffad82'), ('css','CSS','#b3e897'),
]
BG='#14241e'
DIVIDER='#3e584a'
WHITE='#f5f0dd'
def draw_mark(d, key, color, t):
    tick = math.sin(t * math.tau)
    if key == 'python':
        offset = round(4 * tick)
        d.rounded_rectangle((11+offset,11,32+offset,27), radius=5, fill=color)
        d.rounded_rectangle((20-offset,25,41-offset,41), radius=5, fill='#f7d56d')
        d.rectangle((11+offset,22,25+offset,29), fill=color)
        d.rectangle((29-offset,23,41-offset,31), fill='#f7d56d')
        d.ellipse((23+offset,15,25+offset,17),fill=BG)
        d.ellipse((28-offset,35,30-offset,37),fill=BG)
    elif key=='cpp' or key=='csharp':
        d.arc((11,13,35,39),55,305,fill=color,width=4)
        shift=round(3*tick)
        if key=='cpp':
            d.text((38+shift,26),'++',fill=color,font=GLYPH_FONT,anchor='mm')
        else:
            d.line((35+shift,32,38+shift,20),color,2)
            d.line((40+shift,32,43+shift,20),color,2)
            d.line((34+shift,24,45+shift,24),color,2)
            d.line((33+shift,28,44+shift,28),color,2)
    elif key=='php':
        pulse = round(2 * tick)
        d.ellipse((8-pulse,14+pulse,43+pulse,38-pulse),outline=color,width=2)
        d.text((25,25),'php',font=GLYPH_FONT,anchor='mm',fill=color)
    elif key=='go':
        offset=round(4*tick)
        d.line((8,23,15+offset,23),fill=color,width=2)
        d.line((5,29,15+offset,29),fill=color,width=2)
        d.text((31+max(0,offset),25),'GO',font=GLYPH_FONT,anchor='mm',fill=color)
    else:
        d.line([(13,12),(39,12),(36,35),(26,41),(16,35),(13,12)], fill=color,width=2)
        s=round(3*tick)
        if key=='html':
            d.line([(23+s,20),(18+s,25),(23+s,30)], fill=color,width=2)
            d.line([(29-s,20),(34-s,25),(29-s,30)], fill=color,width=2)
        else:
            for i in range(3):
                y=20+5*i
                end = round(3*math.sin((t+i*.13)*math.tau))
                d.line((19,y,31+end,y),fill=color,width=2)
def make_badge(index, key, label, color):
    width=60+15*len(label)
    frames=[]
    for k in range(15):
        t=max(0,min(1,(k-index*.38)/9.5))
        if k==14: t=0
        im=Image.new('RGB',(width,52),BG); d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,width-1,51),radius=7,outline=DIVIDER,width=2)
        d.line((51,10,51,41),fill=DIVIDER,width=2)
        d.text((58,26),label,fill=WHITE,font=LABEL_FONT,anchor='lm')
        draw_mark(d,key,color,t)
        frames.append(im)
    path=Path('badges')/f'{key}.gif'
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=[120]*14+[275],optimize=True)
    with Image.open(path) as gif:
        assert gif.n_frames >= 5 and 'loop' not in gif.info
        unique={f.convert('RGB').tobytes() for f in ImageSequence.Iterator(gif)}
        assert len(unique)>=4
        return gif.n_frames, path.stat().st_size
if __name__=='__main__':
    for index,spec in enumerate(COLORS):
        print(spec[0], *make_badge(index,*spec))
