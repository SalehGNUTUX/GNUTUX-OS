#!/usr/bin/env python3
"""GNUTUX OS — wallpaper collection (Plasma wallpaper packages).

Run from the repository root:  python3 tools/make-wallpapers.py
Output: files/system/usr/share/wallpapers/GNUTUX-*/
  (python3 tools/make-wallpapers.py photos: only the pictures of branding/)
  Every picture in branding/ (jpg, jpeg, png, webp), except the logo and the
  3D source below, becomes a wallpaper of its own (user rule 2026-12-27);
  .github/workflows/wallpapers.yml runs this when one is added. Names come
  from PHOTO_NAMES, else from the file name. A larger copy under the same
  name makes every size sharper.
  GNUTUX-Sale       the default of the Salé 26.12.27 release
  GNUTUX-3D         the default: branding/gnutux-3d.png (replace with a larger
                    render, ideally 3840x2160 or more, and re-run for 4K sharpness)
  GNUTUX-Arabesque  gold eight-point star pattern (Islamic geometric art)
  GNUTUX-Waves      flowing gold lines with a glass glow
  GNUTUX-Minimal    dark with a small logo in the corner
The logo-centred "GNUTUX" and the login background come from make-branding.py.
Generated designs are drawn at 3840x2160, so they stay sharp on 4K screens.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import json, math, random, re, sys

ROOT = Path(__file__).resolve().parent.parent
WP = ROOT / "files/system/usr/share/wallpapers"
W, H = 3840, 2160
GOLD = (217, 170, 42)
GOLD_HI = (238, 210, 41)
CX, CY, R = 514, 462, 390


def dither(img, sigma=3.0):
    """Break up 8-bit banding in dark gold gradients with faint noise."""
    from PIL import ImageChops
    rgb = img.convert("RGB")
    noise = Image.effect_noise(rgb.size, sigma).convert("RGB")
    return ImageChops.add(rgb, noise, 1.0, -128)


def package(pid, names, images, screenshot):
    d = WP / pid
    (d / "contents/images").mkdir(parents=True, exist_ok=True)
    for f in (d / "contents/images").glob("*"):
        f.unlink()
    for img in images:
        ext = "jpg" if img.mode == "RGB" and pid in PHOTOS else "png"
        path = d / f"contents/images/{img.width}x{img.height}.{ext}"
        if ext == "jpg":
            img.save(path, quality=92, optimize=True, progressive=True)
        else:
            img.save(path, optimize=True)
    shot = screenshot.convert("RGB").resize((800, 450), Image.LANCZOS)
    shot.save(d / "contents/screenshot.png", optimize=True)
    SITE_WALLS.mkdir(parents=True, exist_ok=True)
    shot.save(SITE_WALLS / f"{pid}.jpg", quality=85, optimize=True)
    kp = {"Id": pid, "Name": names["en"], "License": "CC-BY-SA-4.0", "Authors": [{"Name": "SalehGNUTUX"}]}
    kp["Name[ar]"] = names["ar"]
    kp["Name[fr]"] = names["fr"]
    (d / "metadata.json").write_text(json.dumps({"KPlugin": kp}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def glow_layer(size, draw_fn, blur, color, strength=1.0, scale=4):
    """Draw a mask at 1/scale size, blur it, upscale: cheap wide glows."""
    small = Image.new("L", (size[0] // scale, size[1] // scale), 0)
    draw_fn(ImageDraw.Draw(small), 1 / scale)
    small = small.filter(ImageFilter.GaussianBlur(blur / scale))
    mask = small.resize(size, Image.BICUBIC).point(lambda v: min(255, int(v * strength)))
    layer = Image.new("RGBA", size, color + (0,))
    layer.putalpha(mask)
    return layer


def base_black(size, glows=((0.5, 0.45, 0.45, 60),)):
    img = Image.new("RGBA", size, (0, 0, 0, 255))
    for gx, gy, gr, a in glows:
        def fn(d, s, gx=gx, gy=gy, gr=gr, a=a):
            w, h = size[0] * s, size[1] * s
            d.ellipse((w * gx - h * gr, h * gy - h * gr, w * gx + h * gr, h * gy + h * gr), fill=a)
        img.alpha_composite(glow_layer(size, fn, size[1] * 0.25, GOLD))
    return img


def disc_logo(size):
    src = Image.open(ROOT / "branding/gnutux-os.jpeg").convert("RGBA")
    m = Image.new("L", (src.width * 4, src.height * 4), 0)
    ImageDraw.Draw(m).ellipse(((CX - R) * 4, (CY - R) * 4, (CX + R) * 4, (CY + R) * 4), fill=255)
    src.putalpha(m.resize(src.size, Image.LANCZOS))
    return src.crop((CX - R, CY - R, CX + R, CY + R)).resize((size, size), Image.LANCZOS)


SITE_WALLS = ROOT / "docs/assets/wallpapers"   # 800x450 previews for the website
BRANDING = ROOT / "branding"
NOT_WALLPAPERS = {"gnutux-os.jpeg", "gnutux-3d.png", "gnutux-3d-hd.jpg"}  # the logo; GNUTUX-3D's source
# file -> (package id, names); other pictures get both from their file name
PHOTO_NAMES = {
    "GNUTUX-OS-SALÉ-26.12.27.jpeg": ("GNUTUX-Sale", {"ar": "سلا 26.12.27", "en": "Salé 26.12.27", "fr": "Salé 26.12.27"}),
    "GNUTUX-OS-SALÉ-26.12.27-FULL-BG.jpeg": ("GNUTUX-Sale-City",
        {"ar": "سلا 26.12.27: المدينة", "en": "Salé 26.12.27: the city", "fr": "Salé 26.12.27 : la ville"}),
}
PHOTOS = {"GNUTUX-3D"}  # pictures, saved as JPEG (the photos() packages are added)


def photo_id(path):
    """Package id and names of a picture of branding/."""
    if path.name in PHOTO_NAMES:
        return PHOTO_NAMES[path.name]
    import unicodedata
    stem = unicodedata.normalize("NFKD", path.stem).encode("ascii", "ignore").decode()
    stem = re.sub(r"[^A-Za-z0-9.]+", "-", stem).strip("-")
    stem = re.sub(r"^(GNUTUX(-OS)?-)", "", stem, flags=re.I) or "Picture"
    name = path.stem.replace("_", " ").replace("-", " ").strip()
    return "GNUTUX-" + stem, {"ar": name, "en": name, "fr": name}


# ---- 0. The user's pictures in branding/ -----------------------------------------
def photos():
    from PIL import ImageFilter as F
    done = []
    for path in sorted(BRANDING.iterdir()):
        if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or path.name in NOT_WALLPAPERS:
            continue
        pid, names = photo_id(path)
        PHOTOS.add(pid)
        src = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        print(pid, "source:", path.name, src.size)
        out = []
        # 16:9 sizes up to twice the picture's width; larger than the picture
        # they are upscaled with Lanczos and a light unsharp mask, which keeps
        # text and edges crisp.
        for w, h in ((3840, 2160), (2560, 1440), (1920, 1080), (1366, 768)):
            if w > 2 * src.width and w != 1920:
                continue
            img = ImageOps.fit(src, (w, h), Image.LANCZOS)
            if w > src.width:
                img = img.filter(F.UnsharpMask(radius=2, percent=60, threshold=2))
            out.append(img)
        full = next(i for i in out if i.width == 1920)
        package(pid, names, out, full)
        done.append(pid)
    return done


# ---- 1. GNUTUX 3D ------------------------------------------------------------------
def gnutux_3d():
    # Prefer an AI-upscaled copy when present (branding/gnutux-3d-hd.jpg, see README note)
    hd = ROOT / "branding/gnutux-3d-hd.jpg"
    src = Image.open(hd if hd.exists() else ROOT / "branding/gnutux-3d.png").convert("RGB")
    print("GNUTUX-3D source:", src.size)
    out = []
    for w, h in ((3840, 2160), (2560, 1440), (1920, 1080), (1536, 1024), (1080, 1920)):
        out.append(ImageOps.fit(src, (w, h), Image.LANCZOS, centering=(0.5, 0.45)))
    package("GNUTUX-3D", {"ar": "GNUTUX ثلاثي الأبعاد", "en": "GNUTUX 3D", "fr": "GNUTUX 3D"}, out, out[2])


# ---- 2. Arabesque: eight-point stars ----------------------------------------------
def star_points(cx, cy, r, inner=0.414):
    pts = []
    for k in range(16):
        rad = r if k % 2 == 0 else r * inner * 1.85
        a = math.pi / 8 * k - math.pi / 2
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def arabesque():
    img = base_black((W, H), ((0.5, 0.5, 0.55, 55), (0.12, 0.9, 0.35, 30)))
    lines = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lines)
    cell = 300
    for gy in range(-1, H // cell + 2):
        for gx in range(-1, W // cell + 2):
            cx, cy = gx * cell + (cell // 2 if gy % 2 else 0), gy * cell
            # fade toward the centre so the desktop stays calm where windows sit
            dx, dy = (cx - W / 2) / (W / 2), (cy - H / 2) / (H / 2)
            k = min(1.0, math.hypot(dx, dy) ** 1.4)
            a = int(40 + 175 * k)
            d.polygon(star_points(cx, cy, cell * 0.46), outline=a, width=3)
            d.polygon(star_points(cx, cy, cell * 0.22), outline=int(a * 0.8), width=2)
            d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=a)
    glow = Image.new("RGBA", (W, H), GOLD + (0,))
    glow.putalpha(lines.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC))
    img.alpha_composite(glow)
    gold = Image.new("RGBA", (W, H), GOLD_HI + (0,))
    gold.putalpha(lines)
    img.alpha_composite(gold)
    img = dither(img)
    package("GNUTUX-Arabesque", {"ar": "GNUTUX أرابيسك", "en": "GNUTUX Arabesque", "fr": "GNUTUX Arabesque"},
            [img, img.resize((1920, 1080), Image.LANCZOS)], img)


# ---- 3. Waves: flowing gold lines ---------------------------------------------------
def waves():
    rnd = random.Random(26)
    img = base_black((W, H), ((0.7, 0.6, 0.5, 50),))
    lines = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lines)
    for i in range(34):
        amp = H * (0.06 + 0.10 * rnd.random())
        freq = 1.2 + 0.8 * rnd.random()
        phase = rnd.random() * math.tau
        base_y = H * (0.42 + 0.28 * (i / 34)) + rnd.uniform(-40, 40)
        pts = [(x, base_y + amp * math.sin(freq * math.tau * x / W + phase) +
                amp * 0.35 * math.sin(2.7 * math.tau * x / W + phase * 1.7)) for x in range(-20, W + 21, 12)]
        d.line(pts, fill=int(60 + 170 * (1 - abs(i - 17) / 17)), width=2 if i % 5 else 4, joint="curve")
    glow = Image.new("RGBA", (W, H), GOLD + (0,))
    glow.putalpha(lines.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BICUBIC)
                  .point(lambda v: min(255, v * 2)))
    img.alpha_composite(glow)
    gold = Image.new("RGBA", (W, H), GOLD_HI + (0,))
    gold.putalpha(lines)
    img.alpha_composite(gold)
    img = dither(img)
    package("GNUTUX-Waves", {"ar": "GNUTUX أمواج", "en": "GNUTUX Waves", "fr": "GNUTUX Vagues"},
            [img, img.resize((1920, 1080), Image.LANCZOS)], img)


# ---- 4. Minimal: dark, small logo in the corner ---------------------------------------
def minimal():
    img = base_black((W, H), ((0.85, 0.82, 0.35, 70), (0.2, 0.1, 0.4, 18)))
    s = 260
    logo = disc_logo(s)
    x, y = W - s - 180, H - s - 220
    halo = glow_layer((W, H), lambda d, k: d.ellipse(((x - 40) * k, (y - 40) * k, (x + s + 40) * k, (y + s + 40) * k), fill=150),
                      120, GOLD)
    img.alpha_composite(halo)
    img.alpha_composite(logo, (x, y))
    img = dither(img)
    package("GNUTUX-Minimal", {"ar": "GNUTUX بسيط", "en": "GNUTUX Minimal", "fr": "GNUTUX Minimal"},
            [img, img.resize((1920, 1080), Image.LANCZOS)], img)


if __name__ == "__main__":
    ALL = {"photos": photos, "GNUTUX-3D": gnutux_3d, "GNUTUX-Arabesque": arabesque,
           "GNUTUX-Waves": waves, "GNUTUX-Minimal": minimal}
    for pid in (sys.argv[1:] or ALL):
        ALL[pid]()
