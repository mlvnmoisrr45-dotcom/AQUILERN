import asyncio
import math
import random
import time
from pathlib import Path
from io import BytesIO

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
import edge_tts
from moviepy import AudioFileClip, VideoClip, concatenate_videoclips

W, H = 1920, 1080
OUT = Path("output")
ASSETS = OUT / "photos"
AUDIO = OUT / "audio"
for folder in (OUT, ASSETS, AUDIO):
    folder.mkdir(parents=True, exist_ok=True)

SCENES = [
    {
        "title": "زیست‌شناسی نوین",
        "voice": "زیست‌شناسی علمی است که حیات را مطالعه می‌کند. در نگاه نوین، دانشمندان فقط به شکل ظاهری جانداران توجه نمی‌کنند؛ آن‌ها ساختارها، فرایندها و ارتباط موجودات زنده با محیط را بررسی می‌کنند.",
        "caption": "از دنیای سلول‌ها تا زندگی در طبیعت",
        "queries": ["animal cell under microscope micrograph", "forest biodiversity nature ecosystem"],
        "accent": (40, 166, 190),
    },
    {
        "title": "نگاه کل‌نگر",
        "voice": "برای شناخت یک جاندار، بررسی جداگانه هر بخش کافی نیست. اندام‌ها و دستگاه‌های بدن با یکدیگر ارتباط دارند و عملکرد هماهنگ آن‌ها باعث فعالیت درست کل جاندار می‌شود.",
        "caption": "همه بخش‌ها با هم کار می‌کنند",
        "queries": ["human heart anatomy medical illustration", "human lungs anatomy medical illustration"],
        "accent": (232, 112, 103),
    },
    {
        "title": "نگرش بین‌رشته‌ای",
        "voice": "زیست‌شناسی نوین از دانش رشته‌های دیگر هم کمک می‌گیرد. شیمی واکنش‌های مولکولی را توضیح می‌دهد، فیزیک به شناخت انرژی و نیروها کمک می‌کند و ریاضی و علوم رایانه در تحلیل داده‌های زیستی کاربرد دارند.",
        "caption": "وقتی علم‌ها کنار هم قرار می‌گیرند",
        "queries": ["scientist laboratory research chemistry", "scientist computer data science laboratory"],
        "accent": (125, 105, 208),
    },
    {
        "title": "فناوری‌های نوین",
        "voice": "میکروسکوپ‌های پیشرفته امکان مشاهده ساختارهای بسیار کوچک را فراهم می‌کنند. تصویربرداری و تحلیل رایانه‌ای داده‌ها نیز به پژوهشگران کمک می‌کند الگوهای زیستی را دقیق‌تر بشناسند.",
        "caption": "ابزارهای تازه، کشف‌های شگفت‌انگیز",
        "queries": ["scientist using microscope laboratory", "microscopic cells fluorescence microscopy"],
        "accent": (44, 153, 135),
    },
    {
        "title": "فعالیت: داوری علمی",
        "voice": "به این جمله توجه کنید: شیر حیوانی زیباست. آیا این جمله یک نتیجه علمی است؟ خیر. زیبایی به سلیقه افراد بستگی دارد و معیار اندازه‌گیری یکسانی ندارد؛ پس این جمله یک داوری سلیقه‌ای است، نه یک نتیجه علمی آزمون‌پذیر.",
        "caption": "نظر شخصی با نتیجه علمی فرق دارد",
        "queries": ["cow", "cattle"],
        "accent": (219, 151, 53),
    },
    {
        "title": "جمع‌بندی",
        "voice": "در این درس دیدیم که زیست‌شناسی نوین با نگاه کل‌نگر، همکاری میان رشته‌های علمی و استفاده از فناوری‌های تازه، شناخت دقیق‌تری از حیات به ما می‌دهد.",
        "caption": "کنجکاو بمان؛ جهان زنده پر از کشف است",
        "queries": ["beautiful nature forest sunlight biodiversity", "scientist looking through microscope laboratory"],
        "accent": (48, 132, 190),
    },
]

def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

TITLE = get_font(66, True)
SUB = get_font(34, True)
SMALL = get_font(20)

def rtl(draw, xy, text, font, fill, anchor="mm"):
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, direction="rtl")

# Curated sources chosen only for the exact topics on the photographed Grade 10 biology page.
# Each scene receives only images that illustrate its own teaching point.
PHOTO_SOURCES = [
 [
  ("Animal cell with organelles","https://commons.wikimedia.org/wiki/Special:FilePath/Animal_Cell.jpg","Chippolito — CC BY-SA 3.0","https://commons.wikimedia.org/wiki/File:Animal_Cell.jpg"),
  ("Microscopic observation of animal cells","https://commons.wikimedia.org/wiki/Special:FilePath/C%C3%A9lulas_animais.jpg","GEDEAOLABD1 — CC BY-SA","https://commons.wikimedia.org/wiki/File:C%C3%A9lulas_animais.jpg")
 ],
 [
  ("Heart and lungs anatomy","https://commons.wikimedia.org/wiki/Special:FilePath/Heart_%26_Lungs.png","BruceBlaus — CC BY-SA 4.0","https://commons.wikimedia.org/wiki/File:Heart_%26_Lungs.png"),
  ("Heart and lungs anatomical view","https://commons.wikimedia.org/wiki/Special:FilePath/Heart_and_lungs.jpg","Anatomist90 — CC BY-SA 3.0","https://commons.wikimedia.org/wiki/File:Heart_and_lungs.jpg")
 ],
 [
  ("Molecule ball-and-stick scientific model","https://commons.wikimedia.org/wiki/Special:FilePath/Malonic_acid_molecule_ball_from_xtal.png","Ben Mills / Jynto — CC BY-SA","https://commons.wikimedia.org/wiki/File:Malonic_acid_molecule_ball_from_xtal.png"),
  ("DNA sequencing in laboratory","https://commons.wikimedia.org/wiki/Special:FilePath/DNA_sequencing.jpg","National Cancer Institute — public domain","https://commons.wikimedia.org/wiki/File:DNA_sequencing.jpg")
 ],
 [
  ("Scientist using a microscope","https://commons.wikimedia.org/wiki/Special:FilePath/Doctor_looking_in_the_microscope.jpg","Nenad Stojkovic — CC BY 2.0","https://commons.wikimedia.org/wiki/File:Doctor_looking_in_the_microscope.jpg"),
  ("DNA sequencing technology","https://commons.wikimedia.org/wiki/Special:FilePath/Shotgun_sequencing_lg.jpg","National Human Genome Research Institute — public domain","https://commons.wikimedia.org/wiki/File:Shotgun_sequencing_lg.jpg")
 ],
 [
  ("Cow grazing in a meadow","https://commons.wikimedia.org/wiki/Special:FilePath/Grazing_Cow.jpg","Wann Majaw — CC0","https://commons.wikimedia.org/wiki/File:Grazing_Cow.jpg"),
  ("Cows grazing on pasture","https://commons.wikimedia.org/wiki/Special:FilePath/GrazingCowsPasture.jpg","Multimotyl — CC BY-SA 3.0","https://commons.wikimedia.org/wiki/File:GrazingCowsPasture.jpg")
 ],
 [
  ("Animal cell with organelles","https://commons.wikimedia.org/wiki/Special:FilePath/Animal_Cell.jpg","Chippolito — CC BY-SA 3.0","https://commons.wikimedia.org/wiki/File:Animal_Cell.jpg"),
  ("Microscope observation","https://commons.wikimedia.org/wiki/Special:FilePath/Doctor_looking_in_the_microscope.jpg","Nenad Stojkovic — CC BY 2.0","https://commons.wikimedia.org/wiki/File:Doctor_looking_in_the_microscope.jpg")
 ]
]

def fetch_scene_photos():
    credits=[]
    headers={
        "User-Agent":"AQUILERN educational video renderer (contact: repository owner)",
        "Accept":"image/avif,image/webp,image/apng,image/*,*/*;q=0.8"
    }
    session=requests.Session()
    session.headers.update(headers)

    for i, sources in enumerate(PHOTO_SOURCES):
        saved=[]
        for j,(title,url,author,page) in enumerate(sources):
            target=ASSETS/f"scene_{i+1}_{j+1}.jpg"
            if not target.exists():
                last_error=None
                # Ask Wikimedia for a 1280px thumbnail instead of downloading
                # the original full-resolution file (reduces bandwidth/rate pressure).
                filename=requests.utils.unquote(page.rsplit("/",1)[-1])
                thumb_url=None
                for attempt, delay in enumerate((0,5,15,30,60)):
                    if delay:
                        time.sleep(delay)
                    try:
                        api=session.get(
                            "https://commons.wikimedia.org/w/api.php",
                            params={
                                "action":"query",
                                "titles":f"File:{filename}",
                                "prop":"imageinfo",
                                "iiprop":"url",
                                "iiurlwidth":1280,
                                "format":"json"
                            },
                            timeout=45
                        )
                        api.raise_for_status()
                        pages=api.json().get("query",{}).get("pages",{})
                        info=next(iter(pages.values())).get("imageinfo",[])
                        if info:
                            thumb_url=info[0].get("thumburl") or info[0].get("url")
                        if thumb_url:
                            break
                    except Exception as exc:
                        last_error=exc
                        print(f"Thumbnail lookup retry {attempt+1}/5 for {title}: {exc}")

                candidates=[thumb_url] if thumb_url else []
                # Keep the original URL as a last resort if thumbnail lookup fails.
                candidates.append(url)
                for candidate in candidates:
                    for attempt, delay in enumerate((0,10,25,60)):
                        if delay:
                            time.sleep(delay)
                        try:
                            response=session.get(candidate,timeout=90,allow_redirects=True)
                            if response.status_code == 429:
                                raise requests.HTTPError("HTTP 429 rate limited by Wikimedia")
                            response.raise_for_status()
                            image=Image.open(BytesIO(response.content)).convert("RGB")
                            image.thumbnail((1600,1600),Image.Resampling.LANCZOS)
                            image.save(target,"JPEG",quality=90,optimize=True)
                            last_error=None
                            break
                        except Exception as exc:
                            last_error=exc
                            print(f"Photo retry {attempt+1}/4 for {title}: {exc}")
                    if target.exists():
                        break
                if last_error and not target.exists():
                    print(f"Photo unavailable: {title}: {last_error}")
                    continue
            saved.append(target)
            credits.append(f"{title} | {author} | {page}")
        if not saved:
            raise RuntimeError(f"Could not retrieve curated photo sources for scene: {SCENES[i]['title']}")
        SCENES[i]["photos"]=saved
    (OUT/"IMAGE_CREDITS.txt").write_text(
        "AQUILERN Biology Grade 10 — Image sources\\n\\n"+"\\n".join(credits),
        encoding="utf-8"
    )

def make_photo_frame(path, t, duration, accent):
    im = Image.open(path).convert("RGB")
    # Slow cinematic Ken Burns zoom and pan.
    progress = max(0.0, min(1.0, t / max(duration, 0.1)))
    zoom = 1.04 + 0.10 * progress
    crop_w = int(W / zoom)
    crop_h = int(H / zoom)
    max_x = max(0, im.width - crop_w)
    max_y = max(0, im.height - crop_h)
    left = int(max_x * (0.25 + 0.5 * progress))
    top = int(max_y * (0.65 - 0.3 * progress))
    left = max(0, min(max_x, left)); top = max(0, min(max_y, top))
    crop = im.crop((left, top, left + crop_w, top + crop_h))
    frame = ImageOps.fit(crop, (W, H), method=Image.Resampling.LANCZOS)
    frame = ImageEnhance.Color(frame).enhance(1.12)
    frame = ImageEnhance.Contrast(frame).enhance(1.04)
    # A gentle dark gradient at the bottom makes captions readable without hiding the photo.
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for y in range(610, H):
        alpha = int(8 + 155 * ((y-610)/(H-610))**1.5)
        od.line((0,y,W,y), fill=(7,20,40,alpha))
    # Soft color wash on the left for a cinematic educational look.
    od.rounded_rectangle((70,65,520,125), radius=28, fill=(*accent,210))
    frame = Image.alpha_composite(frame.convert("RGBA"), overlay)
    return frame

def make_frame(scene, index, t, duration):
    photo_index = 0 if len(scene["photos"]) == 1 or t < duration * 0.52 else 1
    local_t = t if photo_index == 0 else t - duration * 0.52
    local_duration = duration if len(scene["photos"]) == 1 else duration * 0.48
    frame = make_photo_frame(scene["photos"][photo_index], local_t, local_duration, scene["accent"])
    d = ImageDraw.Draw(frame, "RGBA")
    # Brand label
    d.rounded_rectangle((80,70,440,132), radius=28, fill=(*scene["accent"],225))
    rtl(d,(260,101),"AQUILERN  |  Learn Without Limits",SMALL,(255,255,255,255))
    # Header with translucent glass panel
    d.rounded_rectangle((1050,72,1835,190), radius=32, fill=(8,23,48,175), outline=(255,255,255,95), width=2)
    rtl(d,(1440,130),scene["title"],TITLE,(255,255,255,255))
    # Captions
    d.rounded_rectangle((250,850,1670,1000), radius=38, fill=(8,20,40,190), outline=(255,255,255,90), width=2)
    rtl(d,(960,925),scene["caption"],SUB,(255,255,255,255))
    # Small progress indicator
    bar_x, bar_y, bar_w = 250, 1020, 1420
    d.rounded_rectangle((bar_x,bar_y,bar_x+bar_w,bar_y+8), radius=4, fill=(255,255,255,95))
    d.rounded_rectangle((bar_x,bar_y,bar_x+int(bar_w*(index+1)/len(SCENES)),bar_y+8), radius=4, fill=(*scene["accent"],255))
    return np.asarray(frame.convert("RGB"))

async def make_audio(text, path):
    await edge_tts.Communicate(text, voice="fa-IR-FaridNeural", rate="+2%", volume="+0%").save(str(path))

async def main():
    fetch_scene_photos()
    clips = []
    for i, scene in enumerate(SCENES):
        audio_path = AUDIO / f"scene_{i+1}.mp3"
        await make_audio(scene["voice"], audio_path)
        audio = AudioFileClip(str(audio_path))
        duration = audio.duration + 1.5
        clip = VideoClip(lambda t,s=scene,n=i,dur=duration: make_frame(s,n,t,dur), duration=duration).with_audio(audio)
        clips.append(clip)
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(str(OUT/"AQUILERN_Biology_Grade10.mp4"), fps=24, codec="libx264", audio_codec="aac", preset="medium", threads=2)
    final.close()
    for clip in clips:
        clip.close()

if __name__ == "__main__":
    asyncio.run(main())
