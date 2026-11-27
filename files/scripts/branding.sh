#!/usr/bin/env bash
# GNUTUX OS — apply the gold/black identity at image build time.
#  1. Plasma global theme org.gnutux.desktop, derived from Fedora's dark theme
#     (keeps Fedora's panel layout) with the GNUTUX wallpaper and colors.
#  2. Plymouth boot splash "gnutux" (two-step, black background, gold spinner
#     watermark), then rebuild the initramfs so the splash is inside it.
#  3. os-release LOGO.
set -euo pipefail

# --- 1. Plasma look-and-feel ---------------------------------------------------
LNF=/usr/share/plasma/look-and-feel
BASE=""
for cand in org.fedoraproject.fedoradark.desktop org.fedoraproject.fedora.desktop org.kde.breezedark.desktop; do
    [ -d "$LNF/$cand" ] && { BASE="$cand"; break; }
done
[ -n "$BASE" ] || { echo "no base look-and-feel found" >&2; exit 1; }
echo "==> look-and-feel based on $BASE"
rm -rf "$LNF/org.gnutux.desktop"
cp -a "$LNF/$BASE" "$LNF/org.gnutux.desktop"
python3 - "$LNF/org.gnutux.desktop" <<'PY'
import json, sys, configparser, pathlib
d = pathlib.Path(sys.argv[1])
m = d / "metadata.json"
meta = json.loads(m.read_text())
kp = meta.setdefault("KPlugin", {})
kp["Id"] = "org.gnutux.desktop"
kp["Name"] = "GNUTUX OS"
kp["Description"] = "GNUTUX OS gold and black theme"
for k in list(kp):
    if k.startswith(("Name[", "Description[")):
        del kp[k]
m.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
dpath = d / "contents" / "defaults"
cp = configparser.RawConfigParser(strict=False, delimiters=("=",))
cp.optionxform = str
if dpath.exists():
    cp.read(dpath)
def put(section, key, value):
    if not cp.has_section(section):
        cp.add_section(section)
    cp.set(section, key, value)
put("kdeglobals][General", "ColorScheme", "GNUTUXGold")
put("kdeglobals][Icons", "Theme", "breeze-dark")
put("kdeglobals][KDE", "widgetStyle", "Breeze")
put("plasmarc][Theme", "name", "default")
put("Wallpaper", "Image", "GNUTUX")
dpath.parent.mkdir(parents=True, exist_ok=True)
with dpath.open("w") as f:
    cp.write(f, space_around_delimiters=False)
print(dpath.read_text())
PY

# Application launcher (Kickoff/Kicker) icon: GNUTUX logo instead of Fedora's.
for js in "$LNF"/org.gnutux.desktop/contents/plasmoidsetupscripts/*.js \
          /usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/00-start-here-2.js; do
    [ -f "$js" ] && sed -i 's|"start-here"|"gnutux-os"|g' "$js"
done

# --- 2. Plymouth -----------------------------------------------------------------
PT=/usr/share/plymouth/themes
rm -rf "$PT/gnutux"
cp -a "$PT/spinner" "$PT/gnutux"
mv "$PT/gnutux/spinner.plymouth" "$PT/gnutux/gnutux.plymouth"
install -m644 /usr/share/gnutux/plymouth/watermark.png "$PT/gnutux/watermark.png"
sed -i \
    -e 's|^Name=.*|Name=GNUTUX OS|' \
    -e 's|^Description=.*|Description=GNUTUX OS boot splash|' \
    -e 's|/themes/spinner|/themes/gnutux|g' \
    -e 's|^WatermarkVerticalAlignment=.*|WatermarkVerticalAlignment=.45|' \
    -e 's|^BackgroundStartColor=.*|BackgroundStartColor=0x000000|' \
    -e 's|^BackgroundEndColor=.*|BackgroundEndColor=0x000000|' \
    "$PT/gnutux/gnutux.plymouth"
cat "$PT/gnutux/gnutux.plymouth"
plymouth-set-default-theme gnutux

KVER="$(ls -1 /usr/lib/modules | head -n1)"
echo "==> rebuilding initramfs for $KVER"
DRACUT_NO_XATTR=1 dracut --no-hostonly --kver "$KVER" --reproducible --zstd \
    --add ostree -f "/usr/lib/modules/$KVER/initramfs.img"
chmod 0600 "/usr/lib/modules/$KVER/initramfs.img"

# --- 3. os-release logo ----------------------------------------------------------
for OS_REL in /usr/lib/os-release /etc/os-release; do
    if [ -f "$OS_REL" ] && [ ! -L "$OS_REL" ]; then
        grep -q '^LOGO=' "$OS_REL" && sed -i 's|^LOGO=.*|LOGO=gnutux-os|' "$OS_REL" \
            || echo 'LOGO=gnutux-os' >> "$OS_REL"
    fi
done
gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || true
echo "==> branding applied"
