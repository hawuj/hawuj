# Python 3 | GitHub profile HD animation | Pillow + libwebp, NumPy, SciPy, Cairo/librsvg
from pathlib import Path
import math
import sys
import re
import numpy as np
from PIL import Image, ImageDraw
from animate_engraving import ART, TAU, raster, gleam
import draw_silver
from PIL import ImageOps, ImageFilter

def save(frames, stem, quality=80):
    durations=[round((i+1)*1000/60)-round(i*1000/60) for i in range(len(frames))]
    target=ART/(stem+'-60.webp')
    frames[0].save(target,save_all=True,append_images=frames[1:],duration=durations,loop=0,
                   method=4,quality=quality,minimize_size=True,background=(0,0,0,0))
    print(target.name,target.stat().st_size,flush=True)

def glint(layer,x,y,r,amount):
    if amount<0.015:return
    a=.13*r
    d=ImageDraw.Draw(layer)
    d.polygon([(x,y-r),(x+a,y-a),(x+.73*r,y),(x+a,y+a),(x,y+r),(x-a,y+a),(x-.73*r,y),(x-a,y-a)],
              fill=(250,249,246,round(255*amount)))

def pose(img,spin,dy):
    # Fractional translation prevents 1px jumps on slow sections of the loop.
    cx,cy=img.width/2,img.height/2
    s,c=math.sin(spin),math.cos(spin)
    return img.transform(img.size,Image.Transform.AFFINE,
         (c,s,cx-c*cx-s*(cy+dy),-s,c,cy+s*cx-c*(cy+dy)),Image.Resampling.BICUBIC)

def badges(name,width,expected):
    base,z,text=raster(ART/(name+'.svg'),width)
    cells=re.findall(r'<g><title>[^<]+</title><g transform="translate\(([\d.]+) ([\d.]+)\)"',text)
    assert len(cells)==expected
    overlay=base.copy(); layers=[]
    for xs,ys in cells:
        x,y=float(xs),float(ys)
        box=tuple(round(p*z) for p in (x-9,y-11,x+91,y+91))
        tile=base.crop(box)
        overlay.paste((0,0,0,0),box)
        layers.append((box,tile))
    frames=[]
    for i in range(108):
        frame=overlay.copy(); stars=Image.new('RGBA',frame.size)
        for j,(box,tile) in enumerate(layers):
            # A short staggered sweep keeps the names steady and limits simultaneous changes.
            p=(i/108 - j/len(layers))%1
            span=min(.20,1.46/len(layers))
            if span<=p:
                frame.alpha_composite(tile,box[:2])
                continue
            t=p/span
            envelope=math.sin(math.pi*t)**2
            shiny=gleam(tile,t*1.35-.10,.30*envelope)
            shiny=pose(shiny,.065*math.sin(TAU*t)*envelope,-5.5*z*envelope)
            frame.alpha_composite(shiny,box[:2])
            strength=math.exp(-((t-.53)/.10)**2)*.87
            glint(stars,box[0]+tile.width*.73,box[1]+tile.height*.25,7*z,strength)
        frame.alpha_composite(stars)
        frames.append(frame)
    save(frames,name,69)

def sheen(source, stem, total, quality):
    src=np.asarray(source)
    y,x=np.ogrid[:source.height,:source.width]
    u=(x+.38*y)/(source.width+.38*source.height)
    frames=[]
    for i in range(total):
        t=i/total
        center=.51-.40*math.cos(TAU*t)
        a=np.maximum(0,1-np.abs(u-center)/.052)**2
        a*=.59+.13*math.sin(TAU*t)
        rgba=src.copy()
        rgba[:,:,:3]=np.rint(rgba[:,:,:3]+(255.-rgba[:,:,:3])*a[:,:,None]).astype('uint8')
        frame=Image.fromarray(rgba)
        glow=Image.new('RGBA',frame.size)
        for off,xf,yf in [(.23,.23,.25),(.63,.68,.32),(.83,.76,.72)]:
            q=math.exp(-((t-off)/.040)**2)
            glint(glow,int(xf*source.width),int(yf*source.height),10*q,q*.9)
        # A small travelling reflection keeps the reversals visible.
        bx=.72*source.width+23*math.cos(TAU*t)
        by=.20*source.height+9*math.sin(TAU*t)
        glint(glow,bx,by,3.6,.56+.23*math.sin(2*TAU*t))
        frame.alpha_composite(glow)
        frames.append(frame)
    save(frames,stem,quality)

def word():
    src,_z,_text=raster(ART/'hawuj-wordmark.svg',440)
    sheen(src,'hawuj-wordmark',108,72)

def mascot():
    p=ART/'render-final-dance.py'
    src=p.read_text().split('out=Path(__file__).parent',1)[0]
    src=src.replace('def frame(i):','def frame(i):').replace('return img.resize((W,W),Image.Resampling.LANCZOS)','return img.resize((248,248),Image.Resampling.LANCZOS)')
    scope={}
    exec(compile(src,str(p),'exec'),scope)
    scope['S']=4
    save([scope['frame'](54*i/120) for i in range(120)],'final-dance',70)

def logo():
    # Render the original trademark drawing with antialiased edges. Keep the
    # approved silhouette; the controlled light sweep changes small regions.
    raw=Image.open(ART/'chrome-hearts.png').convert('RGBA')
    mask=ImageOps.invert(Image.alpha_composite(Image.new('RGBA',raw.size,'white'),raw).convert('L'))
    mask=mask.crop(mask.point(lambda a:255 if a>120 else 0).getbbox())
    r=496/max(mask.size)
    mask=mask.resize(tuple(round(v*r) for v in mask.size),Image.Resampling.LANCZOS)
    canvas=Image.new('L',(560,560)); canvas.paste(mask,((560-mask.width)//2,(560-mask.height)//2))
    canvas=canvas.point(lambda a:round(255*min(1,max(0,(a-30)/178))))
    heights=np.asarray(canvas,dtype=float)/255
    from scipy.ndimage import gaussian_filter
    dy,dx=np.gradient(gaussian_filter(heights,.9))
    yy,xx=np.mgrid[:560,:560]
    v=np.mod((yy*.86+xx*.42)/560+dx*.16-dy*.13,.36)/.36
    l=np.interp(v,[0,.17,.29,.42,.55,.69,.86,1],[52,108,225,249,97,108,223,52])
    l=np.uint8(np.clip(l+145*(-dx-dy),28,255))
    base=Image.fromarray(np.dstack([l,l,l,np.asarray(canvas)]))
    sheen(base,'chrome-hearts-silver',84,64)

if __name__=='__main__':
    tasks={'logo':logo,'word':word,'dance':mascot,
           'desktop':lambda:badges('final-stack',900,7),
           'mobile':lambda:badges('final-stack-mobile',640,7),
           'extra':lambda:badges('final-stack-extra',640,12)}
    for arg in sys.argv[1:] or tasks:
        tasks[arg]()
