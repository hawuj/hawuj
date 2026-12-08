from pathlib import Path
from PIL import Image, ImageDraw
import math, hashlib
W=160
S=3
pal=['#111216','#2d2d34','#595960','#97979c','#c4c4c6','#ebebe6','#ffffff']
def frame(i):
 t=math.tau*i/54
 x=80+11*math.sin(t); y=85+4*math.cos(2*t+.4)
 q=math.sin(t)
 img=Image.new('RGBA',(W*S,W*S)); d=ImageDraw.Draw(img)
 def xy(p): return tuple(round(a*S) for a in p)
 def ld(points,c,w=1): d.line([xy(p) for p in points],fill=c,width=max(1,round(w*S)),joint='curve')
 def poly(points,c): d.polygon([xy(p) for p in points],fill=c)
 def ov(x,y,a,b,c): d.ellipse([xy((x-a,y-b)),xy((x+a,y+b))],fill=c)
 def steel(points,w):
  for k,col in enumerate(pal[:-1]):
   ww=w-(w-1)*k/5; shift=-.37*k
   pts=[(x+shift,y+shift*.38) for x,y in points]
   ld(pts,col,ww)
   for a,b in (pts[0],pts[-1]): ov(a,b,ww*.49,ww*.49,col)
 def glint(x,y,a,k=1):
  a*=k
  if a<.55:return
  poly([(x,y-a),(x+.7,y-.8),(x+a,y),(x+.7,y+.7),(x,y+a),(x-.7,y+.7),(x-a,y),(x-.7,y-.8)],'#f5f2ed')
 def foot(a,side,w=1):
  fx,fy=a; steel([(fx-2*side,fy),(fx+7*side,fy+2),(fx+11*side,fy+1)],8*w)
  ld([(fx+2*side,fy+.4),(fx+10*side,fy+.2)],'#fcf9ee',.7)
 def bone(a,b,w):
  ax,ay=a; bx,by=b
  steel([a,(ax*.66+bx*.34,ay*.66+by*.34),(ax*.27+bx*.73,ay*.27+by*.73),b],w*.78)
  for x,y in (a,b): ov(x,y,w*.49,w*.46,pal[0]);ov(x-.5,y-.5,w*.35,w*.32,pal[3]);ov(x-1,y-1,w*.23,w*.22,pal[5])
 for side in (-1,1):
  hip=(x+side*9,y+12)
  p=t+(.0 if side<0 else math.pi)
  lift=max(0,math.sin(p))**1.5
  knee=(x+side*(14+12*lift),y+28-5*lift)
  ankle=(x+side*(15+13*lift)+6*math.cos(p),135-15*lift)
  bone(hip,knee,8.8);bone(knee,ankle,7);foot(ankle,side)
 for side in (-1,1):
  end=(x+side*(42+4*abs(q)),y-18+side*20*q)
  shoulder=(x+side*14,y-22+side*3*q)
  elbow=(x+side*(30+2*abs(q)),y-10+side*12*q)
  bone(shoulder,elbow,7.7);bone(elbow,end,6.5)
  ex,ey=end
  for off in (-2,0,2):
   steel([(ex,ey+off*.5),(ex+side*(5+abs(off)*.45),ey+off-1)],2.4)
 # Pendulum-shaped rib cage and spine. Layered reflections preserve chrome in 120 px renders.
 steel([(x-3,y-24),(x-2,y-9),(x+1,y+6),(x+3,y+14)],9)
 for k in range(5):
  yy=y-20+k*5.4
  w=[17,19,18,16,12][k]
  for side in (-1,1):
   steel([(x+side*2,yy-2),(x+side*(w-5),yy-3),(x+side*w,yy-.1),(x+side*(w-5),yy+3.5),(x+side*4,yy+4.5)],3.9)
 steel([(x-9,y+7),(x-13,y+10),(x-8,y+17),(x,y+14),(x+8,y+17),(x+13,y+10),(x+9,y+7)],7)
 ov(x,y+11,3,2.15,'#17161c')
 # Helmet-like sculpted base with brow, cheekbones and a warm reflective facial edge.
 hx=x-5*q; hy=y-42; tilt=3*math.sin(t+.55)
 def pt(p): a,b=p;return hx+a+tilt*(1+b/17)*.47,hy+b
 def face(pts,col):poly([pt(p) for p in pts],col)
 outline=[(-17,-19),(-9,-23),(8,-23),(17,-20),(22,-13),(24,-3),(21,8),(15,12),(13,20),(6,24),(-7,24),(-14,20),(-15,12),(-21,9),(-24,0),(-21,-12)]
 face(outline,'#121319')
 face([(-18,-16),(-9,-20),(7,-20),(15,-17),(20,-11),(21,-3),(18,6),(13,9),(10,19),(5,21),(-6,21),(-11,18),(-12,9),(-18,7),(-21,0),(-19,-10)],'#85858c')
 face([(-17,-13),(-9,-19),(8,-19),(15,-16),(17,-10),(10,-8),(0,-11),(-9,-7),(-18,-8)],'#eeece8')
 face([(-11,-18),(-7,-20),(5,-20),(11,-18),(8,-17),(-5,-17)],'#fffefa')
 face([(-20,0),(-15,-7),(-7,-9),(-1,-7),(1,-4),(-2,3),(-5,8),(-11,8),(-18,5)],'#202127')
 face([(1,-5),(5,-8),(14,-8),(19,-5),(19,1),(14,7),(8,8),(3,4)],'#202127')
 face([(-15,-5),(-8,-7),(-3,-5),(-5,0),(-12,2),(-16,0)],'#08090c')
 face([(5,-4),(12,-6),(16,-3),(13,1),(7,1),(4,0)],'#08090c')
 face([(-22,0),(-17,5),(-10,9),(-13,10),(-19,8)],'#e7e6e4')
 face([(17,1),(19,3),(15,9),(10,10),(12,7)],'#f3f0e9')
 face([(-2,2),(-5,10),(0,9),(4,10),(3,6),(1,3)],'#1f1f24')
 face([(-10,13),(-6,10),(7,10),(11,13),(10,17),(6,20),(-6,20),(-10,16)],'#2c2b31')
 for a in range(-8,9,4):
  face([(a,12),(a+3,12),(a+2.75,16),(a,16)],'#e9e7df')
  face([(a+.1,17),(a+2.7,17),(a+2.25,19),(a+.5,19)],'#aeaeae')
 # Tiny bail makes the figure a pendant charm, not a stick figure.
 bx,by=pt((0,-26));ov(bx,by,5,6,'#17181d');ov(bx-.14,by-.2,4,5,'#afafb0');ov(bx+.3,by,2.5,3.4,'#34343a');ov(bx+.5,by+.1,1.6,2.6,'#131419')
 glint(hx-13,hy-13,4,(.5+.5*math.sin(t+1)));glint(125,45,5,max(0,math.sin(t+.6)));glint(36,103,4,max(0,math.sin(t+3.7)))
 return img.resize((W,W),Image.Resampling.LANCZOS)
out=Path(__file__).parent
rg=[frame(i) for i in range(54)]
rg[7].save(out/'final-dance.png',optimize=True)
# Reserve palette index 255; GIF supports transparent or opaque, not partial alpha.
palim=Image.new("RGB",(W*6,W*9))
for i,a in enumerate(rg): palim.paste(a.convert('RGB'),(i%6*W,i//6*W))
palette=palim.quantize(colors=144,dither=Image.Dither.NONE)
images=[]
for a in rg:
 p=a.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE)
 p.paste(255, (0,0,W,W), a.getchannel('A').point(lambda i:255 if i<118 else 0))
 p.info['transparency']=255
 images.append(p)
images[0].save(out/'final-dance.gif',save_all=True,append_images=images[1:],duration=40,loop=0,disposal=2,transparency=255,optimize=False)
with Image.open(out/'final-dance.gif') as gif:
 assert gif.n_frames==54 and gif.info['loop']==0 and gif.size==(160,160)
 blobs=[]
 for j in range(gif.n_frames):
  gif.seek(j); assert gif.info['duration']==40
  fr=gif.convert('RGBA'); assert fr.getpixel((0,0))[3]==0 and fr.getbbox()
  blobs.append(hashlib.sha256(fr.tobytes()).digest())
 assert len(set(blobs))==54
 print('GIF:',gif.n_frames,'unique frames; looping; transparent across all frames; 2160ms')
with Image.open(out/'final-dance.png') as png:
 assert png.mode=='RGBA' and png.getpixel((0,0))[3]==0
for name in ('final-dance.gif','final-dance.png'): print(name,(out/name).stat().st_size)
