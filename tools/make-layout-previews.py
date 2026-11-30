#!/usr/bin/env python3
"""GNUTUX OS — preview images of the desktop layouts (files/system/usr/share/gnutux/layouts).

Run from the repository root:  python3 tools/make-layout-previews.py
Draws each layout schematically on the default wallpaper: panels in the gold
glass style, the GNUTUX menu button, app icons, global menu, tray and clock.
Output: files/system/usr/share/gnutux/layouts/<id>.png (shown by GNUTUX Welcome
and copied into each global theme as its preview at build time).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "files/system/usr/share/gnutux/layouts"
WALL = ROOT / "files/system/usr/share/wallpapers/GNUTUX-3D/contents/images/1920x1080.jpg"
ICON = ROOT / "files/system/usr/share/icons/hicolor/64x64/apps/gnutux-os.png"
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
W, H = 960, 540
S = 2  # supersampling
GOLD = (217, 170, 42)
APP_COLORS = [(61, 174, 233), (233, 84, 32), (39, 174, 96), (155, 89, 182), (241, 196, 15), (230, 126, 34)]

# Each panel: edge, thickness (px at 960x540), floating, length "fill"/"fit", align, widgets
# widgets: menu, dash, apps, tasks (labelled), appmenu, spacer, clock, tray, pager, desk
LAYOUTS = {
    "modern": [("bottom", 40, True, "fill", "left", ["menu", "apps", "spacer", "tray", "clock", "desk"])],
    "classic": [("bottom", 36, False, "fill", "left", ["menu", "tasks", "spacer", "tray", "clock", "desk"])],
    "twin": [("top", 26, False, "fill", "left", ["menu", "appmenu", "spacer", "tray", "clock"]),
             ("bottom", 34, False, "fill", "left", ["tasks", "spacer", "pager", "desk"])],
    "dock": [("top", 26, False, "fill", "left", ["menu", "appmenu", "spacer", "tray", "clock"]),
             ("bottom", 48, True, "fit", "center", ["apps"])],
    "centered": [("bottom", 40, True, "fill", "left", ["spacer", "menu", "apps", "spacer", "tray", "clock", "desk"])],
    "unity": [("top", 26, False, "fill", "left", ["appmenu", "spacer", "tray", "clock"]),
              ("left", 50, False, "fill", "left", ["menu", "apps"])],
    "topbar": [("top", 30, False, "fill", "left", ["dash", "appmenu", "spacer", "apps", "tray", "clock"])],
}


def s(v):
    return int(v * S)


def widget_size(kind, t, vertical):
    unit = t * 0.7
    return {"menu": unit, "dash": unit, "apps": unit * 5.6, "tasks": t * 9, "appmenu": t * 4.2,
            "clock": t * 1.9 if not vertical else unit, "tray": t * 2.0, "pager": t * 1.2,
            "desk": t * 0.45}.get(kind, 0)


def draw_widget(img, d, kind, x, y, t, vertical, icon, font):
    unit = t * 0.7
    cy = y + t / 2 if not vertical else y
    cx = x if not vertical else x + t / 2
    if kind in ("menu", "dash"):
        ic = icon.resize((s(unit), s(unit)), Image.LANCZOS)
        px, py = (x, y + (t - unit) / 2) if not vertical else (x + (t - unit) / 2, y)
        img.alpha_composite(ic, (s(px), s(py)))
    elif kind == "apps":
        n, gap = 5, unit * 0.15
        for i in range(n):
            if vertical:
                bx, by = x + (t - unit) / 2, y + i * (unit + gap)
            else:
                bx, by = x + i * (unit + gap), y + (t - unit) / 2
            d.rounded_rectangle((s(bx), s(by), s(bx + unit), s(by + unit)), s(unit * 0.25),
                                fill=APP_COLORS[i % len(APP_COLORS)] + (235,))
            if i < 3:  # running indicator
                if vertical:
                    d.ellipse((s(x + 1.5), s(by + unit / 2 - 1.5), s(x + 4.5), s(by + unit / 2 + 1.5)), fill=GOLD + (255,))
                else:
                    d.ellipse((s(bx + unit / 2 - 1.5), s(y + t - 4.5), s(bx + unit / 2 + 1.5), s(y + t - 1.5)), fill=GOLD + (255,))
    elif kind == "tasks":
        w = t * 2.9
        for i in range(3):
            bx = x + i * (w + 4)
            d.rounded_rectangle((s(bx), s(y + 5), s(bx + w), s(y + t - 5)), s(5),
                                fill=(217, 170, 42, 70 if i == 0 else 30), outline=GOLD + (120,), width=S)
            d.rounded_rectangle((s(bx + 6), s(cy - 5), s(bx + 16), s(cy + 5)), s(3), fill=APP_COLORS[i] + (255,))
            d.rounded_rectangle((s(bx + 22), s(cy - 2), s(bx + w - 10), s(cy + 2)), s(2), fill=(230, 225, 210, 180))
    elif kind == "appmenu":
        for i, w in enumerate((22, 30, 24, 28)):
            bx = x + sum((22, 30, 24, 28)[:i]) + i * 9
            d.rounded_rectangle((s(bx), s(cy - 2), s(bx + w), s(cy + 2)), s(2), fill=(235, 230, 215, 200))
    elif kind == "clock":
        if vertical:
            return
        d.text((s(x + widget_size("clock", t, False) / 2), s(cy)), "09:41", font=font, fill=(240, 236, 226, 255), anchor="mm")
    elif kind == "tray":
        for i in range(3):
            d.ellipse((s(x + i * 11), s(cy - 3), s(x + i * 11 + 6), s(cy + 3)), fill=(230, 225, 210, 200))
    elif kind == "pager":
        for i in range(2):
            d.rectangle((s(x + i * 9), s(cy - 5), s(x + i * 9 + 7), s(cy + 5)), outline=(230, 225, 210, 170), width=S)
    elif kind == "desk":
        d.rectangle((s(x), s(y + 6), s(x + 2), s(y + t - 6)), fill=(230, 225, 210, 120))


def draw_panel(img, spec, icon, font):
    edge, t, floating, length, align, widgets = spec
    vertical = edge in ("left", "right")
    margin = 7 if floating else 0
    pad = t * 0.25
    sizes = [widget_size(k, t, vertical) for k in widgets]
    spacers = widgets.count("spacer")
    span = (H if vertical else W) - 2 * margin
    content = sum(sizes) + pad * (len(widgets) + 1)
    if length == "fit":
        span_len = content
    else:
        span_len = span
    start = margin + ((span - span_len) / 2 if align == "center" else 0)
    top_offset = 26 if vertical else 0  # leave room for a top bar
    if vertical:
        box = (margin, start + top_offset, margin + t, start + span_len)
    elif edge == "top":
        box = (start, margin, start + span_len, margin + t)
    else:
        box = (start, H - margin - t, start + span_len, H - margin)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    radius = s(t * 0.35) if floating else 0
    ld.rounded_rectangle([s(v) for v in box], radius, fill=(12, 11, 8, 205),
                         outline=GOLD + (150,), width=S)
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    free = span_len - content
    spacer_len = free / spacers if spacers else 0
    pos = (box[1] if vertical else box[0]) + pad
    for k, sz in zip(widgets, sizes):
        if k == "spacer":
            pos += spacer_len + pad
            continue
        if vertical:
            draw_widget(img, d, k, box[0], pos, t, True, icon, font)
            pos += (sz if k != "apps" else 5 * (t * 0.7 * 1.15)) + pad
        else:
            draw_widget(img, d, k, pos, box[1], t, False, icon, font)
            pos += sz + pad


def window(img):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = s(300), s(130), s(700), s(390)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + s(6), y0 + s(10), x1 + s(6), y1 + s(10)), s(10), fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(10))))
    d.rounded_rectangle((x0, y0, x1, y1), s(10), fill=(22, 21, 19, 235), outline=GOLD + (110,), width=S)
    d.rounded_rectangle((x0, y0, x1, y0 + s(26)), s(10), fill=(30, 29, 26, 255))
    d.rectangle((x0, y0 + s(16), x1, y0 + s(26)), fill=(30, 29, 26, 255))
    for i, c in enumerate(((218, 68, 83), (217, 170, 42), (39, 174, 96))):
        d.ellipse((x1 - s(20 + i * 16), y0 + s(8), x1 - s(10 + i * 16), y0 + s(18)), fill=c + (255,))
    for i in range(5):
        d.rounded_rectangle((x0 + s(20), y0 + s(48 + i * 30), x0 + s(220 + (i % 3) * 50), y0 + s(56 + i * 30)),
                            s(3), fill=(200, 195, 180, 90))
    img.alpha_composite(layer)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wall = Image.open(WALL).convert("RGB").resize((W * S, H * S), Image.LANCZOS)
    wall = ImageEnhance.Brightness(wall).enhance(0.62).convert("RGBA")
    icon = Image.open(ICON).convert("RGBA")
    font = ImageFont.truetype(FONT, s(10))
    for lid, panels in LAYOUTS.items():
        img = wall.copy()
        window(img)
        for spec in panels:
            draw_panel(img, spec, icon, font)
        img.convert("RGB").resize((W, H), Image.LANCZOS).save(OUT / f"{lid}.png", optimize=True)
        print("preview", lid)


if __name__ == "__main__":
    main()
