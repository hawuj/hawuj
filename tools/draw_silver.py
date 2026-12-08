# Python 3 | Profile README media | Pillow, NumPy and SciPy
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'art'
if not ART.is_dir(): ART=Path.cwd()
TAU=math.tau

def gif(frames,name,duration):
    result=[]
    palette=Image.new('P',(1,1))
    colors=[(min(255,round(x*255/47)),)*3 for x in range(48)]
    colors += [(0,0,0)]*(256-len(colors))
    palette.putpalette([c for triplet in colors for c in triplet])
    for f in frames:
        a=np.asarray(f.getchannel('A'))
        p=f.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE)
        p.paste(255,mask=Image.fromarray(np.uint8(a<112)*255))
        p.info['transparency']=255
        result.append(p)
    result[0].convert('RGBA').save(ART/(name+'.png'), optimize=True)
    result[0].save(ART/(name+'.gif'),save_all=True,append_images=result[1:],duration=duration,loop=0,transparency=255,disposal=2,optimize=False,background=255)

def bez_star(draw,x,y,r,alpha):
    if alpha<0.25: return
    # A sparse four-ray specular glint, with no full-screen flash.
    k=.125*r; color=(255,255,255,round(255*min(1,alpha*2)))
    draw.polygon([(x,y-r),(x+k,y-k),(x+.76*r,y),(x+k,y+k),(x,y+r),(x-k,y+k),(x-.76*r,y),(x-k,y-k)],fill=color)
    if r>4:
        draw.ellipse((x-1.5,y-1.5,x+1.5,y+1.5),fill='white')

def chrome():
    n=304; scale=2
    src=Image.open(ART/'chrome-hearts.png').convert('RGBA')
    b=ImageOps.invert(Image.alpha_composite(Image.new('RGBA',src.size,'white'),src).convert('L'))
    b=b.crop(b.point(lambda a:255 if a>120 else 0).getbbox())
    ratio=(n*scale-61)/max(b.size); b=b.resize(tuple(round(v*ratio) for v in b.size),Image.Resampling.LANCZOS)
    mask=Image.new('L',(n*scale,n*scale)); mask.paste(b,((n*scale-b.width)//2,(n*scale-b.height)//2))
    a=np.asarray(mask)/255
    inside=a>.49
    dist=distance_transform_edt(inside)
    outside=distance_transform_edt(~inside)
    height=gaussian_filter(2*np.minimum(dist/5,1)+1.4*np.tanh((dist-outside)/4.0),1.1)
    gy,gx=np.gradient(height)
    yy,xx=np.mgrid[:n*scale,:n*scale]; x=xx/(n*scale); y=yy/(n*scale)
    outline=np.clip(1.78-outside,0,1)*.74
    points=[(.26,.22),(.67,.22),(.84,.46),(.65,.78),(.33,.73),(.44,.41)]
    points=[tuple(min(zip(*np.nonzero(inside)),key=lambda yx:(yx[0]-py*n*scale)**2+(yx[1]-px*n*scale)**2)) for px,py in points]
    out=[]
    for i in range(36):
        t=TAU*i/36
        angle=.21*math.sin(t); lean=.045*math.cos(t)
        ripple=y*.86+x*.42+.078*math.sin(t)+gx*.13-gy*.10
        roll=np.mod(ripple+.014*np.sin(y*13+x*6),.41)/.41
        reflected=np.interp(roll,[0,.13,.28,.42,.50,.63,.79,1],[40,66,166,245,114,65,222,40])
        travel=np.exp(-((x*.75+y*.32-(.53+.35*math.sin(t-.55)))/.071)**2)
        lum=np.clip(reflected+58*travel+40*(-gx-gy)+3*np.sin(67*x+40*y),23,255).astype('uint8')
        face=Image.fromarray(np.dstack([lum,lum,lum,np.uint8(a*255)]))
        rim=Image.fromarray(np.dstack([np.full_like(lum,115)]*3+[np.uint8(outline*255)]))
        layer=Image.new('RGBA',face.size)
        shift=round(5*math.sin(t))+1
        layer.alpha_composite(rim,(shift,5))
        layer.alpha_composite(rim,(shift//2,2))
        layer.alpha_composite(face)
        stars=Image.new('RGBA',face.size); pen=ImageDraw.Draw(stars)
        for j,(py,px) in enumerate(points):
            cycle=((i/36-(.10+.155*j)+.5)%1)-.5
            strength=math.exp(-(cycle/.037)**2)
            bez_star(pen,px,py,22*strength,strength)
        layer.alpha_composite(stars)
        c=n*scale/2
        q=math.cos(angle)
        out.append(layer.transform(layer.size,Image.Transform.AFFINE,(1/q,lean,c-c/q-c*lean,-lean,1,c*lean-4*math.cos(t)),Image.Resampling.BICUBIC).resize((n,n),Image.Resampling.LANCZOS))
    gif(out,'chrome-hearts-silver',100)

def dance():
    s=3
    # Choreographed running-man/shuffle: planted toe, lift, landing, then mirror.
    # Each row is torso bob, hip x, and two (knee x/y, ankle x/y) chains.
    keys=[
      (1,-2,[-5,44,-23,58],[12,37,13,54]),
      (0,0,[-12,48,-21,62],[15,33,22,48]),
      (-2,2,[-9,49,-9,63],[21,43,30,56]),
      (0,3,[-4,48,-2,62],[16,49,28,63]),
      (2,2,[-10,40,-12,57],[8,46,23,63]),
      (0,0,[-15,37,-22,49],[10,49,15,62]),
      (-2,-2,[-20,43,-28,57],[7,49,8,63]),
      (0,-3,[-16,49,-28,63],[4,47,1,62]),
    ]
    out=[]
    for i in range(32):
        t=i/4; k=int(t); u=t-k; u=u*u*(3-2*u)
        p,q=keys[k],keys[(k+1)%len(keys)]
        b,h=(p[j]*(1-u)+q[j]*u for j in [0,1])
        legs=[np.array(p[j])*(1-u)+np.array(q[j])*u for j in [2,3]]
        f=Image.new('RGBA',(180*s,85*s)); d=ImageDraw.Draw(f)
        def xy(pt):return (round((90+pt[0])*s),round((8+pt[1])*s))
        def line(points,w,c):d.line([xy(v) for v in points],fill=c,width=round(w*s),joint='curve')
        def ball(pt,r,fill,outline=None):
            x,y=xy(pt); r*=s
            d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=max(1,s))
        shade='#343434'; silver='#bdbdbd'; flash='#eeeeee'
        lean=4*math.sin(TAU*i/32)
        hip=(h,34+b); neck=(h+lean,18+b)
        for j,l in enumerate(legs):
            knee=(l[0],l[1]); ankle=(l[2],l[3]); toe=(ankle[0]+(-7 if j==0 else 8),ankle[1]+1)
            chain=[hip,knee,ankle,toe]
            line(chain,4.6,shade); line(chain,2.2,silver if j else '#999999')
            line([ankle,toe],2.4,flash)
        for j,direction in enumerate([-1,1]):
            swing=math.sin(TAU*i/32+.25)*direction
            arm=[neck,(h+direction*(10+3*swing),24+b+4*swing),(h+direction*(17+3*swing),23+b+11*swing)]
            line(arm,4,shade);line(arm,1.7,silver)
            ball(arm[-1],2,flash)
        line([neck,hip],6.2,shade);line([neck,hip],3.2,silver)
        line([(neck[0]-1,neck[1]),(hip[0]-.65,hip[1]-1)],1.1,flash)
        ball((neck[0],11+b),7,'#a4a4a4',shade)
        ball((neck[0]-2.4,9+b),2.25,flash)
        line([(neck[0]-1,11+b),(neck[0]+6,11+b)],1.9,shade)
        sweep=math.sin(TAU*i/8)
        for dsign,l in zip([-1,1],legs):
            amount=max(0,dsign*sweep)
            if amount>.28:
                for a0 in range(2):
                    x=l[2]-dsign*(13+2*a0); y=60+3*a0
                    line([(x,y),(x+dsign*(3+8*amount),y)],.85,'#888888')
        out.append(f.resize((180,85),Image.Resampling.LANCZOS))
    gif(out,'silver-shuffle',80)

if __name__=='__main__':
    chrome()
    dance()
