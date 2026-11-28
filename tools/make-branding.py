#!/usr/bin/env python3
"""GNUTUX OS — generate branding assets from branding/gnutux-os.jpeg.

Run from the repository root:  python3 tools/make-branding.py
Outputs go to files/system (copied into the image). Re-run after replacing the
source logo (a larger or SVG-rendered PNG gives sharper results).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import json

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "branding" / "gnutux-os.jpeg"
SYS = ROOT / "files" / "system"
BLACK = (0, 0, 0, 255)
GOLD = (217, 170, 42)
GOLD_HI = (238, 210, 41)
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

# Gold disc inside the 1024x1024 source (measured), above the "GNUTUX-OS" text.
CX, CY, R = 514, 462, 390


def out(rel):
    p = SYS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def dither(img, sigma=3.0):
    """Break up 8-bit banding in dark gold gradients with faint noise."""
    from PIL import ImageChops
    rgb = img.convert("RGB")
    noise = Image.effect_noise(rgb.size, sigma).convert("RGB")
    return ImageChops.add(rgb, noise, 1.0, -128)


def disc_icon(src):
    s = 4
    w, h = src.size
    mask = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(mask).ellipse(((CX - R) * s, (CY - R) * s, (CX + R) * s, (CY + R) * s), fill=255)
    img = src.copy()
    img.putalpha(mask.resize((w, h), Image.LANCZOS))
    return img.crop((CX - R, CY - R, CX + R, CY + R))


def full_logo(src):
    """Whole logo with text, its near-black background made transparent."""
    img = src.copy()
    lum = img.convert("L").point(lambda v: 0 if v < 18 else (255 if v > 40 else (v - 18) * 255 // 22))
    img.putalpha(lum.filter(ImageFilter.GaussianBlur(0.6)))
    return img.crop((100, 70, 924, 990))


def wallpaper(logo, size):
    W, H = size
    bg = Image.new("RGBA", size, BLACK)
    glow = Image.new("L", size, 0)
    r = int(H * 0.42)
    ImageDraw.Draw(glow).ellipse((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r), fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(H // 8))
    bg = Image.composite(Image.new("RGBA", size, GOLD + (255,)), bg, glow)
    lh = min(int(H * 0.62), logo.height * 2)
    lw = logo.width * lh // logo.height
    l = logo.resize((lw, lh), Image.LANCZOS)
    bg.alpha_composite(l, ((W - lw) // 2, (H - lh) // 2))
    return dither(bg)


def login_background(icon, size, mark="corner"):
    """Gold glass background. mark="corner": logo and name top-left (login and
    lock screen: the greeter puts clock, avatar and password in the centre);
    "center": the logo in the middle; "none": no logo, no name."""
    W, H = size
    bg = Image.new("RGBA", size, BLACK)
    glow = Image.new("L", size, 0)
    d = ImageDraw.Draw(glow)
    d.ellipse((W * 0.28, H * 0.18, W * 0.72, H * 0.86), fill=70)
    d.ellipse((W * 0.75, H * 0.70, W * 1.15, H * 1.25), fill=45)
    glow = glow.filter(ImageFilter.GaussianBlur(H // 7))
    bg = Image.composite(Image.new("RGBA", size, GOLD + (255,)), bg, glow)
    streaks = Image.new("L", size, 0)
    sd = ImageDraw.Draw(streaks)
    for x0, w, a in ((W * 0.10, W * 0.07, 16), (W * 0.58, W * 0.045, 11), (W * 0.80, W * 0.11, 9)):
        sd.polygon([(x0, 0), (x0 + w, 0), (x0 + w - H * 0.6, H), (x0 - H * 0.6, H)], fill=a)
    streaks = streaks.filter(ImageFilter.GaussianBlur(max(8, H // 36)))
    bg = Image.composite(Image.new("RGBA", size, (255, 236, 170, 255)), bg, streaks)
    if mark == "corner":
        s = max(48, H // 14)
        m = max(24, H // 30)
        bg.alpha_composite(icon.resize((s, s), Image.LANCZOS), (m, m))
        font = ImageFont.truetype(FONT_BOLD, int(s * 0.42))
        ImageDraw.Draw(bg).text((m + s + s // 4, m + s // 2), "GNUTUX OS", font=font, fill=GOLD_HI + (255,), anchor="lm")
    elif mark == "center":
        s = min(W, H) * 30 // 100
        x, y = (W - s) // 2, int(H * 0.52) - s // 2
        halo = Image.new("L", size, 0)
        ImageDraw.Draw(halo).ellipse((x - s // 6, y - s // 6, x + s + s // 6, y + s + s // 6), fill=120)
        halo = halo.filter(ImageFilter.GaussianBlur(s // 5))
        bg = Image.composite(Image.new("RGBA", size, GOLD + (255,)), bg, halo)
        bg.alpha_composite(icon.resize((s, s), Image.LANCZOS), (x, y))
    return dither(bg)


def main():
    src = Image.open(SRC).convert("RGBA")
    icon = disc_icon(src)
    logo = full_logo(src)

    for n in (16, 22, 24, 32, 48, 64, 96, 128, 256, 512):
        icon.resize((n, n), Image.LANCZOS).save(out(f"usr/share/icons/hicolor/{n}x{n}/apps/gnutux-os.png"), optimize=True)
    icon.resize((256, 256), Image.LANCZOS).save(out("usr/share/pixmaps/gnutux-os.png"), optimize=True)
    logo.resize((logo.width // 2, logo.height // 2), Image.LANCZOS).save(out("usr/share/pixmaps/gnutux-os-logo.png"), optimize=True)

    # Plasma wallpaper package
    wp = "usr/share/wallpapers/GNUTUX"
    for size in ((3840, 2160), (2560, 1440), (1920, 1080), (1080, 1920)):
        wallpaper(logo, size).save(out(f"{wp}/contents/images/{size[0]}x{size[1]}.png"), optimize=True)
    wallpaper(logo, (800, 450)).save(out(f"{wp}/contents/screenshot.png"), optimize=True)
    meta = {"KPlugin": {"Id": "GNUTUX", "Name": "GNUTUX Gold", "Name[ar]": "GNUTUX الذهبي",
                        "Name[fr]": "GNUTUX Or", "License": "GPL-3.0",
                        "Authors": [{"Name": "SalehGNUTUX"}]}}
    out(f"{wp}/metadata.json").write_text(json.dumps(meta, indent=2) + "\n")

    # Login and lock screen background
    lp = "usr/share/wallpapers/GNUTUX-Login"
    for size in ((3840, 2160), (2560, 1440), (1920, 1080), (1080, 1920)):
        login_background(icon, size).save(out(f"{lp}/contents/images/{size[0]}x{size[1]}.png"), optimize=True)
    login_background(icon, (800, 450)).save(out(f"{lp}/contents/screenshot.png"), optimize=True)
    meta["KPlugin"].update({"Id": "GNUTUX-Login", "Name": "GNUTUX Login", "Name[ar]": "GNUTUX الدخول",
                            "Name[fr]": "GNUTUX Connexion"})
    out(f"{lp}/metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Same gold glass, as desktop wallpapers: logo in the centre, and plain
    for pid, mark, names in (
            ("GNUTUX-Glass-Logo", "center", ("GNUTUX Glass Logo", "GNUTUX زجاجي بالشعار", "GNUTUX Verre logo")),
            ("GNUTUX-Glass", "none", ("GNUTUX Glass", "GNUTUX زجاجي", "GNUTUX Verre"))):
        gp = f"usr/share/wallpapers/{pid}"
        for size in ((3840, 2160), (2560, 1440), (1920, 1080), (1080, 1920)):
            login_background(icon, size, mark).save(out(f"{gp}/contents/images/{size[0]}x{size[1]}.png"), optimize=True)
        login_background(icon, (800, 450), mark).save(out(f"{gp}/contents/screenshot.png"), optimize=True)
        meta["KPlugin"].update({"Id": pid, "Name": names[0], "Name[ar]": names[1], "Name[fr]": names[2]})
        out(f"{gp}/metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
