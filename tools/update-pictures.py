#!/usr/bin/env python3
"""GNUTUX OS: the website's slides and the wiki's pictures from a new install test.

    python3 tools/update-pictures.py TEST_DIR

TEST_DIR holds the artifacts of a test-install run (bios/shots/*.png,
uefi/shots/*.png). Every picture of docs/assets/wiki/ that has a match below is
replaced by the new one (1280x800 JPEG), so tools/slides.py and the wiki pages
show the newest release. Pictures without a match stay as they are.
"""
from pathlib import Path
import re
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/assets/wiki"
# docs/assets/wiki/<name>.jpg <- (firmware or "", the test picture's name without its number)
MATCH = {
    "live-desktop": ("uefi", "install-desktop"),
    "install-1-welcome": ("bios", "install-installer-as-the-user-sees-it"),
    "install-2-language": ("bios", "install-language"),
    "install-3-date-time": ("bios", "install-date-time"),
    "install-4-method": ("bios", "install-method"),
    "install-5-storage": ("bios", "install-storage-configuration"),
    "install-6-account": ("bios", "install-accounts"),
    "install-7-review": ("bios", "install-review"),
    "install-8-done": ("bios", "install-installed"),
    "first-setup": ("bios", "boot-z-first-screen"),
    "layout-modern": ("bios", "desktop-modern"),
    "layout-modern-menu": ("bios", "desktop-modern-menu"),
    "layout-classic": ("bios", "desktop-classic"),
    "layout-twin": ("bios", "desktop-twin"),
    "layout-dock": ("bios", "desktop-dock"),
    "layout-dock-dashboard": ("bios", "desktop-dock-menu"),
    "layout-centered": ("bios", "desktop-centered"),
    "layout-unity": ("bios", "desktop-unity"),
    "layout-topbar": ("bios", "desktop-topbar"),
    "updater": ("bios", "desktop-updater"),
    "store": ("bios", "desktop-store"),
}


def find(test, fw, key):
    mode, _, rest = key.partition("-")
    pat = re.compile(rf"^{mode}-(\d+-)?{re.escape(rest)}\.png$")
    dirs = [test / fw] + [d for d in test.iterdir() if d.is_dir() and d.name != fw]
    for d in dirs:
        for p in sorted(d.rglob("*.png")):
            if pat.match(p.name):
                return p
    return None


def main():
    test = Path(sys.argv[1])
    done, missing = [], []
    for name, (fw, key) in MATCH.items():
        p = find(test, fw, key)
        if not p:
            missing.append(name)
            continue
        img = Image.open(p).convert("RGB")
        if img.size != (1280, 800):
            img = img.resize((1280, 800), Image.LANCZOS)
        img.save(OUT / f"{name}.jpg", quality=86, optimize=True, progressive=True)
        done.append(name)
    print("replaced:", len(done), " ".join(done))
    if missing:
        print("kept (no new picture):", " ".join(missing))


if __name__ == "__main__":
    main()
