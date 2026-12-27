#!/usr/bin/env python3
"""GNUTUX OS promotional video (Arabic and English) from the install test's
pictures, plus the slides for the website.

    python3 tools/make-promo.py SHOTS_DIR OUT_DIR [--clip rec-desktop.mp4]

SHOTS_DIR holds the pictures live/test/host.py takes (install-03-language.png,
desktop-25-store.png, boot-z-first-screen.png...); OUT_DIR gets
gnutux-os-promo-ar.mp4, gnutux-os-promo-en.mp4 (1920x1080, H.264, no sound)
and slides/<key>.jpg (1280x800) for tools/slides.py. --clip adds a sped-up
part of the screen recording (host.py with GNUTUX_RECORD=1) before the end.
Run by .github/workflows/promo.yml; the videos are shown to the user before
anything is published (user rule).
Needs Pillow (with raqm, or arabic-reshaper + python-bidi) and ffmpeg.
"""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "files/system/usr/share/fonts/gnutux-arabic"
WALL = ROOT / "files/system/usr/share/wallpapers"
W, H, FPS = 1920, 1080, 30
SLIDE, FADE = 3.4, 0.6          # seconds a picture stays; cross-fade
# the part of the desktop recording (10x speed) with the menus, the store and the
# updater; its first seconds are the wait while the test logs in
CLIP_START, CLIP_LEN = 8, 18
GOLD, GOLD_HI, INK = (217, 170, 42), (238, 210, 41), (245, 238, 220)
RELEASE = {"ar": "سلا 26.12.27", "en": "Salé 26.12.27"}  # under "GNUTUX OS" (one script per line)
SITE = "salehgnutux.github.io/GNUTUX-OS"

# key (the picture's name without its number) -> caption
STORY = [
    ("installer-as-the-user-sees-it", "جرّب النظام من القرص الحي، ثم ثبّته بنقرة", "Try it live, then install with one click"),
    ("language", "اختر لغتك: العربية أولاً", "Pick your language"),
    ("date-time", "المنطقة الزمنية والوقت", "Time zone and clock"),
    ("method", "اختر القرص وطريقة التثبيت", "Choose the disk and how to install"),
    ("storage-configuration", "تشفير اختياري للقرص", "Optional disk encryption"),
    ("accounts", "أنشئ حسابك", "Create your account"),
    ("review", "راجع كل شيء قبل البدء", "Review everything before it starts"),
    ("installed", "اكتمل التثبيت", "Installed"),
    ("z-first-screen", "الإعداد الأول عند الإقلاع", "First setup at the first boot"),
    ("desktop", "سطح مكتب KDE Plasma بألوان GNUTUX", "KDE Plasma in the GNUTUX colors"),
    ("modern-menu", "قائمة التطبيقات", "The application menu"),
    ("classic", "سبعة أشكال جاهزة لسطح المكتب: كلاسيكي", "Seven ready-made layouts: Classic"),
    ("twin", "شريطان", "Twin bars"),
    ("dock", "شريط إرساء", "Dock"),
    ("centered", "متوسّط", "Centered"),
    ("unity", "شريط جانبي", "Side bar"),
    ("topbar-menu", "شريط علوي مع القائمة العامة", "Top bar with the global menu"),
    ("store", "متجر GNUTUX: كل مشاريع GNUTUX الحرة، وأحدث إصداراتها", "GNUTUX Store: every free GNUTUX project, newest releases first"),
    ("updater", "محدّث GNUTUX: النظام يتحدّث وحده، ويمكنك الرجوع", "GNUTUX Updater: updates itself, and you can go back"),
    ("brave-browser", "المتصفحان Brave و Firefox", "Brave and Firefox browsers"),
]
END_TEXT = {"ar": ["حر ومفتوح المصدر", "الخفيف · القياسي · الشامل", SITE],
            "en": ["Free and open source", "Lite · Standard · Pro", SITE]}
# the second card: one script per line (mixed lines come out in the wrong order)
INTRO_SUB = {"ar": ["توزيعة لينكس ذرّية، عربية أولاً", "Fedora · KDE Plasma"],
             "en": ["An atomic Linux distribution", "Fedora · KDE Plasma"]}

RAQM = features.check("raqm")
if not RAQM:
    import arabic_reshaper  # noqa: E402
    from bidi.algorithm import get_display  # noqa: E402


def font(size, bold=True):
    return ImageFont.truetype(str(FONTS / ("Tajawal-Bold.ttf" if bold else "Tajawal-Light.ttf")), size)


def text(draw, xy, s, f, fill, lang, anchor="mm"):
    if lang == "ar" or re.search(r"[\u0600-\u06FF]", s):
        if RAQM:
            draw.text(xy, s, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")
            return
        s = get_display(arabic_reshaper.reshape(s))
    draw.text(xy, s, font=f, fill=fill, anchor=anchor)


def background():
    src = WALL / "GNUTUX-Sale-City/contents/images/1920x1080.jpg"
    img = Image.open(src).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(18))
    return Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.62)


def rounded(img, r):
    m = Image.new("L", (img.width * 3, img.height * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 3, fill=255)
    img = img.convert("RGBA")
    img.putalpha(m.resize(img.size, Image.LANCZOS))
    return img


def slide(shot, caption, lang, bg):
    canvas = bg.copy().convert("RGBA")
    pic = Image.open(shot).convert("RGB")
    w = 1500
    h = round(pic.height * w / pic.width)
    if h > 860:
        h, w = 860, round(pic.width * 860 / pic.height)
    pic = rounded(pic.resize((w, h), Image.LANCZOS), 18)
    x, y = (W - w) // 2, 60
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x - 6, y + 10, x + w + 6, y + h + 22), 24, fill=(0, 0, 0, 170))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((x - 3, y - 3, x + w + 3, y + h + 3), 21, outline=GOLD + (200,), width=3)
    canvas.alpha_composite(pic, (x, y))
    canvas.alpha_composite(frame)
    d = ImageDraw.Draw(canvas)
    text(d, (W // 2, y + h + 82), caption, font(52), GOLD_HI, lang)
    return canvas.convert("RGB")


def intro():
    """The release's wallpaper, as it is (it carries the name and version)."""
    return Image.open(WALL / "GNUTUX-Sale/contents/images/1920x1080.jpg").convert("RGB").resize((W, H))


def tagline(lang, bg):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    text(d, (W // 2, 440), INTRO_SUB[lang][0], font(84), GOLD_HI, lang)
    text(d, (W // 2, 580), INTRO_SUB[lang][1], font(56, False), INK, "en")
    return img


def outro(lang, bg):
    img = bg.copy()
    cx, cy, r = 514, 462, 390  # the disc in the logo picture (tools/make-wallpapers.py)
    logo = Image.open(ROOT / "branding/gnutux-os.jpeg").convert("RGB").crop((cx - r, cy - r, cx + r, cy + r))
    logo = logo.resize((280, 280), Image.LANCZOS)
    m = Image.new("L", (280, 280), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 279, 279), fill=255)
    img.paste(logo, ((W - 280) // 2, 120), m)
    d = ImageDraw.Draw(img)
    text(d, (W // 2, 480), "GNUTUX OS", font(86), GOLD_HI, "en")
    text(d, (W // 2, 575), RELEASE[lang], font(62), GOLD_HI, lang)
    for i, line in enumerate(END_TEXT[lang]):
        text(d, (W // 2, 700 + i * 80), line, font(50 if i < 2 else 46, i < 2), INK if i < 2 else GOLD, lang)
    return img


def find(shots, key):
    """The picture whose name ends in -<key>.png (bios pictures first)."""
    pat = re.compile(r"^(install|desktop|boot)-(\d+-)?" + re.escape(key) + r"\.png$")
    for p in sorted(shots.rglob("*.png"), key=lambda p: ("uefi" in str(p), str(p))):
        if pat.match(p.name):
            return p
    return None


def encode(frames, clip, out):
    """frames: list of PNG paths, each shown SLIDE seconds with a slow zoom and
    cross-fades between them; clip: an mp4 placed before the last frame."""
    inputs, parts = [], []
    n = len(frames)
    for i, f in enumerate(frames):
        dur = SLIDE + (1.2 if i in (0, n - 1) else 0)
        inputs += ["-i", str(f)]  # one frame: zoompan makes the d frames of the slide from it
        frames_n = int(dur * FPS)
        parts.append(f"[{i}:v]scale=2304:1296,zoompan=z='min(1+0.0006*on,1.05)':x='iw/2-(iw/zoom/2)':"
                     f"y='ih/2-(ih/zoom/2)':d={frames_n}:s={W}x{H}:fps={FPS},format=yuv420p,setsar=1[v{i}]")
    durs = [SLIDE + (1.2 if i in (0, n - 1) else 0) for i in range(n)]
    labels = [f"v{i}" for i in range(n)]
    if clip:
        inputs += ["-i", str(clip)]
        ci = n
        parts.append(f"[{ci}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,"
                     f"fps={FPS},format=yuv420p,setsar=1,trim=start={CLIP_START}:duration={CLIP_LEN},setpts=PTS-STARTPTS[vc]")
        labels.insert(n - 1, "vc")
        durs.insert(n - 1, float(CLIP_LEN))
    cur, t = labels[0], durs[0]
    for j, lab in enumerate(labels[1:], 1):
        off = t - FADE
        parts.append(f"[{cur}][{lab}]xfade=transition=fade:duration={FADE}:offset={off:.2f}[x{j}]")
        cur, t = f"x{j}", off + durs[j]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(parts), "-map", f"[{cur}]",
           "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)


def main():
    args = sys.argv[1:]
    clip = None
    if "--clip" in args:
        i = args.index("--clip")
        clip = Path(args[i + 1])
        del args[i:i + 2]
        if not clip.exists():
            clip = None
    shots, out = Path(args[0]), Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "slides").mkdir(exist_ok=True)
    story = [(k, ar, en, find(shots, k)) for k, ar, en in STORY]
    missing = [k for k, *_r, p in story if not p]
    if missing:
        print("pictures not found (left out):", ", ".join(missing))
    story = [s for s in story if s[3]]
    if len(story) < 6:
        sys.exit("too few pictures for a video")
    for k, _ar, _en, p in story:  # the website's slides: the pictures as they are, 1280x800 JPEG
        Image.open(p).convert("RGB").resize((1280, 800), Image.LANCZOS).save(out / "slides" / f"{k}.jpg", quality=86, optimize=True)
    bg = background()
    for lang in ("ar", "en"):
        tmp = Path(tempfile.mkdtemp())
        frames = [tmp / "000.png", tmp / "001a.png"]
        intro().save(frames[0])
        tagline(lang, bg).save(frames[1])
        for i, (k, ar, en, p) in enumerate(story, 1):
            f = tmp / f"{i:03d}.png"
            slide(p, ar if lang == "ar" else en, lang, bg).save(f)
            frames.append(f)
        f = tmp / "999.png"
        outro(lang, bg).save(f)
        frames.append(f)
        dest = out / f"gnutux-os-promo-{lang}.mp4"
        encode(frames, clip, dest)
        shutil.rmtree(tmp)
        print(dest, f"{dest.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
