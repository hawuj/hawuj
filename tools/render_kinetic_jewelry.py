# Python 3 | Kinetic Chrome Hearts-inspired profile study | Pillow, NumPy, Cairo/librsvg
import argparse
import math
import numpy as np
from PIL import Image,ImageDraw
from animate_engraving import ART,raster,gleam
from choreograph_silver import ends,ease,hinge
from restore_profile_motion import hero_base
from export_profile_hd import glint
from render_one_loop import atlas,pendant,header,convert,PALETTE,TRANSPARENT

TAU=math.tau
FRAME_COUNT=108

def turn(im,yaw,pitch,roll,zoom=1.,shift=(0,0)):
    """Inverse homography of the plate after rotation and perspective projection."""
    w,h=im.size
    cx,cy=w/2,h/2
    po=np.array([[0.,0.],[w,0.],[w,h],[0.,h]])
    x=po[:,0]-cx;y=po[:,1]-cy
    j=x*math.cos(yaw); z=-x*math.sin(yaw)
    k=y*math.cos(pitch)-z*math.sin(pitch)
    zz=y*math.sin(pitch)+z*math.cos(pitch)
    f=max(w,h)*2.45
    scale=f/(f+zz)*zoom
    xx=(j*math.cos(roll)-k*math.sin(roll))*scale+cx+shift[0]
    yy=(j*math.sin(roll)+k*math.cos(roll))*scale+cy+shift[1]
    mat=[];rhs=[]
    for d,e,(u,v) in zip(xx,yy,po):
        mat.extend([[d,e,1,0,0,0,-d*u,-e*u],[0,0,0,d,e,1,-d*v,-e*v]])
        rhs.extend([u,v])
    params=np.linalg.solve(np.asarray(mat),np.asarray(rhs))
    return im.transform(im.size,Image.Transform.PERSPECTIVE,params,Image.Resampling.BICUBIC)

def ornament(img,t,power):
    """A brief, broken orbit of silver points under the turning pendant."""
    d=ImageDraw.Draw(img);w,h=img.size
    fade=math.sin(math.pi*ease((t-.09)/.74))**2
    if fade<.012:return
    sweep=TAU*(.18+1.10*t)
    for sign in (-1,1):
        for k in range(15):
            theta=sweep+(.24*k)*(-1 if sign<0 else 1)+(math.pi if sign==1 else 0)
            radius=w*(.421+.041*power+.003*k)
            ex=radius*math.cos(theta);ey=radius*.82*math.sin(theta)
            x=w*.50+.94*ex-.18*ey; y=h*.50+.18*ex+.94*ey
            oval=.47+1.15*(1-k/15)**1.9
            alpha=int(218*fade*(1-k/15)**1.55)
            d.ellipse((x-oval,y-oval,x+oval,y+oval),fill=(229,232,236,alpha))
        x=w*.50+.43*w*math.cos(sweep+(math.pi if sign==1 else 0))
        y=h*.50+.34*w*math.sin(sweep+(math.pi if sign==1 else 0))
        glint(img,x,y,5.5+4.0*power,fade*.72)

def separate(word):
    a=np.array(word);h,w=a.shape[:2]
    yy,xx=np.ogrid[:h,:w]
    ref=xx*333/w; row=yy*125/h
    group=np.digitize(ref,[72,130,219,289])
    group=np.repeat(group,h,axis=0)
    group[(row>=97)&(ref>=262)]=4
    out=[]
    for idx in range(5):
        b=a.copy();b[:,:,3]*=(group==idx)
        l=Image.fromarray(b)
        crop=l.getbbox();assert crop
        x0,y0,x1,y1=crop
        crop=(max(0,x0-5),max(0,y0-5),min(w,x1+5),min(h,y1+5))
        out.append((crop,l.crop(crop)))
    return out

def wordplate(glyphs,size,t,impact,shine):
    out=Image.new('RGBA',(size[0]+44,size[1]+42))
    for j,(rect,art) in enumerate(glyphs):
        # Keep the five engraved forms readable while their spacing opens and
        # the letters arc upward and return into the original wordmark.
        n=j-2
        phase=impact*math.sin(TAU*(t-.29)+n*.52)
        x=rect[0]+22+round(n*3.8*impact)
        y=rect[1]+21+round(-11*impact+4.9*phase)
        light=gleam(art,.22+1.14*shine,.49*impact)
        light=hinge(light,(light.width*.5,light.height*.55),-.048*n*impact)
        out.alpha_composite(light,(x,y))
    return out

def modules(bank,t,impact,lean,shine,reverse=False):
    base,tiles,z=bank
    pad=round(11*z)
    panel=Image.new('RGBA',(base.width,base.height+pad*2))
    panel.alpha_composite(base,(0,pad))
    for k,(rect,art) in enumerate(tiles):
        # Each charm hits the same beat but left/right facets catch light
        # from opposite sides. The captions never ride the deformation.
        facet=-1 if (k%2==1)^reverse else 1
        x=rect[0]; y=rect[1]+pad
        plate=gleam(art,.04+1.33*shine,.42*impact)
        shape=turn(plate,.39*lean*facet,-.19*impact,.12*lean*facet,
                   1+.046*impact,(.3*facet,-7.4*z*impact))
        panel.alpha_composite(shape,(x,y))
        if k in (0,len(tiles)-1):
            blink=math.exp(-((t-(.43 if not reverse else .54))/.048)**2)
            spark=Image.new('RGBA',shape.size)
            glint(spark,shape.width*.74,shape.height*.25,6.8*z,blink*.86)
            panel.alpha_composite(spark,(x,y))
    return panel

def make(view):
    mobile=view=='mobile'
    w=460 if mobile else 690
    hero_w=332 if mobile else 350
    mark_w=237 if mobile else 253
    logo=hero_base().resize((hero_w,hero_w),Image.Resampling.LANCZOS)
    word,_,_=raster(ART/'hawuj-wordmark.svg',mark_w)
    glyphs=separate(word)
    main=atlas('final-stack-mobile' if mobile else 'final-stack',428 if mobile else 644,7)
    extra=atlas('final-stack-extra',416 if mobile else 453,12)
    dance=pendant()
    main_h=main[0].height+2*round(main[2]*11);extra_h=extra[0].height+2*round(extra[2]*11)
    logo_y=2; word_y=hero_w-3
    h1=word_y+word.height+42+14
    main_y=h1+24; h2=main_y+main_h+15; extra_y=h2+23
    dance_y=extra_y+extra_h+12; h=dance_y+114
    neutral=Image.new('RGBA',(w,h))
    header(neutral,h1,'ĐỒ NGHỀ',17);header(neutral,h2,'ĐANG KHÁM PHÁ',15)
    print(view, {'logo':(logo_y,logo_y+hero_w),'wordmark':(word_y,word_y+word.height+42),'main':(main_y,main_y+main_h),'extra':(extra_y,extra_y+extra_h),'dance':(dance_y,dance_y+114)},flush=True)
    frames=[]
    def lay(canvas,layer,y):canvas.alpha_composite(layer,((w-layer.width)//2,y))
    for i in range(FRAME_COUNT):
        t=i/FRAME_COUNT
        impact=ends(t,[(0,0),(.16,.12),(.43,1),(.68,.34),(.87,.13),(1,0)])
        yaw=ends(t,[(0,0),(.17,-.39),(.455,.77),(.655,-.32),(.86,.095),(1,0)])
        shine=ease((t-.16)/.61)
        scene=neutral.copy()
        arcs=Image.new('RGBA',logo.size); ornament(arcs,t,impact)
        foil=gleam(logo,.18+1.14*shine,.17+.49*impact)
        plate=turn(foil,yaw,.26*impact,-.13*yaw,1+.075*impact,(9*yaw,-7*impact))
        arcs.alpha_composite(plate)
        s=Image.new('RGBA',logo.size)
        g=math.exp(-((t-.464)/.074)**2)
        glint(s,logo.width*.71,logo.height*.305,12*g,g*.94)
        arcs.alpha_composite(s)
        lay(scene,arcs,logo_y)
        lay(scene,wordplate(glyphs,word.size,t,impact,shine),word_y)
        lay(scene,modules(main,t,impact,yaw,shine),main_y)
        lay(scene,modules(extra,t,impact,yaw,1-shine,reverse=True),extra_y)
        charm=dance(i*54/FRAME_COUNT).resize((111,111),Image.Resampling.LANCZOS)
        # A short, low-opacity echo emphasizes the same release beat.
        echo=Image.new('RGBA',charm.size)
        strength=math.exp(-((t-.48)/.065)**2)*.24
        if strength>.016:
            copy=charm.copy();copy.putalpha(copy.getchannel('A').point(lambda a:round(a*strength)))
            echo.alpha_composite(copy,(-6,4))
        echo.alpha_composite(turn(charm,.18*yaw,-.09*impact,.12*yaw,1+.04*impact,(0,-5*impact)))
        lay(scene,echo,dance_y)
        if i==0:scene.save(ART/f'profile-kinetic-{view}.png',optimize=True)
        frames.append(convert(scene))
    target=ART/f'profile-kinetic-{view}.gif'
    frames[0].save(target,save_all=True,append_images=frames[1:],duration=20,loop=0,
             transparency=TRANSPARENT,background=TRANSPARENT,disposal=2,palette=PALETTE,optimize=False)
    print(view,'finished',target.stat().st_size,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('view',choices=['mobile','desktop'])
    make(ap.parse_args().view)
