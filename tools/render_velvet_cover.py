# Python 3 | Editorial velvet cover, one shared motion loop | Pillow, NumPy, Cairo/librsvg
import argparse
import html
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from animate_engraving import ART,raster,gleam
from render_silver_relief import Relief
from choreograph_silver import ends
from restore_profile_motion import hero_base
from export_profile_hd import glint

FRAMES=108
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
TONES=sorted(set([0,4,7,9,11,13,15,17,19,21,23,25,27,29,31,34,38,42,47,53,59,65,72,80,88,96,106,116,126,136,146,156,166,176,185,194,203,212,220,228,235,242,248,255]))
PALETTE=bytes([c for value in TONES for c in (min(255,value+1),value,max(0,value-1))]+[0]*(768-len(TONES)*3))
LUT=np.argmin(np.abs(np.arange(256)[:,None]-np.array(TONES)[None,:]),axis=1).astype(np.uint8)

def panel(w,h):
    rng=np.random.default_rng(317)
    yy,xx=np.mgrid[:h,:w]
    u=xx/w;v=yy/h
    sofa=np.exp(-((u-.66)/.61)**2-((v-.19)/.41)**2)
    dark=np.sqrt((u-.5)**2+(v-.37)**2)
    weave=.58*np.cos(yy*.84-xx*1.55)*np.cos(xx*.61+yy*.49)
    val=np.uint8(np.clip(12.1+13*sofa-6*dark+weave+rng.normal(.0,.67,(h,w)),6,32))
    return Image.fromarray(np.dstack((val+1,val,val-1,np.full_like(val,255))))

def tracked(draw,xy,label,font,fill,space=2):
    x,y=xy
    for ch in label:
        draw.text((round(x),y),ch,font=font,fill=fill)
        x+=draw.textlength(ch,font=font)+space

def corner(draw,x,y,sx,sy):
    ink='#514f4a'
    draw.line((x+sx*13,y,x,y,x,y+sy*13),fill=ink,width=1)
    draw.line((x+sx*9,y+sy*3,x+sx*3,y+sy*3,x+sx*3,y+sy*9),fill='#32312e',width=1)

def ruled(draw,y,word,subtitle,w,margin=34):
    f=ImageFont.truetype(SERIF,22)
    draw.text((margin,y),word,font=f,fill='#e7e1d7')
    x=margin+draw.textlength(word,font=f)+18
    f2=ImageFont.truetype(MONO,11)
    sw=draw.textlength(subtitle,font=f2)
    end=w-margin-sw-14
    if end>x:draw.line((x,y+16,end,y+16),fill='#47433f')
    draw.text((w-margin-sw,y+9),subtitle,font=f2,fill='#a29b91')

def bank(name):
    txt=(ART/(name+'.svg')).read_text()
    defs=re.search(r'<defs>.*?</defs>',txt,re.S).group()
    data=[]
    pattern=r'<g><title>([^<]+)</title>(<g transform="translate\([\d.]+ [\d.]+\)">.*?</svg></g></g>)'
    with TemporaryDirectory() as t:
        asset=Path(t)/'mark.svg'
        for title,shape in re.findall(pattern,txt,re.S):
            shape=re.sub(r'translate\([\d.]+ [\d.]+\)', 'translate(13 13)',shape,count=1)
            asset.write_text('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 111 111">'+defs+shape+'</svg>')
            icon,_,_=raster(asset,111)
            bbox=icon.getbbox()
            if not bbox:raise ValueError(title)
            data.append((html.unescape(title),icon.crop(bbox)))
    return data

def arrange(items,rows,box,spacing,label_font,icon_max):
    x0,y0,x1,_=box
    result=[];index=0
    for row,count in enumerate(rows):
        width=(x1-x0)/max(rows)
        left=(x0+x1-count*width)/2
        for j in range(count):
            label,source=items[index];index+=1
            art=ImageOps.contain(source,(icon_max,icon_max),Image.Resampling.LANCZOS)
            tile=Image.new('RGBA',(icon_max+12,icon_max+12))
            tile.alpha_composite(art,((tile.width-art.width)//2,(tile.height-art.height)//2))
            result.append((round(left+(j+.5)*width),y0+spacing*row,label,tile,label_font))
    assert index==len(items)
    return result

def face_for_cloth(src):
    # Keep linework from the original artwork. The finely padded profile
    # prevents a threshold from dropping thin engraving from the GIF.
    p=src.copy();a=p.getchannel('A')
    p.putalpha(Image.blend(a,a.filter(ImageFilter.MaxFilter(3)),.30))
    return p

def matte(w,h):
    yy,xx=np.mgrid[:h,:w];alpha=np.uint8(np.clip(156*np.exp(-((xx/w-.36)/.57)**4-((yy/h-.56)/.41)**4),0,156))
    return Image.fromarray(np.dstack((np.full_like(alpha,14),np.full_like(alpha,13),np.full_like(alpha,12),alpha)))

def layout(view):
    if view=='mobile':
        return dict(w=480,h=933,top_rule=55,hero=(168,44,295),word=(31,238,277),
                    role=(39,222),rule_a=369,
                    a=(35,405,445,788),
                    rows_a=(5,4,4,4,4),gap_a=75,
                    max_a=47,cross=(28,780,105),foot=901)
    return dict(w=756,h=749,panel_height=677,top_rule=55,hero=(393,39,325),word=(44,170,334),
                role=(49,149),rule_a=344,
                a=(39,382,715,446),b=(39,467,579,620),
                rows_a=(7,),rows_b=(7,7),gap_a=69,gap_b=69,
                max_a=51,max_b=47,cross=(32,607,107),foot=719)

def render(view):
    p=layout(view);w,h=p['w'],p['h']
    original_h=p.get('panel_height',h)
    canvas=panel(w,original_h)
    if h>original_h:
        # Extend only the lower velvet, keeping the approved background and light timing above.
        extended=Image.new('RGBA',(w,h))
        extended.paste(canvas)
        band=canvas.crop((0,2*original_h-h,w,original_h))
        extended.paste(ImageOps.flip(band),(0,original_h))
        canvas=extended
    d=ImageDraw.Draw(canvas)
    for x,sx in ((14,1),(w-15,-1)):
        for y,sy in ((14,1),(h-15,-1)):corner(d,x,y,sx,sy)
    f=ImageFont.truetype(MONO,12)
    tracked(d,(34,34),'HAWUJ',f,'#dad2c6',2)
    r='GITHUB PROFILE'
    tracked(d,(w-34-round(d.textlength(r,font=f))-2*len(r),34),r,f,'#b0a79c',2)
    d.line((34,p['top_rule'],w-35,p['top_rule']),fill='#514b43')
    primary=bank('final-stack')
    secondary=bank('final-stack-extra')+bank('final-stack-tools')
    ruled(d,p['rule_a'],'Thành Thạo',str(len(primary)+len(secondary)),w)
    tracked(d,(35,p['foot']),'NGHOANGHAU.INDEVS.IN',f,'#b1a79a',1)
    d.line((34,p['foot']-13,w-35,p['foot']-13),fill='#444039')
    if view=='mobile':
        tiles=arrange(primary+secondary,p['rows_a'],p['a'],p['gap_a'],13,p['max_a'])
    else:
        tiles=arrange(primary,p['rows_a'],p['a'],p['gap_a'],13,p['max_a'])
        tiles+=arrange(secondary,p['rows_b'],p['b'],p['gap_b'],13,p['max_b'])
    assert len(tiles)==len(primary)+len(secondary)
    for x,y,label,art,fs in tiles:
        d.text((x,y+art.height+2),label,font=ImageFont.truetype(FONT,fs),fill='#e1d9cf',anchor='mt')
    cx,cy,cw=p['cross']
    inset=13
    jewel_src,_,_=raster(ART/'ch-floral-cross-silver.svg',cw-inset*2)
    jewel_pad=Image.new('RGBA',(cw,cw))
    jewel_pad.alpha_composite(jewel_src,(inset,inset))
    jewel=Relief(jewel_pad,4.1)
    hx,hy,hw=p['hero'];wx,wy,ww=p['word']
    logo=Relief(face_for_cloth(hero_base().resize((hw,hw),Image.Resampling.LANCZOS)),9.5)
    glyphs,_,_=raster(ART/'hawuj-wordmark.svg',ww)
    name_panel=Image.new('RGBA',(ww+21,glyphs.height+22))
    name_panel.alpha_composite(glyphs,(10,10))
    name=Relief(name_panel,4.6)
    behind_title=matte(ww+30,name_panel.height+42)
    frames=[]
    for i in range(FRAMES):
        t=i/FRAMES; beat=math.sin(t*math.tau)
        swell=ends(t,[(0,0),(.14,.1),(.44,1),(.72,.46),(1,0)])
        turn=ends(t,[(0,0),(.17,-.31),(.43,.50),(.66,-.22),(.86,.055),(1,0)])
        light=ends(t,[(0,-.15),(.12,-.1),(.55,.83),(.77,1.19),(1,1.2)])
        image=canvas.copy()
        hero=logo.render(turn,-.12*swell,-.09*turn,1+.05*swell,(4*turn,-5*swell),.67*swell,.17+light)
        dot=Image.new('RGBA',hero.size)
        spark=math.exp(-((t-.40)/.068)**2)
        glint(dot,.72*hw,.32*hw,8.4*spark,.69*spark)
        hero.alpha_composite(dot)
        image.alpha_composite(hero,(hx,hy))
        if view=='mobile':image.alpha_composite(behind_title,(wx-12,wy-24))
        rx,ry=p['role']
        tracked(ImageDraw.Draw(image),(rx,ry),'DEVELOPER',ImageFont.truetype(MONO,13),'#c8b9a8',2.45)
        m=name.render(.12*turn,-.17*swell,.02*turn,1+.024*swell,(0,-3.2*swell),.83*swell,.18+light)
        image.alpha_composite(m,(wx,wy))
        for x,y,_,tile,_ in tiles:
            phase=y/original_h
            gain=.85*math.exp(-((phase-light)/.145)**2)*swell
            form=tile
            if gain>.042:
                form=gleam(tile,.46+beat*.31,.64*gain).rotate((4.9*turn+7.3)*gain,Image.Resampling.BICUBIC)
            image.alpha_composite(form,(x-form.width//2,y-round(4.2*gain)))
        # The two crosses turn inward on the same clock; alternate the glints.
        for side,x in enumerate((cx,w-cx-cw)):
            mirror=1-2*side
            theta=math.tau*(t-.16)
            lean=math.sin(theta)
            power=.5+.5*math.cos(theta)
            cross=jewel.render(mirror*(.21+.43*lean),.10*math.sin(2*theta),
                               mirror*(.09*lean-.08),1+.033*power,
                               (mirror*2*lean,-3.4*power),.42+.58*power,.56+.29*lean)
            spark=max(0,math.cos(math.tau*(t-(.32+.43*side))))**25
            accents=Image.new('RGBA',cross.size)
            glint(accents,cw*(.50+.15*mirror),cw*.36,8.5*spark,.78*spark)
            cross.alpha_composite(accents)
            image.alpha_composite(cross,(x,cy))
        if i==0:
            image.convert('RGB').save(ART/f'profile-velvet-crosses-{view}.png',optimize=True)
        gray=np.array(image.convert('L'))
        q=Image.frombytes('P',image.size,LUT[gray].tobytes());q.putpalette(PALETTE)
        frames.append(q)
    target=ART/f'profile-velvet-crosses-{view}.gif'
    frames[0].save(target,save_all=True,append_images=frames[1:],duration=20,loop=0,disposal=1,optimize=False,palette=PALETTE)
    print(view,w,h,p['rule_a'],target.stat().st_size,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('view',choices=['mobile','desktop'])
    render(ap.parse_args().view)
