# Python 3 | One synchronized GIF per viewport | Pillow, NumPy, Cairo and librsvg
from pathlib import Path
import argparse
import math
import re
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from animate_engraving import ART,raster,gleam
from choreograph_silver import hinge
from restore_profile_motion import hero_base
from export_profile_hd import glint

FRAMES=96
STEP=20
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
COLORS=23
TRANSPARENT=31
PALETTE=bytes([k for i in range(COLORS) for k in (round(i*255/(COLORS-1)),)*3]+[0]*(96-COLORS*3))

def atlas(name,width,count):
    frame,z,source=raster(ART/(name+'.svg'),width)
    static=frame.copy();tiles=[]
    for x,y in re.findall(r'<g><title>[^<]+</title><g transform="translate\(([\d.]+) ([\d.]+)\)"',source):
        x,y=float(x),float(y)
        box=tuple(round(v*z) for v in (x-9,y-9,x+91,y+91))
        art=frame.crop(box)
        static.paste((0,0,0,0),box)
        tiles.append((box,art))
    assert len(tiles)==count
    return static,tiles,z

def stack(bank,swing,lift,light):
    base,tiles,z=bank
    pad=round(10*z)
    out=Image.new('RGBA',(base.width,base.height+2*pad))
    out.alpha_composite(base,(0,pad))
    for box,tile in tiles:
        # All glyphs are evaluated at the very same phase; names are steady.
        p=hinge(gleam(tile,.52+.33*swing,.25*light),
                (.51*tile.width,.25*tile.height),.070*swing,.22*swing,dy=-5.4*z*lift)
        out.alpha_composite(p,(box[0],box[1]+pad))
    return out

def pendant():
    p=ART/'render-final-dance.py'
    src=p.read_text().split('out=Path(__file__).parent',1)[0]
    scope={};exec(compile(src,str(p),'exec'),scope)
    return scope['frame']

def header(dst,y,caption,size):
    d=ImageDraw.Draw(dst);font=ImageFont.truetype(FONT,size)
    cx=dst.width/2
    w=d.textlength(caption,font=font)
    half=round(w/2)
    d.text((cx,y),caption,font=font,anchor='mt',fill='#292a2a',stroke_width=1,stroke_fill='#ccc9bf')
    for sign in (-1,1):
        d.line((cx+sign*(half+13),y+size/2,cx+sign*(half+36),y+size/2),fill='#91918d',width=1)

def convert(frame):
    a=np.asarray(frame)
    l=np.asarray(frame.convert('L'))
    idx=np.where(a[:,:,3]>108,np.rint(l*((COLORS-1)/255.)),TRANSPARENT).astype('uint8')
    p=Image.frombytes('P',frame.size,idx.tobytes());p.putpalette(PALETTE)
    return p

def make(view):
    mobile=view=='mobile'
    w=460 if mobile else 690
    hero_w=340 if mobile else 360
    mark_w=252 if mobile else 270
    logo=hero_base().resize((hero_w,hero_w),Image.Resampling.LANCZOS)
    text,_,_=raster(ART/'hawuj-wordmark.svg',mark_w)
    word=Image.new('RGBA',(mark_w+26,text.height+34));word.alpha_composite(text,(13,17))
    main=atlas('final-stack-mobile' if mobile else 'final-stack',435 if mobile else 656,7)
    extra=atlas('final-stack-extra',427 if mobile else 462,12)
    dance=pendant()
    main_h=main[0].height+2*round(main[2]*10)
    extra_h=extra[0].height+2*round(extra[2]*10)
    logo_y=-3
    word_y=hero_w-12
    h1=word_y+word.height+19
    main_y=h1+24
    h2=main_y+main_h+18
    extra_y=h2+23
    dance_y=extra_y+extra_h+14
    h=dance_y+112
    neutral=Image.new('RGBA',(w,h))
    header(neutral,h1,'ĐỒ NGHỀ',17)
    header(neutral,h2,'ĐANG KHÁM PHÁ',15)
    pos={'logo':(logo_y,logo_y+hero_w),'wordmark':(word_y,word_y+word.height),
         'primary':(main_y,main_y+main_h),'extra':(extra_y,extra_y+extra_h),'pendant':(dance_y,dance_y+108)}
    active_frames=[]
    def lay(out,img,y):
        out.alpha_composite(img,((w-img.width)//2,y))
    for i in range(FRAMES):
        phase=i*math.tau/FRAMES
        swing=math.sin(phase)
        lift=(1-math.cos(phase))/2
        light=.23+.77*lift
        p=neutral.copy()
        hero=gleam(logo,.57+.30*swing,.33*light)
        spec=Image.new('RGBA',hero.size)
        strength=max(0,1-abs(i/FRAMES-.48)/.115)
        glint(spec,.71*hero_w,.36*hero_w,8.3*strength,.81*strength)
        hero.alpha_composite(spec)
        lay(p,hinge(hero,(hero_w*.5,hero_w*.13),.103*swing,.32*swing,dy=-5.5*lift),logo_y)
        letters=gleam(word,.48+.37*swing,.38*light)
        lay(p,hinge(letters,(word.width/2,word.height/2),.016*swing,.11*swing,dy=-7*lift),word_y)
        lay(p,stack(main,swing,lift,light),main_y)
        lay(p,stack(extra,swing,lift,light),extra_y)
        charm=dance(i*54/FRAMES).resize((110,110),Image.Resampling.LANCZOS)
        lay(p,hinge(charm,(55,23),.041*swing,dy=-4*lift),dance_y)
        if i==0:
            p.save(ART/f'profile-one-loop-{view}.png',optimize=True)
        active_frames.append(convert(p))
    dest=ART/f'profile-one-loop-{view}.gif'
    active_frames[0].save(dest,save_all=True,append_images=active_frames[1:],duration=STEP,loop=0,
        transparency=TRANSPARENT,background=TRANSPARENT,disposal=2,palette=PALETTE,optimize=False)
    print(view,w,h,pos,dest.stat().st_size,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('view',choices=('mobile','desktop'))
    make(parser.parse_args().view)
