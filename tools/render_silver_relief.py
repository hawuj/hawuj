# Python 3 | Render extruded silver plates and a shared moving light | Pillow, NumPy, SciPy, Cairo/librsvg
import argparse
import math
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image,ImageDraw,ImageFilter
from animate_engraving import ART,raster
from choreograph_silver import ends
from restore_profile_motion import hero_base
from render_one_loop import atlas,pendant,header,convert,PALETTE,TRANSPARENT
from export_profile_hd import glint

N=120
TAU=math.tau

def slab_transform(im,z,yaw,pitch,roll,zoom,shift):
    """Project one depth of a solid plate, not a post-scale of a flat image."""
    w,h=im.size; cx,cy=w/2,h/2
    pts=np.array(((0.,0.),(w,0.),(w,h),(0.,h)))
    x=pts[:,0]-cx;y=pts[:,1]-cy
    X=x*math.cos(yaw)+z*math.sin(yaw)
    Z=-x*math.sin(yaw)+z*math.cos(yaw)
    Y=y*math.cos(pitch)-Z*math.sin(pitch)
    Z=y*math.sin(pitch)+Z*math.cos(pitch)
    f=max(w,h)*2.25
    s=f/(f-Z)*zoom
    xx=(X*math.cos(roll)-Y*math.sin(roll))*s+cx+shift[0]
    yy=(X*math.sin(roll)+Y*math.cos(roll))*s+cy+shift[1]
    rows=[];rhs=[]
    for a,b,(u,v) in zip(xx,yy,pts):
        rows.extend(((a,b,1,0,0,0,-a*u,-b*u),(0,0,0,a,b,1,-a*v,-b*v)))
        rhs.extend((u,v))
    coefficients=np.linalg.solve(np.asarray(rows),np.asarray(rhs))
    return im.transform(im.size,Image.Transform.PERSPECTIVE,coefficients,Image.Resampling.BICUBIC)

class Relief:
    def __init__(self,art,depth):
        self.art=art; self.depth=depth
        rgba=np.array(art)
        self.alpha=rgba[:,:,3]
        self.base=np.asarray(art.convert('L'),dtype=np.float32)
        w,h=art.size
        yy,xx=np.ogrid[:h,:w];self.x=xx/w;self.y=yy/h
        distance=distance_transform_edt(self.alpha>115)
        rounded=gaussian_filter(np.minimum(distance/max(2,depth*.44),1),.70)
        self.dy,self.dx=np.gradient(rounded)
        self.edge=np.exp(-.55*distance)
        self.alpha_im=art.getchannel('A')
        self.cast=Image.new('RGBA',art.size,(20,21,23,0))
        self.cast.putalpha(self.alpha_im.filter(ImageFilter.GaussianBlur(max(1.1,depth*.29))).point(lambda a:round(a*.67)))
        self.surfaces=[]
        for luma in (39,57,90,134):
            layer=Image.new('RGBA',art.size,(luma,luma,luma,0))
            layer.putalpha(self.alpha_im)
            self.surfaces.append(layer)

    def light(self,yaw,pitch,energy,beam):
        # Environment reflection across a rounded bevel with a narrow softbox
        # and a secondary dark stripe; the logo paths and alpha remain original.
        r=self.x*.77+self.y*.31+.22*math.sin(yaw)+self.dx*.55-self.dy*.43+pitch*.33
        chroma=np.mod(r,.38)/.38
        reflected=np.interp(chroma,(0.,.14,.26,.37,.48,.64,.78,1.),(53,118,238,251,98,51,180,53))
        strip=np.exp(-((self.y+.25*self.x-beam)/.064)**2)
        rim=np.clip(-self.dx*.60-self.dy,.0,.5)*102*self.edge
        value=np.clip(.68*self.base+.32*reflected+energy*(78*strip)+rim,22,255).astype(np.uint8)
        return Image.fromarray(np.dstack((value,value,value,self.alpha)))

    def render(self,yaw,pitch,roll,zoom,xy,energy,beam):
        out=Image.new('RGBA',self.art.size)
        out.alpha_composite(slab_transform(self.cast,-self.depth-2,yaw,pitch,roll,zoom,(xy[0]+2,xy[1]+3)))
        for i,face in enumerate(self.surfaces):
            z=-self.depth*(1-i/len(self.surfaces))
            out.alpha_composite(slab_transform(face,z,yaw,pitch,roll,zoom,xy))
        face=self.light(yaw,pitch,energy,beam)
        out.alpha_composite(slab_transform(face,0,yaw,pitch,roll,zoom,xy))
        return out

def conductor(t):
    # All sections share a single clock but the light reaches one shelf after
    # another. The return arc ends at the exact opening pose.
    turn=ends(t,[(0,0),(.13,-.24),(.39,.79),(.56,.41),(.68,-.38),(.85,.10),(1,0)])
    glow=ends(t,[(0,-.22),(.17,-.12),(.64,.97),(.79,1.23),(1,1.24)])
    power=ends(t,[(0,0),(.16,.23),(.40,1),(.59,.74),(.78,.24),(1,0)])
    return turn,glow,power

def halo(im,t,angle,power):
    # Two short specular trails behind the pendant, never full-frame flicker.
    w,h=im.size; d=ImageDraw.Draw(im)
    op=math.sin(math.pi*max(0,min(1,(t-.12)/.65)))**2
    r=w*.46
    for side in (0,1):
        for j in range(33):
            p=t*TAU*1.32+.046*j+side*math.pi
            x=w*.5+r*math.cos(p)+9*math.sin(angle)
            y=h*.52+.37*w*math.sin(p)+.08*w*math.cos(p)
            fade=math.sin(math.pi*j/32)**1.9
            radius=.60+.54*power
            d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(209,214,224,round(162*op*fade)))
        phase=t*TAU*1.32+.75+side*math.pi
        x=w*.5+r*math.cos(phase)+9*math.sin(angle);y=h*.52+.37*w*math.sin(phase)+.08*w*math.cos(phase)
        glint(im,x,y,8.2*op,op*.80)

def mount(bank):
    fixed,tiles,z=bank
    pad=round(11*z)
    canvas=Image.new('RGBA',(fixed.width,fixed.height+2*pad));canvas.alpha_composite(fixed,(0,pad))
    items=[]
    for rect,img in tiles:
        items.append((rect,Relief(img,3.5*z)))
    return canvas,items,pad,z

def shelf(bank,top_y,total_h,t,turn,beam,power):
    static,items,pad,z=bank
    out=static.copy()
    for i,(box,metal) in enumerate(items):
        y=box[1]+pad
        absolute=(top_y+y+.55*metal.art.height)/total_h
        e=math.exp(-((absolute-beam)/.080)**2)*power
        direction=(-1 if i%2 else 1)
        twist=turn*.20*direction+(.37*e)*direction
        cast=metal.render(twist,-.20*e,twist*.20,1+.06*e,(0,-5.5*z*e),
                         min(1,.84*e),.40+1.3*(beam-absolute))
        out.alpha_composite(cast,(box[0],y))
        if i%4==0 and e>.42:
            spec=Image.new('RGBA',cast.size)
            glint(spec,cast.width*.73,cast.height*.27,7*z*e,e*.88)
            out.alpha_composite(spec,(box[0],y))
    return out

def make(view):
    mobile=view=='mobile'
    w=460 if mobile else 690
    hero_w=332 if mobile else 352
    mark_w=240 if mobile else 255
    hero=Relief(hero_base().resize((hero_w,hero_w),Image.Resampling.LANCZOS),14 if mobile else 16)
    base,_,_=raster(ART/'hawuj-wordmark.svg',mark_w)
    plate=Image.new('RGBA',(mark_w+42,base.height+34));plate.alpha_composite(base,(21,16))
    title=Relief(plate,6.5)
    main=mount(atlas('final-stack-mobile' if mobile else 'final-stack',428 if mobile else 644,7))
    extra=mount(atlas('final-stack-extra',416 if mobile else 453,12))
    hero_y=4;word_y=hero_w-3
    top1=word_y+plate.height+15; main_y=top1+24
    top2=main_y+main[0].height+15;extra_y=top2+23
    charm_y=extra_y+extra[0].height+13; h=charm_y+115
    draw_dance=pendant()
    rest=Image.new('RGBA',(w,h))
    header(rest,top1,'ĐỒ NGHỀ',17);header(rest,top2,'ĐANG KHÁM PHÁ',15)
    print(view,w,h,{'hero':(hero_y,hero_y+hero_w),'name':(word_y,word_y+plate.height),'stack':(main_y,main_y+main[0].height),'extra':(extra_y,extra_y+extra[0].height),'dance':(charm_y,charm_y+115)},flush=True)
    def lay(canvas,sprite,y):canvas.alpha_composite(sprite,((w-sprite.width)//2,y))
    frames=[]
    for i in range(N):
        t=i/N;yaw,beam,power=conductor(t)
        page=rest.copy()
        field=Image.new('RGBA',hero.art.size);halo(field,t,yaw,power)
        led=(hero_y+.50*hero_w)/h; light=math.exp(-((beam-led)/.18)**2)
        face=hero.render(yaw,.28*power-.12*yaw,-.14*yaw,1+.065*power,(6*yaw,-7*power),
                         .76*light,.46+(beam-led)*3.25)
        field.alpha_composite(face)
        spec=Image.new('RGBA',face.size)
        pulse=math.exp(-((t-.40)/.057)**2)
        glint(spec,face.width*.68,face.height*.302,10+pulse*7,pulse*.92)
        field.alpha_composite(spec);lay(page,field,hero_y)
        mid=(word_y+plate.height/2)/h
        hit=math.exp(-((beam-mid)/.105)**2)*power
        title_art=title.render(yaw*.14,-.29*hit,-.065*yaw,1+.064*hit,(2*yaw,-8*hit),
                               .9*hit,.53+(beam-mid)*2.1)
        lay(page,title_art,word_y)
        lay(page,shelf(main,main_y,h,t,yaw,beam,power),main_y)
        lay(page,shelf(extra,extra_y,h,t,yaw,beam,power),extra_y)
        dance=draw_dance(54*i/N).resize((108,108),Image.Resampling.LANCZOS)
        stage=Image.new('RGBA',(112,112))
        ring=math.exp(-((t-.675)/.083)**2)
        d=ImageDraw.Draw(stage)
        for j in (0,1):
            r=12+(t-.57)*64+7*j
            if r>1:
                d.ellipse((56-r,99-r*.19,56+r,99+r*.19),outline=(218,218,213,int((102-31*j)*ring)),width=1)
        stage.alpha_composite(slab_transform(dance,0,.17*yaw,0.,.11*yaw,1+.05*ring,(0,-4*ring)),(2,0))
        lay(page,stage,charm_y)
        if i==0:page.save(ART/f'profile-silver-relief-{view}.png',optimize=True)
        frames.append(convert(page))
    target=ART/f'profile-silver-relief-{view}.gif'
    frames[0].save(target,save_all=True,append_images=frames[1:],duration=20,loop=0,
        transparency=TRANSPARENT,background=TRANSPARENT,disposal=2,palette=PALETTE,optimize=False)
    print(view,'rendered',N,'frames',target.stat().st_size,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('view',choices=['mobile','desktop'])
    make(ap.parse_args().view)
