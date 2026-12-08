# Python 3 | Motion choreography for the GitHub profile | Pillow, NumPy, Cairo/librsvg
import math
import re
import sys
from PIL import Image
from animate_engraving import ART,raster,gleam
from export_profile_hd import glint
from restore_profile_motion import hero_base,PALETTE,palette_frame

def ease(x):
    x=min(1,max(0,x))
    return x*x*x*(10+x*(-15+6*x))

def ends(t,points):
    for (a,y),(b,z) in zip(points,points[1:]):
        if t<=b:
            f=ease((t-a)/(b-a))
            return y+(z-y)*f
    return points[-1][1]

def hinge(img,p,roll,yaw=0,dx=0,dy=0):
    # Affine inverse of a 3D-like turn around a fixed suspension point.
    h=1-.73*yaw*yaw
    skew=.095*yaw
    co,si=math.cos(roll),math.sin(roll)
    a,b,c,d=co*h,co*skew-si,si*h,co+si*skew
    inv=1/(a*d-b*c)
    a,b,c,d=d*inv,-b*inv,-c*inv,a*inv
    x,y=p
    return img.transform(img.size,Image.Transform.AFFINE,
            (a,b,x-a*(x+dx)-b*(y+dy),c,d,y-c*(x+dx)-d*(y+dy)),Image.Resampling.BICUBIC)

def spark(layer,x,y,r,energy):
    if energy<=.02:return
    glint(layer,x,y,r*(.7+.3*energy),energy*.85)

def save(stem,frames,durations):
    target=ART/(stem+'-jewelry.gif')
    result=[palette_frame(frame) for frame in frames]
    result[0].save(target,save_all=True,append_images=result[1:],loop=0,transparency=255,
                   background=255,disposal=2,optimize=False,palette=PALETTE,duration=durations)
    print(target.name,target.stat().st_size,flush=True)

def logo():
    base=hero_base();images=[];timing=[]
    beats=[(0,0),(.54,-1),(1.34,.86),(2.04,-.33),(2.66,0)]
    for i in range(134):
        t=i*.02
        q=ends(t,beats)
        # A quiet lean from the bail rather than a center-axis shake.
        metallic=gleam(base,.59+.34*q,.16+.29*abs(q))
        flecks=Image.new('RGBA',base.size)
        spark(flecks,309,119,12,math.exp(-((t-1.13)/.105)**2))
        metallic.alpha_composite(flecks)
        images.append(hinge(metallic,(224,58),.125*q,.33*q,dy=-5.2*abs(q)))
        timing.append(20)
    timing[-1]+=520
    save('chrome-hearts',images,timing)

def word():
    mark,_,_=raster(ART/'hawuj-wordmark.svg',322)
    base=Image.new('RGBA',(350,154));base.alpha_composite(mark,(14,17))
    images=[];timing=[]
    for i in range(103):
        t=i*.02
        lift=ends(t,[(0,0),(.16,0),(.86,1),(1.16,.88),(2.04,0)])
        sweep=ease((t-.22)/1.54)
        light=gleam(base,-.07+1.52*sweep,.48*lift)
        images.append(hinge(light,(174,83),.010*lift,-.108*lift,dx=2.8*lift,dy=-11.8*lift))
        timing.append(20)
    timing[-1]+=1120
    save('hawuj-wordmark',images,timing)

def badges(name,width,count):
    base,z,text=raster(ART/(name+'.svg'),width)
    origins=re.findall(r'<g><title>[^<]+</title><g transform="translate\(([\d.]+) ([\d.]+)\)"',text)
    assert len(origins)==count
    labels=base.copy();tiles=[]
    for x,y in origins:
        x,y=float(x),float(y)
        box=tuple(round(v*z) for v in (x-9,y-9,x+91,y+91))
        tile=base.crop(box);labels.paste((0,0,0,0),box)
        tiles.append((box,tile))
    pad=round(6*z)
    surface=Image.new('RGBA',(labels.width,labels.height+pad))
    surface.alpha_composite(labels,(0,pad))
    images=[];timing=[]
    delay=.302 if count==7 else .188
    active=.90
    last=(count-1)*delay+active
    for i in range(math.ceil(last*50)+1):
        t=i*.02;frame=surface.copy();sparkles=Image.new('RGBA',frame.size)
        for j,(box,tile) in enumerate(tiles):
            x,y=box[0],box[1]+pad
            local=t-j*delay
            if not 0<local<active:
                frame.alpha_composite(tile,(x,y));continue
            # The first tilt runs around the top edge; the return has two
            # quieter beats. The signature under each charm never moves.
            v=ends(local,[(0,0),(.27,1),(.61,-.37),(.90,0)])
            glow=ease(local/.9);energy=math.sin(math.pi*glow)
            piece=gleam(tile,.12+1.1*glow,.35*energy)
            turn=hinge(piece,(tile.width*.51,tile.height*.24),.14*v,.32*v,dy=-3.1*z*abs(v))
            frame.alpha_composite(turn,(x,y))
            if j in (0,count-1):
                strength=math.exp(-((local-.29)/.078)**2)*.82
                spark(sparkles,x+tile.width*.72,y+tile.height*.33,7*z,strength)
        frame.alpha_composite(sparkles)
        images.append(frame);timing.append(20)
    timing[-1]+=max(0,3180-sum(timing))
    save(name,images,timing)

if __name__=='__main__':
    tasks={'logo':logo,'word':word,'desktop':lambda:badges('final-stack',720,7),
           'mobile':lambda:badges('final-stack-mobile',520,7),'extra':lambda:badges('final-stack-extra',520,12)}
    for key in sys.argv[1:] or tasks:tasks[key]()
