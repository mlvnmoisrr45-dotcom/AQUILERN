import asyncio
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from moviepy import AudioFileClip, VideoClip, concatenate_videoclips

W, H = 1920, 1080
OUT = Path("output")
AUDIO = OUT / "audio"
OUT.mkdir(exist_ok=True)
AUDIO.mkdir(exist_ok=True)

# Each lesson scene has a spoken explanation and a visual animation concept.
SCENES = [
    {
        "title": "زیست‌شناسی نوین",
        "voice": "زیست‌شناسی علمی است که حیات را مطالعه می‌کند. در نگاه نوین، دانشمندان فقط به شکل ظاهری جانداران توجه نمی‌کنند؛ آن‌ها ساختارها، فرایندها و ارتباط موجودات زنده با محیط را بررسی می‌کنند.",
        "caption": "حیات را در چندین مقیاس بررسی می‌کنیم",
        "kind": "cell",
    },
    {
        "title": "نگاه کل‌نگر",
        "voice": "برای شناخت یک جاندار، بررسی جداگانه هر بخش کافی نیست. اندام‌ها و دستگاه‌های بدن با یکدیگر ارتباط دارند و عملکرد هماهنگ آن‌ها باعث فعالیت درست کل جاندار می‌شود.",
        "caption": "اجزا در ارتباط با یکدیگر معنا پیدا می‌کنند",
        "kind": "system",
    },
    {
        "title": "نگرش بین‌رشته‌ای",
        "voice": "زیست‌شناسی نوین از دانش رشته‌های دیگر هم کمک می‌گیرد. شیمی واکنش‌های مولکولی را توضیح می‌دهد، فیزیک به شناخت انرژی و نیروها کمک می‌کند و ریاضی و علوم رایانه در تحلیل داده‌های زیستی کاربرد دارند.",
        "caption": "شیمی • فیزیک • ریاضی • علوم رایانه",
        "kind": "interdisciplinary",
    },
    {
        "title": "فناوری‌های نوین",
        "voice": "میکروسکوپ‌های پیشرفته امکان مشاهده ساختارهای بسیار کوچک را فراهم می‌کنند. تصویربرداری و تحلیل رایانه‌ای داده‌ها نیز به پژوهشگران کمک می‌کند الگوهای زیستی را دقیق‌تر بشناسند.",
        "caption": "از مشاهده تا تحلیل داده",
        "kind": "microscope",
    },
    {
        "title": "فعالیت: داوری علمی",
        "voice": "به این جمله توجه کنید: شیر حیوانی زیباست. آیا این جمله یک نتیجه علمی است؟ خیر. زیبایی به سلیقه افراد بستگی دارد و معیار اندازه‌گیری یکسانی ندارد؛ پس این جمله یک داوری سلیقه‌ای است، نه یک نتیجه علمی آزمون‌پذیر.",
        "caption": "زیبا بودن، داوری سلیقه‌ای است",
        "kind": "judgement",
    },
    {
        "title": "جمع‌بندی",
        "voice": "در این درس دیدیم که زیست‌شناسی نوین با نگاه کل‌نگر، همکاری میان رشته‌های علمی و استفاده از فناوری‌های تازه، شناخت دقیق‌تری از حیات به ما می‌دهد.",
        "caption": "نگاه کل‌نگر + همکاری علمی + فناوری",
        "kind": "summary",
    },
]

BG = (7, 17, 39)
BLUE = (48, 164, 232)
GOLD = (232, 190, 96)
WHITE = (244, 248, 255)
PALE = (180, 211, 235)

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT_TITLE = get_font(66, True)
FONT_CAPTION = get_font(34, True)
FONT_SMALL = get_font(25)

def label(draw, xy, text, font, fill=WHITE, anchor="mm"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, direction="rtl")

def line(draw, pts, fill=BLUE, width=6):
    draw.line(pts, fill=fill, width=width, joint="curve")

def node(draw, x, y, r, fill, outline=WHITE, width=4):
    draw.ellipse((x-r, y-r, x+r, y+r), fill=fill, outline=outline, width=width)

def draw_cell(d, t):
    cx, cy = 960, 590
    pulse = 1 + 0.035 * math.sin(t * 2.2)
    rx, ry = int(390*pulse), int(245*pulse)
    d.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=(15, 65, 92), outline=BLUE, width=12)
    d.ellipse((cx-rx+28, cy-ry+28, cx+rx-28, cy+ry-28), outline=(86, 190, 220), width=4)
    # Nucleus and organelles drift gently.
    nx, ny = cx + int(35*math.sin(t)), cy + int(12*math.cos(t*0.8))
    node(d, nx, ny, 105, (74, 69, 150), (177, 166, 255), 8)
    node(d, nx, ny, 48, (119, 106, 205), (205, 197, 255), 3)
    for i in range(8):
        a = i * math.tau / 8 + t * 0.22
        x = cx + int(260*math.cos(a))
        y = cy + int(145*math.sin(a))
        d.ellipse((x-40, y-22, x+40, y+22), fill=(28, 132, 124), outline=(104, 232, 198), width=5)
    # Moving particles
    for i in range(18):
        a = i * math.tau / 18 + t * (0.25 + (i % 3)*0.05)
        x = cx + int(180*math.cos(a))
        y = cy + int(95*math.sin(a))
        node(d, x, y, 7, GOLD, GOLD, 1)
    label(d, (960, 315), "سلول؛ واحد بنیادی حیات", FONT_CAPTION, GOLD)
    label(d, (960, 900), "هسته  •  اندامک‌ها  •  غشای سلولی", FONT_CAPTION, PALE)

def draw_system(d, t):
    cx, cy = 960, 610
    positions = [(960,390),(650,570),(1270,570),(790,820),(1130,820)]
    # Connecting links pulse in brightness.
    for i, (x,y) in enumerate(positions):
        line(d, [(cx,cy),(x,y)], (45, int(125+55*(0.5+0.5*math.sin(t*2+i))), 190), 10)
    node(d,cx,cy,115,(27,92,145),GOLD,9)
    label(d,(cx,cy),"جاندار",FONT_CAPTION)
    names = ["دستگاه عصبی","دستگاه گردش خون","دستگاه تنفس","دستگاه گوارش","دستگاه حرکتی"]
    for (x,y), name in zip(positions,names):
        node(d,x,y,75,(21,76,112),BLUE,7)
        label(d,(x,y+115),name,FONT_SMALL,PALE)

def draw_interdisciplinary(d, t):
    cx,cy=960,610
    node(d,cx,cy,135,(24,91,142),GOLD,9)
    label(d,(cx,cy),"زیست‌شناسی",FONT_CAPTION)
    items=[("شیمی",960,355),("فیزیک",1320,610),("ریاضی",960,865),("علوم رایانه",600,610)]
    for i,(name,x,y) in enumerate(items):
        a=math.atan2(y-cy,x-cx)
        orbit=18*math.sin(t*1.6+i)
        xx=int(x+orbit*math.cos(a+math.pi/2)); yy=int(y+orbit*math.sin(a+math.pi/2))
        line(d,[(cx,cy),(xx,yy)],BLUE,8)
        node(d,xx,yy,90,(22,73,111),WHITE,5)
        label(d,(xx,yy),name,FONT_CAPTION)
    # small molecule orbit
    for i in range(6):
        a=t*0.5+i*math.tau/6
        node(d,960+int(255*math.cos(a)),610+int(255*math.sin(a)),12,GOLD,GOLD,1)

def draw_microscope(d,t):
    # Stylized microscope, animated scanning beam and specimen dish.
    d.rounded_rectangle((785,365,905,650),radius=35,fill=(38,105,145),outline=WHITE,width=7)
    d.rounded_rectangle((845,300,1080,390),radius=28,fill=(38,105,145),outline=WHITE,width=7)
    line(d,[(1050,345),(1155,465),(1090,520)],GOLD,28)
    line(d,[(1080,520),(900,700),(780,700)],BLUE,35)
    d.rounded_rectangle((690,690,1190,755),radius=25,fill=(24,83,120),outline=WHITE,width=6)
    d.ellipse((790,755,1090,835),fill=(14,48,80),outline=BLUE,width=7)
    # Animated scan in specimen
    scan_x=820+int((math.sin(t*1.5)+1)*115)
    line(d,[(scan_x,770),(scan_x,820)],GOLD,8)
    for i in range(7):
        a=t*0.7+i*math.tau/7
        x=940+int(90*math.cos(a)); y=795+int(20*math.sin(a))
        node(d,x,y,8,(110,230,208),(110,230,208),1)
    label(d,(960,260),"میکروسکوپ و مشاهده ساختارهای ریز",FONT_CAPTION,GOLD)
    label(d,(960,920),"نمونه‌برداری  ←  تصویربرداری  ←  تحلیل",FONT_CAPTION,PALE)

def draw_judgement(d,t):
    # A balanced comparison: opinion versus measurable evidence.
    d.rounded_rectangle((260,390,850,760),radius=38,fill=(20,62,100),outline=BLUE,width=7)
    d.rounded_rectangle((1070,390,1660,760),radius=38,fill=(20,62,100),outline=GOLD,width=7)
    label(d,(555,475),"داوری سلیقه‌ای",FONT_CAPTION,GOLD)
    label(d,(555,585),"«شیر زیباست»",FONT_TITLE)
    label(d,(555,680),"وابسته به نظر افراد",FONT_SMALL,PALE)
    label(d,(1365,475),"بررسی علمی",FONT_CAPTION,GOLD)
    label(d,(1365,585),"مشاهده و سنجش",FONT_TITLE)
    label(d,(1365,680),"قابل آزمون و بررسی",FONT_SMALL,PALE)
    # Animated dividing marker
    x=960+int(20*math.sin(t*2))
    line(d,[(x,420),(x,735)],WHITE,5)
    node(d,x,575,24,GOLD,GOLD,1)

def draw_summary(d,t):
    cx,cy=960,620
    names=["نگاه کل‌نگر","همکاری رشته‌ها","فناوری نوین"]
    for i,name in enumerate(names):
        a=t*0.18+i*math.tau/3
        x=cx+int(300*math.cos(a)); y=cy+int(190*math.sin(a))
        line(d,[(cx,cy),(x,y)],BLUE,9)
        node(d,x,y,100,(22,77,116),GOLD,6)
        label(d,(x,y),name,FONT_SMALL)
    node(d,cx,cy,120,(25,91,145),WHITE,8)
    label(d,(cx,cy),"شناخت حیات",FONT_CAPTION)

DRAWERS = {
    "cell": draw_cell,
    "system": draw_system,
    "interdisciplinary": draw_interdisciplinary,
    "microscope": draw_microscope,
    "judgement": draw_judgement,
    "summary": draw_summary,
}

def make_frame(scene, index, t):
    im = Image.new("RGB",(W,H),BG)
    d = ImageDraw.Draw(im)
    # Subtle moving background particles.
    for i in range(32):
        x=(i*173 + int(t*18*(i%3+1))) % W
        y=(i*97) % H
        d.ellipse((x,y,x+4,y+4),fill=(25,58,87))
    d.text((W-105,75),f"AQUILERN  /  {index+1:02d}",font=FONT_SMALL,fill=GOLD,anchor="ra")
    label(d,(960,155),scene["title"],FONT_TITLE)
    DRAWERS[scene["kind"]](d,t)
    # Caption strip
    d.rounded_rectangle((190,930,1730,1010),radius=28,fill=(11,36,64),outline=(38,105,166),width=3)
    label(d,(960,970),scene["caption"],FONT_CAPTION,WHITE)
    d.text((105,1035),"Learn Without Limits.",font=FONT_SMALL,fill=(113,150,184))
    return np.asarray(im)

async def make_audio(text,path):
    # Farid is the Persian male neural voice.
    speech=edge_tts.Communicate(text,voice="fa-IR-FaridNeural",rate="-4%",volume="+0%")
    await speech.save(str(path))

async def main():
    clips=[]
    for i,scene in enumerate(SCENES):
        audio_path=AUDIO/f"scene_{i+1}.mp3"
        await make_audio(scene["voice"],audio_path)
        audio=AudioFileClip(str(audio_path))
        duration=audio.duration+1.4
        clip=VideoClip(lambda t,s=scene,n=i: make_frame(s,n,t),duration=duration).with_audio(audio)
        clips.append(clip)
    final=concatenate_videoclips(clips,method="compose")
    final.write_videofile(
        str(OUT/"AQUILERN_Biology_Grade10.mp4"),
        fps=24,codec="libx264",audio_codec="aac",preset="medium",threads=2
    )
    final.close()
    for clip in clips:
        clip.close()

if __name__=="__main__":
    asyncio.run(main())
