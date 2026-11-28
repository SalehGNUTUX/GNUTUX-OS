#!/usr/bin/env python3
"""GNUTUX OS — generate the Plymouth boot splash (black / gold glass).

Run from the repository root:  python3 tools/make-plymouth-theme.py
Output: files/system/usr/share/plymouth/themes/gnutux/
Uses Plymouth's "two-step" plugin (the one behind Fedora's Spinner theme), so
LUKS password prompts, update progress and HiDPI keep working.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math, shutil

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "branding" / "gnutux-os.jpeg"
OUT = ROOT / "files/system/usr/share/plymouth/themes/gnutux"
GOLD = (217, 170, 42)
GOLD_HI = (238, 210, 41)
CX, CY, R = 514, 462, 390          # gold disc in the source logo
SS = 4                             # supersampling factor
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FRAMES = 30

PLYMOUTH = """[Plymouth Theme]
Name=GNUTUX OS
Description=GNUTUX OS boot splash: black and gold glass
ModuleName=two-step

[two-step]
Font=Noto Sans 12
TitleFont=Noto Sans Light 28
ImageDir=/usr/share/plymouth/themes/gnutux
DialogHorizontalAlignment=.5
DialogVerticalAlignment=.75
TitleHorizontalAlignment=.5
TitleVerticalAlignment=.70
HorizontalAlignment=.5
VerticalAlignment=.75
WatermarkHorizontalAlignment=.5
WatermarkVerticalAlignment=.40
Transition=none
TransitionDuration=0.0
BackgroundStartColor=0x000000
BackgroundEndColor=0x100c04
ProgressBarBackgroundColor=0x2a251a
ProgressBarForegroundColor=0xd9aa2a
MessageBelowAnimation=true

[boot-up]
UseEndAnimation=false
UseFirmwareBackground=false

[shutdown]
UseEndAnimation=false
UseFirmwareBackground=false

[reboot]
UseEndAnimation=false
UseFirmwareBackground=false

[updates]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Installing Updates...
SubTitle=Do not turn off your computer

[system-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading System...
SubTitle=Do not turn off your computer

[firmware-upgrade]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Upgrading Firmware...
SubTitle=Do not turn off your computer

[system-reset]
SuppressMessages=true
ProgressBarShowPercentComplete=true
UseProgressBar=true
Title=Resetting System...
SubTitle=Do not turn off your computer
"""


def disc(size):
    src = Image.open(SRC).convert("RGBA")
    w, h = src.size
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).ellipse(((CX - R) * SS, (CY - R) * SS, (CX + R) * SS, (CY + R) * SS), fill=255)
    src.putalpha(m.resize((w, h), Image.LANCZOS))
    return src.crop((CX - R, CY - R, CX + R, CY + R)).resize((size, size), Image.LANCZOS)


def watermark():
    """Logo disc with a gold halo, thin glass ring and the name underneath."""
    W, H = 640, 600
    d = 210
    cx, cy = W // 2, 270
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # halo
    halo = Image.new("L", (W, H), 0)
    ImageDraw.Draw(halo).ellipse((cx - d // 2 - 30, cy - d // 2 - 30, cx + d // 2 + 30, cy + d // 2 + 30), fill=150)
    halo = halo.filter(ImageFilter.GaussianBlur(40))
    glow = Image.new("RGBA", (W, H), GOLD + (0,))
    glow.putalpha(halo)
    img.alpha_composite(glow)
    # glass ring around the disc
    ring = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rr = d // 2 + 14
    rd.ellipse(((cx - rr) * SS, (cy - rr) * SS, (cx + rr) * SS, (cy + rr) * SS), outline=GOLD + (120,), width=2 * SS)
    rd.arc(((cx - rr) * SS, (cy - rr) * SS, (cx + rr) * SS, (cy + rr) * SS), 200, 320, fill=(255, 240, 200, 150), width=2 * SS)
    img.alpha_composite(ring.resize((W, H), Image.LANCZOS))
    img.alpha_composite(disc(d), (cx - d // 2, cy - d // 2))
    # name
    font = ImageFont.truetype(FONT_BOLD, 40)
    text = "GNUTUX OS"
    td = ImageDraw.Draw(img)
    tw = td.textlength(text, font=font)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text(((W - tw) / 2, 420), text, font=font, fill=GOLD + (140,))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)))
    # vertical gold gradient on the letters
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text(((W - tw) / 2, 420), text, font=font, fill=255)
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = min(1, max(0, (y - 425) / 45))
        c = tuple(int(GOLD_HI[i] * (1 - t) + (176, 122, 26)[i] * t) for i in range(3))
        gd.line((0, y, W, y), fill=c + (255,))
    grad.putalpha(mask)
    img.alpha_composite(grad)
    return img


def throbber(i, size=72):
    """Gold arc with a fading tail on a faint glass track."""
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad, w = 6 * SS, 5 * SS
    box = (pad, pad, s - pad, s - pad)
    d.ellipse(box, outline=(255, 236, 170, 38), width=w)
    head = i * 360 / FRAMES
    tail = 140
    steps = 40
    for k in range(steps):
        a0 = head - tail + k * tail / steps
        a1 = a0 + tail / steps + 1
        t = (k + 1) / steps
        c = tuple(int((120, 84, 20)[j] * (1 - t) + GOLD_HI[j] * t) for j in range(3))
        d.arc(box, a0 - 90, a1 - 90, fill=c + (int(255 * t ** 1.4),), width=w)
    # bright tip
    ang = math.radians(head - 90)
    r = (s - 2 * pad) / 2 - w / 2
    x, y = s / 2 + r * math.cos(ang), s / 2 + r * math.sin(ang)
    d.ellipse((x - w * 0.6, y - w * 0.6, x + w * 0.6, y + w * 0.6), fill=(255, 246, 210, 255))
    return img.resize((size, size), Image.LANCZOS)


def rounded(size, radius, fill, outline=None, width=1):
    im = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] * SS - 1, size[1] * SS - 1), radius * SS,
                                         fill=fill, outline=outline, width=width * SS)
    return im.resize(size, Image.LANCZOS)


def lock():
    s = 40 * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((7 * SS, 17 * SS, 33 * SS, 37 * SS), 4 * SS, fill=GOLD + (255,))
    d.arc((11 * SS, 4 * SS, 29 * SS, 26 * SS), 180, 360, fill=GOLD + (255,), width=3 * SS)
    d.line((11 * SS + SS, 15 * SS, 11 * SS + SS, 18 * SS), fill=GOLD + (255,), width=3 * SS)
    d.line((29 * SS - SS, 15 * SS, 29 * SS - SS, 18 * SS), fill=GOLD + (255,), width=3 * SS)
    d.ellipse((17 * SS, 23 * SS, 23 * SS, 29 * SS), fill=(16, 12, 4, 255))
    return im.resize((40, 40), Image.LANCZOS)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "gnutux.plymouth").write_text(PLYMOUTH)
    watermark().save(OUT / "watermark.png", optimize=True)
    for i in range(FRAMES):
        throbber(i).save(OUT / f"throbber-{i + 1:04d}.png", optimize=True)
    rounded((320, 44), 12, (20, 17, 10, 225), outline=GOLD + (200,), width=2).save(OUT / "entry.png", optimize=True)
    b = Image.new("RGBA", (12 * SS, 12 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(b).ellipse((SS, SS, 11 * SS, 11 * SS), fill=GOLD_HI + (255,))
    b.resize((12, 12), Image.LANCZOS).save(OUT / "bullet.png", optimize=True)
    lock().save(OUT / "lock.png", optimize=True)


if __name__ == "__main__":
    main()
