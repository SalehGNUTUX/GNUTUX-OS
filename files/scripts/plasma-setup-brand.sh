#!/usr/bin/env bash
# GNUTUX OS — first-time setup (KDE Plasma Setup, the wizard that creates the
# first user when the system has none) in the GNUTUX identity:
#  1. "Welcome to GNUTUX OS" instead of "Welcome to Plasma Desktop": the title is
#     a fixed string in the program, so its translations are changed (every
#     language, plus British English, which the setup session uses in place of
#     American English: see /usr/lib/tmpfiles.d/gnutux-plasma-setup.conf).
#  2. The GNUTUX background: the wizard and the setup session's desktop use
#     Plasma's "Next" wallpaper; a GNUTUX one is found first
#     (/usr/share/gnutux/plasma-setup, put in front of XDG_DATA_DIRS by the same
#     tmpfiles file), and Next's own pictures become the GNUTUX ones.
#  3. The GNUTUX logo on the last page instead of KDE's mascot.
set -euo pipefail

if ! rpm -q plasma-setup >/dev/null 2>&1; then
    echo "==> plasma-setup is not installed; nothing to brand"; exit 0
fi

# --- 1. title -------------------------------------------------------------------
python3 - <<'PY'
import glob, re, struct

MSGID = b"Welcome to<br/><b>Plasma Desktop</b>"
NAME = "GNUTUX OS"

def read_mo(path):
    data = open(path, "rb").read()
    magic = struct.unpack("<I", data[:4])[0]
    e = "<" if magic == 0x950412de else ">"
    _rev, n, o_orig, o_tr = struct.unpack(e + "4I", data[4:20])
    entries = {}
    for i in range(n):
        ln, off = struct.unpack(e + "2I", data[o_orig + 8 * i:o_orig + 8 * i + 8])
        tl, toff = struct.unpack(e + "2I", data[o_tr + 8 * i:o_tr + 8 * i + 8])
        entries[data[off:off + ln]] = data[toff:toff + tl]
    return entries

def write_mo(path, entries):
    keys = sorted(entries)
    n = len(keys)
    o_orig = 28
    o_tr = o_orig + 8 * n
    pos = o_tr + 8 * n
    orig_tab, tr_tab, blob = b"", b"", b""
    for k in keys:
        orig_tab += struct.pack("<2I", len(k), pos + len(blob)); blob += k + b"\0"
    for k in keys:
        v = entries[k]
        tr_tab += struct.pack("<2I", len(v), pos + len(blob)); blob += v + b"\0"
    head = struct.pack("<7I", 0x950412de, 0, n, o_orig, o_tr, 0, pos)
    with open(path, "wb") as f:
        f.write(head + orig_tab + tr_tab + blob)

done = 0
for path in glob.glob("/usr/share/locale/*/LC_MESSAGES/org.kde.plasmasetup.mo"):
    entries = read_mo(path)
    lang = path.split("/")[-3]
    old = entries.get(MSGID, b"").decode("utf-8", "replace")
    if old and "<b>" in old:
        new = re.sub(r"<b>.*?</b>", "<b>" + NAME + "</b>", old, count=1)
    elif lang == "en_GB" or not old:
        new = "Welcome to<br/><b>" + NAME + "</b>"
    else:
        new = old.rstrip() + "<br/><b>" + NAME + "</b>"
    entries[MSGID] = new.encode("utf-8")
    write_mo(path, entries)
    done += 1
print(f"==> setup title: {done} catalogs")
if not any(p.endswith("/en_GB/LC_MESSAGES/org.kde.plasmasetup.mo")
           for p in glob.glob("/usr/share/locale/*/LC_MESSAGES/org.kde.plasmasetup.mo")):
    import os
    os.makedirs("/usr/share/locale/en_GB/LC_MESSAGES", exist_ok=True)
    write_mo("/usr/share/locale/en_GB/LC_MESSAGES/org.kde.plasmasetup.mo",
             {b"": b"Content-Type: text/plain; charset=UTF-8\n",
              MSGID: ("Welcome to<br/><b>" + NAME + "</b>").encode()})
    print("==> setup title: en_GB catalog created")
PY

# --- 2. background ----------------------------------------------------------------
WP=/usr/share/wallpapers/GNUTUX-Login/contents/images
for theme in images images_dark; do
    d="/usr/share/gnutux/plasma-setup/wallpapers/Next/contents/$theme"
    mkdir -p "$d"
    ln -sf "$WP/3840x2160.png" "$d/5120x2880.png"
    ln -sf "$WP/1080x1920.png" "$d/1440x2960.png"
done
test -e "$WP/3840x2160.png" && test -e "$WP/1080x1920.png"
# Plasma's stock "Next" wallpaper is only a fallback on GNUTUX OS (every user
# gets the GNUTUX look), but the setup session's desktop shows it: its pictures
# become the GNUTUX ones.
for f in /usr/share/wallpapers/Next/contents/images*/*.png; do
    [ -e "$f" ] || continue
    case "${f##*/}" in 1440x2960.png|1080x1920.png) src="$WP/1080x1920.png" ;; *) src="$WP/3840x2160.png" ;; esac
    ln -sf "$src" "$f"
done

# Fedora's default wallpaper (Default -> F45) is what sessions without the GNUTUX
# theme get, the setup session among them: the default becomes the GNUTUX one.
# (Lite then drops F45, which lite-trim.sh keeps only as the Default target.)
ln -sfn GNUTUX-Login /usr/share/wallpapers/Default
test -d /usr/share/wallpapers/Default/contents/images
if [ "$(cat /usr/share/gnutux/edition 2>/dev/null)" = lite ]; then
    rm -rf /usr/share/wallpapers/F45   # Fedora's wallpaper, now unused (~50 MB)
fi

# --- 3. last page picture --------------------------------------------------------------
konqi=/usr/share/plasma/packages/org.kde.plasmasetup.finished/contents/ui/konqi-calling.png
[ -f "$konqi" ] && cp /usr/share/pixmaps/gnutux-os-logo.png "$konqi"
echo "==> first-time setup branded"
