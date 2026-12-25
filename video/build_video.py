import asyncio
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts
from moviepy import AudioFileClip, VideoClip, concatenate_videoclips

W, H = 1920, 1080
OUT = Path("output")
AUDIO = OUT / "audio"
OUT.mkdir(exist_ok=True)
AUDIO.mkdir(exist_ok=True)

# Bright, energetic, premium educational motion design.
SCENES = [
    {"title":"زیست‌شناسی نوین", "voice":"زیست‌شناسی علمی است که حیات را مطالعه می‌کند. در نگاه نوین، دانشمندان فقط به شکل ظاهری جانداران توجه نمی‌کنند؛ آن‌ها ساختارها، فرایندها و ارتباط موجودات زنده با محیط را بررسی می‌کنند.", "caption":"از دنیای سلول‌ها تا زندگی در طبیعت", "kind":"cell"},
    {"title":"نگاه کل‌نگر", "voice":"برای شناخت یک جاندار، بررسی جداگانه هر بخش کافی نیست. اندام‌ها و دستگاه‌های بدن با یکدیگر ارتباط دارند و عملکرد هماهنگ آن‌ها باعث فعالیت درست کل جاندار می‌شود.", "caption":"همه بخش‌ها با هم کار می‌کنند!", "kind":"system"},
    {"title":"نگرش بین‌رشته‌ای", "voice":"زیست‌شناسی نوین از دانش رشته‌های دیگر هم کمک می‌گیرد. شیمی واکنش‌های مولکولی را توضیح می‌دهد، فیزیک به شناخت انرژی و نیروها کمک می‌کند و ریاضی و علوم رایانه در تحلیل داده‌های زیستی کاربرد دارند.", "caption":"وقتی علم‌ها کنار هم قرار می‌گیرند", "kind":"science"},
    {"title":"فناوری‌های نوین", "voice":"میکروسکوپ‌های پیشرفته امکان مشاهده ساختارهای بسیار کوچک را فراهم می‌کنند. تصویربرداری و تحلیل رایانه‌ای داده‌ها نیز به پژوهشگران کمک می‌کند الگوهای زیستی را دقیق‌تر بشناسند.", "caption":"ابزارهای تازه، کشف‌های شگفت‌انگیز", "kind":"micro"},
    {"title":"فعالیت: داوری علمی", "voice":"به این جمله توجه کنید: شیر حیوانی زیباست. آیا این جمله یک نتیجه علمی است؟ خیر. زیبایی به سلیقه افراد بستگی دارد و معیار اندازه‌گیری یکسانی ندارد؛ پس این جمله یک داوری سلیقه‌ای است، نه یک نتیجه علمی آزمون‌پذیر.", "caption":"نظر شخصی با نتیجه علمی فرق دارد", "kind":"judge"},
    {"title":"جمع‌بندی", "voice":"در این درس دیدیم که زیست‌شناسی نوین با نگاه کل‌نگر، همکاری میان رشته‌های علمی و استفاده از فناوری‌های تازه، شناخت دقیق‌تری از حیات به ما می‌دهد.", "caption":"کنجکاو بمان؛ جهان زنده پر از کشف است!", "kind":"finish"},
]

NAVY=(24,39,76); INK=(37,52,83); MUTED=(94,112,145)
BLUE=(61,157,255); CYAN=(63,211,211); YELLOW=(255,202,75)
CORAL=(255,119,112); PURPLE=(151,124,255); GREEN=(95,202,145)
WHITE=(255,255,255); BG=(246,249,255)

def font(size,bold=False):
    names=[
      "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in names:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

TITLE=font(68,True); SUB=font(34,True); BODY=font(27); SMALL=font(21,True)

def rr(d,box,r,fill,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

def txt(d,xy,s,f=BODY,fill=INK,anchor="mm"):
    d.text(xy,s,font=f,fill=fill,anchor=anchor,direction="rtl",stroke_width=0)

def dot(d,x,y,r,color,outline=None,w=1):
    d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=w)

def lerp(a,b,t): return int(a+(b-a)*t)

def background(t,accent):
    top=np.array((250,252,255),dtype=np.float32)
    bottom=np.array((231,244,255),dtype=np.float32)
    q=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
    grad=(top[None,None,:]*(1-q)+bottom[None,None,:]*q)
    pixels=np.broadcast_to(grad,(H,W,3)).astype(np.uint8).copy()
    im=Image.fromarray(pixels,"RGB")
    d=ImageDraw.Draw(im,"RGBA")
    # soft colorful corner bubbles and drifting sparkles
    d.ellipse((-230+int(18*math.sin(t)), -260, 440, 390),fill=(*accent,28))
    d.ellipse((1510,690+int(22*math.sin(t*.8)),2110,1290),fill=(*CYAN,25))
    for i in range(24):
        x=(i*173+int(t*(12+i%4)*2))%W; y=(i*89+70)%H
        r=3+(i%3)*2
        d.ellipse((x-r,y-r,x+r,y+r),fill=(*accent,90))
    return im

def header(d,scene,idx,t):
    rr(d,(90,55,390,112),26,WHITE)
    txt(d,(240,83),"AQUILERN",SMALL,BLUE)
    rr(d,(1510,55,1830,112),25,(255,255,255))
    txt(d,(1670,83),f"فصل آموزشی  •  {idx+1:02d}",SMALL,MUTED)
    txt(d,(960,185+int(5*math.sin(t*2))),scene["title"],TITLE,NAVY)
    rr(d,(730,240,1190,250),5,(218,229,246))
    rr(d,(730,240,730+460*(idx+1)/len(SCENES),250),5,BLUE)

def card(d,box,color=(255,255,255),outline=(226,234,248)):
    rr(d,box,38,color,outline,3)

def cell_art(d,t):
    # Cell membrane, nucleus, organelles and lively particles
    cx,cy=960,590; pulse=1+.025*math.sin(t*2.7)
    rx,ry=int(410*pulse),int(245*pulse)
    d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=(199,242,235),outline=(46,190,178),width=18)
    d.ellipse((cx-rx+28,cy-ry+28,cx+rx-28,cy+ry-28),outline=(255,255,255),width=9)
    nx=cx+int(30*math.sin(t)); ny=cy+int(12*math.cos(t*1.2))
    dot(d,nx,ny,112,PURPLE,(255,255,255),10); dot(d,nx,ny,53,(190,172,255))
    for i in range(9):
        a=i*math.tau/9+t*.32; x=cx+int(280*math.cos(a)); y=cy+int(155*math.sin(a))
        rr(d,(x-52,y-27,x+52,y+27),24,(255,181,111),(255,255,255),5)
        dot(d,x,y,8,YELLOW)
    for i in range(28):
        a=i*math.tau/28+t*(.45+(i%4)*.06)
        x=cx+int((170+20*math.sin(t+i))*math.cos(a)); y=cy+int(105*math.sin(a))
        dot(d,x,y,7,(255,255,255))
    txt(d,(960,895),"غشا • هسته • اندامک‌ها",SUB,NAVY)

def system_art(d,t):
    cx,cy=960,580
    # central organism as friendly abstract core, connected organ systems
    nodes=[(960,370,"عصبی",PURPLE),(620,550,"گردش خون",CORAL),(1300,550,"تنفس",CYAN),(760,810,"گوارش",YELLOW),(1160,810,"حرکتی",GREEN)]
    for i,(x,y,name,c) in enumerate(nodes):
        d.line((cx,cy,x,y),fill=(170,190,220),width=16)
        dot(d,x,y,88,c,(255,255,255),10)
        # small inner icon-like circles
        dot(d,x,y,28,(255,255,255))
        txt(d,(x,y+128),name,SUB,INK)
    pulse=1+0.04*math.sin(t*3)
    r=int(116*pulse); dot(d,cx,cy,r,BLUE,(255,255,255),12)
    txt(d,(cx,cy),"جاندار",SUB,WHITE)

def science_art(d,t):
    cx,cy=960,600
    dot(d,cx,cy,130,NAVY,(255,255,255),12); txt(d,(cx,cy),"زیست‌شناسی",SUB,WHITE)
    items=[("شیمی",960,355,CORAL),("فیزیک",1320,590,CYAN),("ریاضی",960,840,PURPLE),("علوم رایانه",600,590,YELLOW)]
    for i,(name,x,y,c) in enumerate(items):
        d.line((cx,cy,x,y),fill=(170,190,220),width=15)
        rr(d,(x-130,y-68,x+130,y+68),38,c,(255,255,255),9)
        txt(d,(x,y),name,SUB,NAVY)
        for j in range(5):
            a=t*.8+j*math.tau/5+i
            dot(d,x+int(165*math.cos(a)),y+int(95*math.sin(a)),7,WHITE)

def micro_art(d,t):
    # friendly illustrated microscope
    rr(d,(810,360,950,660),42,BLUE,(255,255,255),10)
    rr(d,(850,300,1100,390),36,CYAN,(255,255,255),9)
    d.line((1070,350,1190,485),fill=CORAL,width=45)
    d.line((1190,485,1110,555),fill=CORAL,width=45)
    rr(d,(780,650,1190,725),25,PURPLE,(255,255,255),9)
    d.arc((790,520,1120,900),180,355,fill=BLUE,width=42)
    rr(d,(720,860,1220,930),30,NAVY)
    dot(d,1000,790,82,(190,245,232),(255,255,255),10)
    for i in range(12):
        a=t*.7+i*math.tau/12
        dot(d,1000+int(52*math.cos(a)),790+int(52*math.sin(a)),9,CORAL if i%2 else PURPLE)
    # floating magnification bubble
    r=70+int(5*math.sin(t*3))
    dot(d,1330,470,r,(255,255,255),(CYAN),10)
    for i in range(7):
        a=t*.3+i*math.tau/7
        dot(d,1330+int(38*math.cos(a)),470+int(38*math.sin(a)),8,GREEN)
    txt(d,(960,980),"ببین • بزرگ‌نمایی کن • کشف کن",SUB,NAVY)

def judge_art(d,t):
    card(d,(235,400,850,770)); card(d,(1070,400,1685,770))
    dot(d,540,505,62,YELLOW,(255,255,255),8); txt(d,(540,505),"؟",TITLE,NAVY)
    txt(d,(540,630),"«شیر زیباست»",SUB,NAVY); txt(d,(540,710),"وابسته به سلیقه",BODY,MUTED)
    dot(d,1380,505,62,GREEN,(255,255,255),8); txt(d,(1380,505),"✓",TITLE,WHITE)
    txt(d,(1380,630),"مشاهده و سنجش",SUB,NAVY); txt(d,(1380,710),"قابل بررسی و آزمون",BODY,MUTED)
    rr(d,(880,545,1040,625),36,BLUE); txt(d,(960,585),"یا",SUB,WHITE)
    # playful floating sparkles
    for i in range(8):
        a=t*1.1+i*math.tau/8
        dot(d,960+int(245*math.cos(a)),585+int(165*math.sin(a)),6,CORAL)

def finish_art(d,t):
    cx,cy=960,610
    colors=[BLUE,CYAN,YELLOW,CORAL,PURPLE,GREEN]
    for i,c in enumerate(colors):
        a=t*.16+i*math.tau/6; x=cx+int(320*math.cos(a)); y=cy+int(205*math.sin(a))
        d.line((cx,cy,x,y),fill=(177,195,222),width=12)
        dot(d,x,y,70,c,(255,255,255),8)
        dot(d,x,y,18,WHITE)
    r=125+int(7*math.sin(t*3))
    dot(d,cx,cy,r,NAVY,(255,255,255),12)
    txt(d,(cx,cy),"کشف حیات",SUB,WHITE)
    for i in range(18):
        a=t*.7+i*math.tau/18
        x=cx+int(470*math.cos(a)); y=cy+int(300*math.sin(a))
        dot(d,x,y,5,colors[i%6])

DRAW={"cell":cell_art,"system":system_art,"science":science_art,"micro":micro_art,"judge":judge_art,"finish":finish_art}

def make_frame(scene,index,t):
    accent=[BLUE,CYAN,CORAL,PURPLE,YELLOW,GREEN][index]
    im=background(t,accent); d=ImageDraw.Draw(im)
    header(d,scene,index,t)
    DRAW[scene["kind"]](d,t)
    # Caption pill with a gentle entrance pulse
    scale=1+0.012*math.sin(t*3)
    width=int(1120*scale)
    rr(d,(960-width//2,990-38,960+width//2,990+38),32,WHITE,(222,232,248),3)
    txt(d,(960,990),scene["caption"],SUB,INK)
    return np.asarray(im)

async def make_audio(text,path):
    await edge_tts.Communicate(text,voice="fa-IR-FaridNeural",rate="+2%",volume="+0%").save(str(path))

async def main():
    clips=[]
    for i,scene in enumerate(SCENES):
        audio_path=AUDIO/f"scene_{i+1}.mp3"
        await make_audio(scene["voice"],audio_path)
        audio=AudioFileClip(str(audio_path))
        duration=audio.duration+1.6
        clip=VideoClip(lambda t,s=scene,n=i: make_frame(s,n,t),duration=duration).with_audio(audio)
        clips.append(clip)
    final=concatenate_videoclips(clips,method="compose")
    final.write_videofile(str(OUT/"AQUILERN_Biology_Grade10.mp4"),fps=24,codec="libx264",audio_codec="aac",preset="medium",threads=2)
    final.close()
    for clip in clips: clip.close()

if __name__=="__main__":
    asyncio.run(main())
