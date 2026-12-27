#!/usr/bin/env bash
# GNUTUX OS — apply the gold/black identity at image build time.
#  1. Plasma global theme org.gnutux.desktop, derived from Fedora's dark theme
#     (keeps Fedora's panel layout) with the GNUTUX wallpaper and colors.
#  2. Plymouth boot splash "gnutux" (black/gold glass, two-step plugin), then
#     rebuild the initramfs so the splash is inside it.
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
put("Wallpaper", "Image", "GNUTUX-Sale")  # the default of Salé 26.12.27
put("ksplashrc][KSplash", "Engine", "KSplashQML")
put("ksplashrc][KSplash", "Theme", "org.gnutux.desktop")
dpath.parent.mkdir(parents=True, exist_ok=True)
with dpath.open("w") as f:
    cp.write(f, space_around_delimiters=False)
print(dpath.read_text())
PY

# Default font sizes one step larger than Fedora's (10/9/8 pt): Arabic letters
# use Markazi Text, which reads small at 10 pt (menus, app list, panels).
for KG in /usr/share/kde-settings/kde-profile/default/xdg/kdeglobals \
          /usr/share/kde-settings/kde-profile/default/share/config/kdeglobals; do
    [ -f "$KG" ] || continue
    sed -i -E \
        -e 's/^(font|menuFont|desktopFont)=Noto Sans,10,/\1=Noto Sans,11,/' \
        -e 's/^toolBarFont=Noto Sans,9,/toolBarFont=Noto Sans,10,/' \
        -e 's/^smallestReadableFont=Noto Sans,8,/smallestReadableFont=Noto Sans,9,/' \
        -e 's/^activeFont=Noto Sans,9,/activeFont=Noto Sans,11,/' "$KG"
    grep -H -E '^(font|menuFont|toolBarFont|smallestReadableFont|activeFont)=' "$KG" || :
done

# Application launcher (Kickoff/Kicker) icon: GNUTUX logo instead of Fedora's.
for js in "$LNF"/org.gnutux.desktop/contents/plasmoidsetupscripts/*.js \
          /usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/00-start-here-2.js; do
    [ -f "$js" ] && sed -i 's|"start-here"|"gnutux-os"|g' "$js"
done

# Default desktop: the GNUTUX "Modern" layout (GNUTUX menu, pinned apps including
# the GNUTUX Store), the same one the welcome screen offers.
mkdir -p "$LNF/org.gnutux.desktop/contents/layouts"
cp /usr/share/gnutux/layouts/modern.js "$LNF/org.gnutux.desktop/contents/layouts/org.kde.plasma.desktop-layout.js"

# Login splash (ksplash): GNUTUX logo and gold progress bar on the boot-menu
# background, instead of the inherited "Plasma by KDE" one.
SPL="$LNF/org.gnutux.desktop/contents/splash"
rm -rf "$SPL"
mkdir -p "$SPL/images"
cp /usr/share/gnutux/ksplash/Splash.qml "$SPL/"
cp /usr/share/gnutux/grub-theme/gnutux/background.png "$SPL/images/background.png"
cp /usr/share/icons/hicolor/256x256/apps/gnutux-os.png "$SPL/images/logo.png"
mkdir -p /etc/xdg
printf '[KSplash]\nEngine=KSplashQML\nTheme=org.gnutux.desktop\n' >/etc/xdg/ksplashrc

# Layout variants: one global theme per ready-made desktop layout, all with the
# GNUTUX colors (org.gnutux.<id>.desktop), from /usr/share/gnutux/layouts.
python3 - "$LNF" <<'PY'
import json, pathlib, shutil, sys
lnf = pathlib.Path(sys.argv[1])
base = lnf / "org.gnutux.desktop"
src = pathlib.Path("/usr/share/gnutux/layouts")
for lay in json.loads((src / "layouts.json").read_text(encoding="utf-8")):
    pid = f"org.gnutux.{lay['id']}.desktop"
    d = lnf / pid
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(base, d, symlinks=False)  # real copies: never write through a symlink
    layouts = d / "contents" / "layouts"
    layouts.mkdir(parents=True, exist_ok=True)
    (layouts / "org.kde.plasma.desktop-layout.js").unlink(missing_ok=True)
    shutil.copy(src / f"{lay['id']}.js", layouts / "org.kde.plasma.desktop-layout.js")
    previews = d / "contents" / "previews"
    previews.mkdir(parents=True, exist_ok=True)
    for old in previews.glob("*"):
        old.unlink()
    shutil.copy(src / f"{lay['id']}.png", previews / "preview.png")
    meta = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
    kp = meta.setdefault("KPlugin", {})
    kp["Id"] = pid
    kp["Name"] = "GNUTUX " + lay["name"]["en"]
    kp["Name[ar]"] = "GNUTUX " + lay["name"]["ar"]
    kp["Name[fr]"] = "GNUTUX " + lay["name"]["fr"]
    kp["Description"] = lay["desc"]["en"]
    kp["Description[ar]"] = lay["desc"]["ar"]
    kp["Description[fr]"] = lay["desc"]["fr"]
    (d / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("==> layout theme", pid)
PY

# --- 2. Plymouth -----------------------------------------------------------------
# The theme itself (images + gnutux.plymouth) ships in files/system and is
# generated by tools/make-plymouth-theme.py. Borrow the keyboard-layout and
# caps-lock indicators from Fedora's Spinner theme for the password dialog.
PT=/usr/share/plymouth/themes
[ -f "$PT/gnutux/gnutux.plymouth" ] || { echo "missing $PT/gnutux" >&2; exit 1; }
for f in keyboard.png keymap-render.png capslock.png; do
    if [ -f "$PT/spinner/$f" ] && [ ! -e "$PT/gnutux/$f" ]; then cp "$PT/spinner/$f" "$PT/gnutux/$f"; fi
done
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
