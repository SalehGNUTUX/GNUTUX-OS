#!/usr/bin/env python3
"""GNUTUX OS — generate the GRUB theme (black / gold glass) from the logo.

Run from the repository root:  python3 tools/make-grub-theme.py
Needs Pillow and grub-mkfont (or grub2-mkfont) plus Noto Sans TTF files.
Output: files/system/usr/share/gnutux/grub-theme/gnutux/ — copied to
/boot/grub2/themes/gnutux at boot by gnutux-grub-theme.service.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import hashlib, shutil, subprocess

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "branding" / "gnutux-os.jpeg"
OUT = ROOT / "files/system/usr/share/gnutux/grub-theme/gnutux"
W, H = 1920, 1080
GOLD = (217, 170, 42)
GOLD_HI = (238, 210, 41)
CX, CY, R = 514, 462, 390          # gold disc in the source logo
PANEL = (0.30, 0.36, 0.40, 0.32)   # glass panel: left, top, width, height (fractions)
FONT_DIRS = ["/usr/share/fonts/truetype/noto", "/usr/share/fonts/google-noto"]


def dither(img, sigma=3.0):
    """Break up 8-bit banding in dark gold gradients with faint noise."""
    from PIL import ImageChops
    rgb = img.convert("RGB")
    noise = Image.effect_noise(rgb.size, sigma).convert("RGB")
    return ImageChops.add(rgb, noise, 1.0, -128)


def rounded(size, radius, fill, outline=None, width=1):
    s = 4
    im = Image.new("RGBA", (size[0] * s, size[1] * s), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] * s - 1, size[1] * s - 1), radius * s,
                                         fill=fill, outline=outline, width=width * s)
    return im.resize(size, Image.LANCZOS)


def background():
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # soft gold glow behind the panel and a fainter one at the top
    glow = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(glow)
    d.ellipse((W * 0.22, H * 0.28, W * 0.78, H * 0.80), fill=70)
    d.ellipse((W * 0.40, H * 0.02, W * 0.60, H * 0.32), fill=40)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    bg = Image.composite(Image.new("RGBA", (W, H), GOLD + (255,)), bg, glow)
    # thin diagonal light streaks for a glass feel
    streaks = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(streaks)
    for x0, w, a in ((W * 0.08, 140, 14), (W * 0.62, 90, 10), (W * 0.80, 220, 8)):
        sd.polygon([(x0, 0), (x0 + w, 0), (x0 + w - H * 0.6, H), (x0 - H * 0.6, H)], fill=a)
    streaks = streaks.filter(ImageFilter.GaussianBlur(30))
    bg = Image.composite(Image.new("RGBA", (W, H), (255, 236, 170, 255)), bg, streaks)
    # glass panel: dark translucent body, gold hairline, light top edge
    l, t, pw, ph = (int(PANEL[0] * W), int(PANEL[1] * H), int(PANEL[2] * W), int(PANEL[3] * H))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.alpha_composite(rounded((pw, ph), 28, (0, 0, 0, 170)), (l + 6, t + 14))
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))
    body = rounded((pw, ph), 28, (14, 13, 10, 165), outline=GOLD + (150,), width=2)
    sheen = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    grad = Image.linear_gradient("L").resize((pw, ph)).point(lambda v: max(0, 60 - v))
    sheen.putalpha(grad)
    sheen = Image.composite(Image.new("RGBA", (pw, ph), (255, 240, 200, 255)), Image.new("RGBA", (pw, ph), (0, 0, 0, 0)), grad)
    mask = rounded((pw, ph), 28, (255, 255, 255, 255)).getchannel("A")
    sheen.putalpha(Image.composite(grad, Image.new("L", (pw, ph), 0), mask))
    body.alpha_composite(sheen)
    bg.alpha_composite(body, (l, t))
    return dither(bg)


def logo(size):
    src = Image.open(SRC).convert("RGBA")
    w, h = src.size
    s = 4
    m = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(m).ellipse(((CX - R) * s, (CY - R) * s, (CX + R) * s, (CY + R) * s), fill=255)
    src.putalpha(m.resize((w, h), Image.LANCZOS))
    disc = src.crop((CX - R, CY - R, CX + R, CY + R)).resize((size, size), Image.LANCZOS)
    pad = size // 5
    out = Image.new("RGBA", (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
    halo = Image.new("L", out.size, 0)
    ImageDraw.Draw(halo).ellipse((pad - 6, pad - 6, pad + size + 6, pad + size + 6), fill=120)
    halo = halo.filter(ImageFilter.GaussianBlur(pad // 2))
    out = Image.composite(Image.new("RGBA", out.size, GOLD + (255,)), out, halo)
    out.putalpha(halo)
    out.alpha_composite(disc, (pad, pad))
    return out


def nine_slice(img, prefix, r):
    w, h = img.size
    parts = {"nw": (0, 0, r, r), "n": (r, 0, w - r, r), "ne": (w - r, 0, w, r),
             "w": (0, r, r, h - r), "c": (r, r, w - r, h - r), "e": (w - r, r, w, h - r),
             "sw": (0, h - r, r, h), "s": (r, h - r, w - r, h), "se": (w - r, h - r, w, h)}
    for k, box in parts.items():
        img.crop(box).save(OUT / f"{prefix}_{k}.png", optimize=True)


def selection():
    w, h, r = 120, 44, 12
    img = rounded((w, h), r, GOLD + (70,), outline=GOLD_HI + (230,), width=2)
    top = Image.linear_gradient("L").resize((w, h)).point(lambda v: max(0, 70 - v))
    shine = Image.new("RGBA", (w, h), (255, 245, 210, 0))
    shine.putalpha(Image.composite(top, Image.new("L", (w, h), 0), img.getchannel("A")))
    img.alpha_composite(shine)
    nine_slice(img, "select", r)


def fonts():
    mk = shutil.which("grub2-mkfont") or shutil.which("grub-mkfont")
    if not mk:
        raise SystemExit("grub-mkfont not found")
    def find(name):
        for d in FONT_DIRS:
            for p in Path(d).rglob(name):
                return p
        raise SystemExit(f"{name} not found")
    reg, bold = find("NotoSans-Regular.ttf"), find("NotoSans-Bold.ttf")
    for ttf, size in ((reg, 16), (reg, 20), (bold, 20), (bold, 34)):
        style = "bold" if ttf == bold else "regular"
        subprocess.run([mk, "-n", "GNUTUX", "-s", str(size), "-r", "0x20-0x7E,0xA0-0xFF,0x2190-0x21FF,0x2022-0x2022",
                        "-o", str(OUT / f"gnutux-{style}-{size}.pf2"), str(ttf)], check=True)


THEME = """# GNUTUX OS — GRUB theme (black / gold glass). Generated by tools/make-grub-theme.py
title-text: ""
desktop-image: "background.png"
desktop-image-scale-method: "stretch"
desktop-color: "#000000"
terminal-font: "GNUTUX Regular 16"
terminal-box: "terminal_box_*.png"
terminal-left: "10%"
terminal-top: "10%"
terminal-width: "80%"
terminal-height: "80%"
terminal-border: "0"

+ image {
    left = 50%-90
    top = 7%
    width = 180
    height = 180
    file = "logo.png"
}

+ label {
    left = 0
    top = 7%+190
    width = 100%
    height = 44
    align = "center"
    text = "GNUTUX OS"
    font = "GNUTUX Bold 34"
    color = "#EED229"
}

+ boot_menu {
    left = 32%
    top = 38%
    width = 36%
    height = 28%
    item_font = "GNUTUX Regular 20"
    selected_item_font = "GNUTUX Bold 20"
    item_color = "#D8D2C2"
    selected_item_color = "#FFF4D0"
    item_height = 44
    item_padding = 16
    item_spacing = 10
    icon_width = 0
    icon_height = 0
    item_icon_space = 0
    selected_item_pixmap_style = "select_*.png"
    scrollbar = false
}

+ progress_bar {
    id = "__timeout__"
    left = 38%
    top = 74%
    width = 24%
    height = 4
    show_text = false
    fg_color = "#D9AA2A"
    bg_color = "#2A251A"
    border_color = "#2A251A"
}

+ label {
    id = "__timeout__"
    left = 0
    top = 74%+14
    width = 100%
    height = 24
    align = "center"
    font = "GNUTUX Regular 16"
    color = "#A39C8A"
    text = "@TIMEOUT_NOTIFICATION_MIDDLE@"
}

+ label {
    left = 0
    top = 94%
    width = 100%
    height = 24
    align = "center"
    font = "GNUTUX Regular 16"
    color = "#6F6857"
    text = "Enter: boot    E: edit    C: command line"
}
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    background().save(OUT / "background.png", optimize=True)
    logo(180).resize((180, 180), Image.LANCZOS).save(OUT / "logo.png", optimize=True)
    selection()
    term = rounded((48, 48), 12, (10, 9, 7, 235), outline=GOLD + (160,), width=2)
    nine_slice(term, "terminal_box", 12)
    fonts()
    (OUT / "theme.txt").write_text(THEME)
    h = hashlib.sha256()
    for p in sorted(OUT.iterdir()):
        h.update(p.name.encode()); h.update(p.read_bytes())
    (OUT / "VERSION").write_text(h.hexdigest()[:16] + "\n")


if __name__ == "__main__":
    main()
