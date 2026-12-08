# Python 3 / Pillow: original pixel-art dance sprite for hawuj's GitHub README.
from math import sin, pi
from PIL import Image, ImageDraw, ImageSequence
from pathlib import Path

BG='#f4edf9'
INK='#292332'
LAV='#b99de4'
DIM='#e1d5ee'
DARK='#494058'
LIGHT='#fff9f0'
SHADOW='#847193'
SKIN='#e9b998'
HAIR='#17151d'
def dance(i):
    phase=(i % 12)/12
    direction = 1 if sin(phase*2*pi)>=0 else -1
    x=42+round(8*sin(phase*2*pi))+(2 if i>=12 else 0)
    jump=round(5*abs(sin(phase*2*pi)))
    y=14-jump
    im=Image.new('RGB',(82,47),BG)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,81,46),outline=INK)
    d.rectangle((2,2,79,44),outline=DIM)
    for k in range(3):
        for j in range(15):
            if (k+j)%2==0:
                d.rectangle((4+j*5,40+k,8+j*5,40+k),fill=DIM)
    d.line((5,39,76,39),fill=SHADOW)
    d.ellipse((x-9+i%2,36,x+9-i%2,39), fill=DIM)
    for sx,sy in [(12,13),(65,9),(71,27),(10,29)]:
        d.line((sx-2,sy,sx+2,sy),fill=LAV)
        d.line((sx,sy-2,sx,sy+2),fill=LAV)
    # Articulated sleeves and shoes. The lateral step swaps the leading foot.
    lfoot=x-5-(3 if direction==1 else 0)
    rfoot=x+5+(3 if direction==-1 else 0)
    d.line([(x-3,y+17),(x-4,y+21),(lfoot,y+23)],fill=INK,width=4)
    d.line([(x+3,y+17),(x+5,y+21),(rfoot,y+23)],fill=INK,width=4)
    d.rectangle((lfoot-3,y+23,lfoot+1,y+25),fill=HAIR)
    d.rectangle((rfoot-1,y+23,rfoot+3,y+25),fill=HAIR)
    d.line((lfoot-3,y+24,lfoot+1,y+24),fill=LAV)
    d.line((rfoot-1,y+24,rfoot+3,y+24),fill=LAV)
    for side in (-1,1):
        up=side==direction
        elbow=(x+side*9,y+(8 if up else 16))
        hand=(x+side*12,y+(5 if up else 14))
        d.line([(x+side*5,y+11),elbow,hand],fill=INK,width=4)
        d.point(hand,fill=SKIN)
    d.rounded_rectangle((x-6,y+8,x+6,y+19),radius=3,fill=HAIR)
    d.rectangle((x-4,y+11,x+4,y+17),fill=DARK)
    d.line((x-2,y+11,x-1,y+14),fill=LIGHT)
    d.line((x+2,y+11,x+1,y+14),fill=LIGHT)
    d.rectangle((x-5,y-2,x+5,y+7),fill=HAIR)
    d.rectangle((x-4,y,x+4,y+5),fill=SKIN)
    d.rectangle((x-5,y-3,x+4,y-1),fill=INK)
    d.rectangle((x-2,y-2,x+6,y),fill=INK)
    d.line((x-5,y+2,x+5,y+2),fill=HAIR,width=2)
    d.point((x-2,y+2),fill=LAV);d.point((x+3,y+2),fill=LAV)
    d.point((x+1,y+5),fill=LIGHT)
    if i%4 in (1,2):
        sy=15+((i%3)-1)
        d.line((56,sy,56,sy-5,59,sy-6),fill=SHADOW,width=1)
        d.rectangle((54,sy-1,56,sy),fill=SHADOW)
    return im.resize((246,141),Image.Resampling.NEAREST)
frames=[dance(i) for i in range(24)]+[dance(0)]
frames[0].save('shuffle.png',optimize=True)
frames[0].save('shuffle.gif',save_all=True,append_images=frames[1:],duration=[100]*24+[280],optimize=True)
with Image.open('shuffle.gif') as f:
    assert f.n_frames>=20 and 'loop' not in f.info
    assert len({im.copy().convert('RGB').tobytes() for im in ImageSequence.Iterator(f)})>=12
    print(f.n_frames, Path('shuffle.gif').stat().st_size)
