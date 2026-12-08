# Python 3 | 50 fps transparent GIFs for the GitHub profile | Pillow, NumPy, Cairo/librsvg
import math
import re
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageOps
from scipy.ndimage import gaussian_filter
from animate_engraving import ART,TAU,raster,gleam
from export_profile_hd import glint,pose

def palette_frame(frame):
    rgba=np.asarray(frame)
    luma=np.asarray(frame.convert('L'))
    index=np.where(rgba[:,:,3]>=114,np.rint(luma*39./255),255).astype('uint8')
    image=Image.frombytes('P',frame.size,index.tobytes())
    image.putpalette(PALETTE)
    return image

PALETTE=bytes([c for i in range(40) for c in (round(i*255/39),)*3]+[0]*(768-120))

def save(frames,name):
    # GIF stores delays in centiseconds. A 20ms interval avoids the
    # common browser clamp on sub-20ms GIF frames.
    ps=[palette_frame(x) for x in frames]
    path=ART/(name+'-swing.gif')
    ps[0].save(path,save_all=True,append_images=ps[1:],duration=20,loop=0,transparency=255,
               background=255,disposal=2,optimize=False,palette=PALETTE)
    print(path.name,path.stat().st_size,flush=True)

def zing(frame,x,y,size,opacity):
    s=Image.new('RGBA',frame.size)
    glint(s,x,y,size,opacity)
    frame.alpha_composite(s)

def hero_base():
    side=448
    raw=Image.open(ART/'chrome-hearts.png').convert('RGBA')
    ink=ImageOps.invert(Image.alpha_composite(Image.new('RGBA',raw.size,'white'),raw).convert('L'))
    ink=ink.crop(ink.point(lambda a:255 if a>120 else 0).getbbox())
    z=376/max(ink.size)
    ink=ink.resize(tuple(round(v*z) for v in ink.size),Image.Resampling.LANCZOS)
    canvas=Image.new('L',(side,side));canvas.paste(ink,((side-ink.width)//2,(side-ink.height)//2))
    canvas=canvas.point(lambda a:round(255*min(1,max(0,(a-30)/177))))
    h=np.asarray(canvas,dtype=float)/255
    dy,dx=np.gradient(gaussian_filter(h,.85))
    yy,xx=np.mgrid[:side,:side]
    v=np.mod((yy*.86+xx*.42)/side+dx*.15-dy*.12,.36)/.36
    l=np.interp(v,[0,.17,.29,.42,.55,.69,.86,1],[48,105,217,249,90,105,226,48])
    l=np.uint8(np.clip(l+138*(-dx-dy),24,255))
    return Image.fromarray(np.dstack([l,l,l,np.asarray(canvas)]))

def hero():
    base=hero_base(); frames=[]
    for i in range(96):
        t=i/96; q=TAU*t; s=base.width/2
        # The pendant turns toward one shoulder, then the other.
        # Perspective squeeze, lean and bob are deliberately visible at 280 px.
        k=1-.21*math.sin(q)**2
        skew=.083*math.sin(q)
        x=11.5*math.sin(q)
        y=11.8*math.cos(q)
        shiny=gleam(base,.53-.47*math.cos(q),.43)
        turn=shiny.transform(shiny.size,Image.Transform.AFFINE,(1/k,skew,s-s/k-skew*s-x/k,-skew,1,skew*s-y),Image.Resampling.BICUBIC)
        frame=pose(turn,.13*math.sin(q),0)
        zing(frame,112+x,110+y,11,math.exp(-((t-.18)/.049)**2))
        zing(frame,318+x,139+y,13,math.exp(-((t-.59)/.056)**2))
        frames.append(frame)
    save(frames,'chrome-hearts')

def word():
    src,_scale,_text=raster(ART/'hawuj-wordmark.svg',316)
    base=Image.new('RGBA',(src.width+34,src.height+36));base.alpha_composite(src,(17,18))
    frames=[]
    for i in range(84):
        t=i/84; q=TAU*t
        shift=-10.6*math.cos(q)
        frame=pose(gleam(base,.49-.49*math.cos(q),.36),.084*math.sin(q),shift)
        zing(frame,237,50+shift,9,math.exp(-((t-.50)/.057)**2))
        frames.append(frame)
    save(frames,'hawuj-wordmark')

def stack(name,width,count):
    base,z,text=raster(ART/(name+'.svg'),width)
    cells=re.findall(r'<g><title>[^<]+</title><g transform="translate\(([\d.]+) ([\d.]+)\)"',text)
    assert len(cells)==count
    layer=base.copy(); tiles=[]
    for xs,ys in cells:
        x,y=float(xs),float(ys)
        box=tuple(round(a*z) for a in (x-9,y-9,x+91,y+91))
        tile=base.crop(box)
        layer.paste((0,0,0,0),box)
        tiles.append((box,tile))
    # Extra space above the first row keeps an airborne icon from clipping.
    pad=round(12*z)
    still=Image.new('RGBA',(layer.width,layer.height+pad));still.alpha_composite(layer,(0,pad))
    frames=[]
    for i in range(86):
        frame=still.copy();highlight=Image.new('RGBA',frame.size)
        for j,(box,tile) in enumerate(tiles):
            a=(i/86 - j/count)%1
            span=.43 if count==7 else .29
            p=a/span
            power=0 if p>=1 else math.sin(math.pi*p)**2
            base_x,base_y=box[0],box[1]+pad
            if power<.006:
                frame.alpha_composite(tile,(base_x,base_y));continue
            rise=-13.7*z*power; spin=.25*math.sin(TAU*p)*power
            shiny=gleam(tile,.34+.59*p,.32*power)
            shifted=pose(shiny,spin,0)
            frame.alpha_composite(shifted,(base_x,base_y+round(rise)))
            intensity=math.exp(-((p-.53)/.12)**2)
            glint(highlight,base_x+tile.width*.71,base_y+tile.height*.27+rise,8*z*intensity,intensity*.9)
        frame.alpha_composite(highlight)
        frames.append(frame)
    save(frames,name)

if __name__=='__main__':
    choices={'hero':hero,'word':word,'desktop':lambda:stack('final-stack',720,7),
             'mobile':lambda:stack('final-stack-mobile',520,7),
             'extra':lambda:stack('final-stack-extra',520,12)}
    for key in sys.argv[1:] or choices:
        choices[key]()
