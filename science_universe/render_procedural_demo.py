import math, os
from PIL import Image, ImageDraw, ImageFilter
W,H=960,540
N=120
OUT="output/science-universe/frames"
os.makedirs(OUT,exist_ok=True)
TAU=math.tau

def sphere(draw,x,y,r,base,highlight=None):
    # Layered ellipses create a shaded, volumetric sphere without using a still image.
    draw.ellipse((x-r,y-r,x+r,y+r),fill=base)
    draw.ellipse((x-r*.72,y-r*.82,x+r*.38,y+r*.24),fill=highlight or (255,255,255,75))
    draw.ellipse((x-r*.55,y-r*.4,x+r*.65,y+r*.7),outline=(255,255,255,55),width=max(1,int(r*.035)))

def render(k):
    t=k/24
    im=Image.new("RGB",(W,H),(4,9,24))
    d=ImageDraw.Draw(im,"RGBA")
    # Deep-space-like microscopic background and drifting particles.
    for j in range(65):
        x=(j*137+int(t*(8+j%5)*7))%W
        y=(j*83+int(math.sin(t*.4+j)*16))%H
        rr=1+(j%3)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(65,150,210,65))
    # Camera-like slow movement.
    shift=12*math.sin(t*.42)
    cx,cy=470+shift,274
    # Cell body: translucent-looking layered membrane.
    d.ellipse((cx-385,cy-225,cx+385,cy+225),fill=(8,36,64,235),outline=(45,210,218,230),width=10)
    d.ellipse((cx-372,cy-212,cx+372,cy+212),outline=(100,245,238,115),width=3)
    # Cytoplasm flow currents.
    for j in range(8):
        yy=cy-165+j*45+18*math.sin(t*.9+j)
        d.arc((cx-330,yy-28,cx+330,yy+40),190,345,fill=(60,165,220,38),width=3)
    # Nucleus with breathing pulse and nucleolus.
    pulse=1+.035*math.sin(t*2.0)
    nr=105*pulse
    sphere(d,cx-5,cy+5,nr,(80,49,160,255),(150,115,230,255))
    sphere(d,cx+24,cy+17,31,(202,80,164,255),(255,175,218,255))
    # DNA inside the nucleus: two moving helical strands and base pairs.
    for q in range(26):
        z=q/25
        yy=cy-75+z*155
        phase=t*2.1+q*.48
        x1=cx-5+55*math.sin(phase)
        x2=cx-5-55*math.sin(phase)
        d.line((x1,yy,x2,yy),fill=(220,230,255,175),width=3)
        sphere(d,x1,yy,5,(50,190,255,255))
        sphere(d,x2,yy,5,(255,100,170,255))
    # Mitochondria drift around the nucleus, rotate and flex.
    mito_positions=[(-225,-90),(220,-100),(-235,110),(235,100)]
    for idx,(ox,oy) in enumerate(mito_positions):
        a=t*(.35+.06*idx)+idx*1.6
        x=cx+ox+12*math.sin(a)
        y=cy+oy+10*math.cos(a*1.3)
        angle=t*(.7+.12*idx)+idx
        w,h=74,34
        # Rotate the ellipsoid polygon.
        pts=[]
        for q in range(48):
            u=TAU*q/48
            px=w*math.cos(u); py=h*math.sin(u)
            pts.append((x+px*math.cos(angle)-py*math.sin(angle),y+px*math.sin(angle)+py*math.cos(angle)))
        d.polygon(pts,fill=(172,55,78,255),outline=(255,160,145,255))
        # Animated cristae folds.
        for m in range(4):
            qx=x+(m-1.5)*22*math.cos(angle)
            qy=y+(m-1.5)*22*math.sin(angle)
            d.arc((qx-17,qy-15,qx+17,qy+15),20+int(t*80)%90,250+int(t*80)%90,fill=(255,190,105,235),width=3)
    # Ribosomes: gold particles travel on orbital tracks.
    for idx in range(22):
        a=TAU*idx/22+t*(.65+(idx%4)*.08)
        r=178+(idx%3)*18
        x=cx+r*math.cos(a)
        y=cy+r*.58*math.sin(a)
        sphere(d,x,y,7+(idx%3),(245,160,55,255),(255,225,155,255))
    # Cell membrane channels open/close in a wave.
    for idx in range(13):
        a=TAU*idx/13+t*.22
        x=cx+376*math.cos(a); y=cy+216*math.sin(a)
        rr=8+3*(1+math.sin(t*2+idx))
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(90,235,225,230),outline=(210,255,250,255),width=2)
    # Floating molecular particles.
    for idx in range(38):
        a=idx*2.399+t*(.3+(idx%5)*.05)
        r=295+(idx%4)*14
        x=cx+r*math.cos(a); y=cy+r*.48*math.sin(a)
        rr=2+(idx%3)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(75,190,255,190))
    # Labels and restrained scientific HUD.
    d.rounded_rectangle((34,26,340,76),radius=18,fill=(8,24,48,220),outline=(75,210,225,150),width=2)
    d.text((55,42),"SCIENCE UNIVERSE",fill=(225,248,255),stroke_width=0)
    d.rounded_rectangle((665,26,925,76),radius=18,fill=(8,24,48,220),outline=(75,210,225,150),width=2)
    d.text((686,42),"INSIDE A CELL",fill=(225,248,255))
    d.rounded_rectangle((35,476,925,516),radius=14,fill=(5,15,34,220),outline=(70,155,195,100),width=1)
    d.text((58,488),"NUCLEUS  •  MITOCHONDRIA  •  RIBOSOMES  •  DNA",fill=(185,220,240))
    # Slight vignette.
    vign=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vign)
    for r in range(0,260,5):
        alpha=int(95*(r/260)**2)
        vd.rectangle((r,r,W-r,H-r),outline=alpha,width=5)
    black=Image.new("RGB",(W,H),(0,0,0))
    im=Image.composite(black,im,vign)
    return im

for i in range(N):
    frame=render(i)
    frame.save(os.path.join(OUT,f"frame_{i+1:04d}.png"),optimize=True)
print(f"Rendered {N} animated procedural frames")
