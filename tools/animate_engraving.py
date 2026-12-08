# Python 3 | Animate the approved SVG engravings for GitHub | Pillow, NumPy, Cairo, librsvg
from pathlib import Path
from tempfile import TemporaryDirectory
import ctypes as c
import math
import re
import numpy as np
from PIL import Image, ImageDraw

ART=Path(__file__).resolve().parents[1]/'art'
R=c.CDLL('librsvg-2.so.2'); C=c.CDLL('libcairo.so.2'); G=c.CDLL('libgobject-2.0.so.0')
P,S,I,D=c.c_void_p,c.c_char_p,c.c_int,c.c_double
COUNT=22
TAU=math.tau

def fn(lib,name,args,result):
    f=getattr(lib,name);f.argtypes=args;f.restype=result;return f

def raster(file, width):
    text=file.read_text()
    vw,vh=map(float,re.search(r'viewBox="0 0 (\d+) (\d+)"',text).groups())
    ratio=width/vw
    size=(width,round(vh*ratio))
    handle=fn(R,'rsvg_handle_new_from_file',[S,P],P)(bytes(file),None)
    surface=fn(C,'cairo_image_surface_create',[I,I,I],P)(0,*size)
    context=fn(C,'cairo_create',[P],P)(surface)
    fn(C,'cairo_scale',[P,D,D],None)(context,ratio,ratio)
    assert fn(R,'rsvg_handle_render_cairo',[P,P],I)(handle,context)
    with TemporaryDirectory() as temp:
        png=Path(temp)/'vector.png'
        assert fn(C,'cairo_surface_write_to_png',[P,S],I)(surface,bytes(png))==0
        image=Image.open(png).convert('RGBA')
    fn(C,'cairo_destroy',[P],None)(context)
    fn(C,'cairo_surface_destroy',[P],None)(surface)
    fn(G,'g_object_unref',[P],None)(handle)
    return image,ratio,text

def gleam(image,phase,strength):
    rgb=np.array(image)
    h,w=rgb.shape[:2]
    y,x=np.ogrid[0:h,0:w]
    stripe=np.exp(-((x + .48*y-w*phase)/max(3,w*.081))**2)
    blend=(stripe*strength)[...,None]
    rgb[:,:,:3]=np.round(rgb[:,:,:3]*(1-blend)+blend*255).astype('uint8')
    return Image.fromarray(rgb)

def sparkle(layer,x,y,r):
    if r<2.8: return
    k=.14*r
    pen=ImageDraw.Draw(layer)
    pen.polygon([(x,y-r),(x+k,y-k),(x+.68*r,y),(x+k,y+k),(x,y+r),(x-k,y+k),(x-.68*r,y),(x-k,y-k)], fill=(246,246,242,255))
    pen.point((x,y),fill='white')

def finish(frames,path):
    colors=[]
    for i in range(40):
        v=round(i*255/39); tint=round(math.sin(i*math.pi/39)*2)
        colors.extend((min(v+tint,255),v,max(v-tint,0)))
    colors += [0]*(768-len(colors))
    pats=[]
    for frame in frames:
        rgba=np.asarray(frame)
        luma=np.asarray(frame.convert('L'))
        p=Image.fromarray(np.where(rgba[:,:,3]<104,255,np.rint(luma*39./255)).astype('uint8')).convert('P')
        p.putpalette(colors)
        pats.append(p)
    pats[0].save(path,save_all=True,append_images=pats[1:],duration=110,loop=0,transparency=255,background=255,disposal=2,optimize=False,palette=bytes(colors))

def badges(name,width,expected):
    base,z,text=raster(ART/(name+'.svg'),width)
    cells=re.findall(r'<g><title>[^<]+</title><g transform="translate\(([\d.]+) ([\d.]+)\)"',text)
    assert len(cells)==expected
    overlay=base.copy()
    layers=[]
    for xs,ys in cells:
        x,y=float(xs),float(ys)
        box=tuple(round(p*z) for p in (x-6,y-8,x+88,y+90))
        item=base.crop(box)
        assert item.getbbox()
        overlay.paste((0,0,0,0),box)
        layers.append((box,item))
    frames=[]
    for k in range(COUNT):
        t=k/COUNT
        frame=overlay.copy()
        for j,(box,img) in enumerate(layers):
            phase=(t-j*.134)%1
            wave=TAU*phase
            offset=round(-(.5-.5*math.cos(wave))*7*z)
            spin=5.0*math.sin(wave)
            metal=gleam(img, .1+phase*1.18, .35)
            metal=metal.rotate(spin,Image.Resampling.BICUBIC)
            frame.alpha_composite(metal,(box[0],box[1]+offset))
            strength=math.exp(-(((phase-.45+.5)%1-.5)/.058)**2)
            sparkle(frame,round(box[0]+metal.width*.7),round(box[1]+metal.height*.28+offset),6*z*strength)
        frames.append(frame)
    finish(frames,ART/(name+'-motion.gif'))

def name_motion():
    src,_z,_text=raster(ART/'hawuj-wordmark.svg',248)
    frames=[]
    for k in range(COUNT):
        t=k/COUNT
        th=TAU*t
        shift=round(3.8*math.sin(th))
        pose=gleam(src,1.45*t-.12,.47).rotate(-2.9*math.sin(th),Image.Resampling.BICUBIC)
        frame=Image.new('RGBA',(src.width,src.height+16))
        frame.alpha_composite(pose,(0,8+shift))
        peak=math.exp(-(((t-.38+.5)%1-.5)/.073)**2)
        sparkle(frame,174,27+shift,7.2*peak)
        frames.append(frame)
    finish(frames,ART/'hawuj-wordmark-motion.gif')

if __name__=='__main__':
    name_motion()
    badges('final-stack',560,7)
    badges('final-stack-mobile',400,7)
    badges('final-stack-extra',420,12)
