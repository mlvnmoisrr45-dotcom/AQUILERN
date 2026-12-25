import asyncio
import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

W, H = 1920, 1080
OUT = Path("output")
OUT.mkdir(exist_ok=True)
AUDIO = OUT / "audio"
AUDIO.mkdir(exist_ok=True)

SCENES = [
    ("زیست‌شناسی نوین", "زیست‌شناسی، علمی برای شناخت حیات و بررسی ارتباط پیچیده میان جانداران و محیط زندگی آن‌هاست.",
     ["شناخت حیات", "بررسی جانداران", "ارتباط با محیط"]),
    ("نگاه کل‌نگر", "برای شناخت یک جاندار، تنها بررسی اجزای جداگانه کافی نیست؛ باید ارتباط میان اجزا و عملکرد کل سامانه را هم بررسی کنیم.",
     ["اجزا در کنار هم", "ارتباط و تعامل", "عملکرد یک سامانه"]),
    ("نگرش بین‌رشته‌ای", "زیست‌شناسی نوین از دانش رشته‌های گوناگون مانند شیمی، فیزیک، ریاضی و علوم رایانه کمک می‌گیرد.",
     ["زیست‌شناسی", "شیمی و فیزیک", "ریاضی و رایانه"]),
    ("فناوری‌های نوین", "ابزارهایی مانند میکروسکوپ‌های پیشرفته، تصویربرداری و تحلیل داده‌ها به دانشمندان کمک می‌کنند پدیده‌های زیستی را دقیق‌تر مطالعه کنند.",
     ["میکروسکوپ پیشرفته", "تصویربرداری", "تحلیل داده"]),
    ("فعالیت: داوری علمی", "جملهٔ شیر حیوانی زیباست، یک داوری سلیقه‌ای است؛ زیرا زیبایی به نظر افراد بستگی دارد و نتیجه‌ای قابل اندازه‌گیری و آزمون علمی نیست.",
     ["زیبایی: داوری سلیقه‌ای", "قابل اندازه‌گیری نیست", "نتیجهٔ علمی محسوب نمی‌شود"]),
    ("جمع‌بندی", "زیست‌شناسی نوین با نگاه کل‌نگر، همکاری میان رشته‌ها و فناوری‌های تازه، شناخت ما از حیات را گسترش می‌دهد.",
     ["نگاه کل‌نگر", "همکاری بین‌رشته‌ای", "فناوری‌های نوین"]),
]

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_slide(index, title, narration, bullets):
    im = Image.new("RGB", (W, H), (7, 17, 39))
    d = ImageDraw.Draw(im)
    # subtle technical grid
    for x in range(0, W, 80):
        d.line((x, 0, x, H), fill=(14, 33, 61), width=1)
    for y in range(0, H, 80):
        d.line((0, y, W, y), fill=(14, 33, 61), width=1)
    d.rounded_rectangle((90, 75, W-90, H-75), radius=34, outline=(36, 105, 166), width=3)
    d.text((W-150, 125), f"AQUILERN  /  {index+1:02d}", font=font(30, True), fill=(226, 184, 91), anchor="ra")
    d.text((W-150, 260), title, font=font(76, True), fill=(245, 248, 255), anchor="ra", direction="rtl")
    d.line((W-150, 345, 150, 345), fill=(49, 157, 224), width=5)
    y = 455
    for b in bullets:
        d.ellipse((W-190, y+10, W-160, y+40), fill=(226, 184, 91))
        d.text((W-225, y), b, font=font(43), fill=(190, 215, 239), anchor="ra", direction="rtl")
        y += 115
    d.text((150, H-145), "Learn Without Limits.", font=font(27), fill=(113, 150, 184))
    return im

async def make_audio(text, path):
    communicate = edge_tts.Communicate(text, voice="fa-IR-DilaraNeural", rate="+0%", volume="+0%")
    await communicate.save(str(path))

async def main():
    clips = []
    for i, (title, narration, bullets) in enumerate(SCENES):
        audio_path = AUDIO / f"scene_{i+1}.mp3"
        await make_audio(narration, audio_path)
        audio = AudioFileClip(str(audio_path))
        slide_path = OUT / f"slide_{i+1}.png"
        make_slide(i, title, narration, bullets).save(slide_path)
        duration = max(audio.duration + 1.0, 7.0)
        clip = ImageClip(str(slide_path)).with_duration(duration).with_audio(audio)
        clips.append(clip)
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(str(OUT / "AQUILERN_Biology_Grade10.mp4"),
                          fps=24, codec="libx264", audio_codec="aac",
                          preset="medium", threads=2)
    final.close()
    for c in clips:
        c.close()

if __name__ == "__main__":
    asyncio.run(main())
