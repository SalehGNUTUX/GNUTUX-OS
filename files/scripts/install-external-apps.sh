#!/usr/bin/env bash
# GNUTUX OS — install the pinned external RPMs listed in external-apps.tsv.
#
# Runs at image build time (BlueBuild "script" module). Every download is checked
# against its pinned SHA-256; a mismatch stops the build rather than shipping an
# unverified binary.
#
# Atomic images have /opt -> /var/opt, and /var is not part of the image on
# updates. Packages that install under /opt (Electron apps) are therefore
# moved to /usr/lib/opt (read-only, updated with the image) and linked back with
# systemd-tmpfiles so /opt/<App> keeps working at runtime.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIST="$HERE/external-apps.tsv"
WORK="$(mktemp -d /tmp/gnutux-rpms-XXXXXX)"
trap 'rm -rf "$WORK"' EXIT

[ -f "$LIST" ] || { echo "missing $LIST" >&2; exit 1; }
# The Lite edition keeps only the small apps (the rest weighs ~750 MB);
# its users get the others by switching to the Standard edition.
EDITION="$(cat /usr/share/gnutux/edition 2>/dev/null || echo standard)"
# The three apps every edition ships (user decisions 2026-11-30, 2026-12-03:
# Mishkat Kids, ~540 MB, left Lite; it is one click away in the Store).
# Rumman and Sadeem Atomic Tools (Sadeem's projects, saifdiv432, independent of
# GNUTUX) are small and come with every edition too (user decision 2026-12-27).
LITE_APPS=" gt-stacer gt-salat gmd rumman sadeem-atomic-tools "

# Make /opt a writable target during the build (it points into /var).
mkdir -p /var/opt

rpms=()
while IFS=$'\t' read -r name sha url; do
    [ -z "${name:-}" ] && continue
    case "$name" in \#*) continue ;; esac
    if [ "$EDITION" = lite ] && [[ "$LITE_APPS" != *" $name "* ]]; then
        echo "==> $name: skipped in the Lite edition"; continue
    fi
    file="$WORK/$(basename "$url")"
    echo "==> $name: $url"
    curl -fL --retry 5 --retry-delay 5 --connect-timeout 30 -o "$file" "$url"
    echo "$sha  $file" | sha256sum -c -
    rpms+=("$file")
done < "$LIST"

[ "${#rpms[@]}" -gt 0 ] || { echo "no RPMs listed" >&2; exit 1; }

# GMD requires the package "ffmpeg". Fedora's ffmpeg-free ships the same
# /usr/bin/ffmpeg under another name, and RPM Fusion's "ffmpeg" would clash
# with the codec libraries set up in fedora.yml. Where nothing provides
# "ffmpeg" (Kinoite base; the NVIDIA base has it), install ffmpeg-free and let
# the packages that only lack that name through without it.
ffmpeg_alias=0
if ! rpm -q --whatprovides ffmpeg >/dev/null 2>&1; then
    command -v ffmpeg >/dev/null 2>&1 || dnf5 -y install --setopt=install_weak_deps=False ffmpeg-free
    command -v ffmpeg >/dev/null 2>&1 && ffmpeg_alias=1
fi
plain=() alias=()
for f in "${rpms[@]}"; do
    if [ "$ffmpeg_alias" = 1 ] && rpm -qp --requires "$f" 2>/dev/null | awk '{print $1}' | grep -qx ffmpeg; then
        alias+=("$f")
    else
        plain+=("$f")
    fi
done
rpms=("${plain[@]}")

# Snapshot /var/opt so only what these packages add is relocated.
before="$(ls -1A /var/opt)"

run_post() {  # run_post <rpm file>: the package's %post, without needing perl
    # RPMs converted from .deb with "alien" wrap the original script uuencoded
    # and unpack it with perl, which Kinoite does not ship. Unpack it with
    # Python instead and run the original script as rpm would.
    local f="$1" post="$WORK/post.sh"
    rpm -qp --scripts "$f" 2>/dev/null | awk '/^postinstall scriptlet/{p=1; next} / scriptlet .*:$/{p=0} p' > "$post"
    [ -s "$post" ] || return 0
    if grep -q 'unpack("u"' "$post"; then
        awk "/<< '__EOF__'/{f=1; next} /^__EOF__/{f=0} f" "$post" | python3 -I -c '
import binascii, sys
sys.stdout.buffer.write(b"".join(binascii.a2b_uu(l) for l in sys.stdin.buffer if l.strip()))' > "$post.decoded"
        echo "==> $(basename "$f"): running its alien-packed %post"
        bash "$post.decoded" configure
    else
        echo "==> $(basename "$f"): running its %post"
        bash "$post" 1
    fi
}

install_one() {  # install_one <rpm file>
    local f="$1"
    dnf5 -y install --setopt=install_weak_deps=False "$f" && return 0
    # Some third-party RPMs claim a system directory (e.g. /usr/share/metainfo)
    # with different attributes than Fedora's "filesystem" package, which RPM
    # reports as a file conflict. Install their dependencies, then the package
    # itself with --replacefiles (it only shares the directory).
    echo "==> $(basename "$f"): retrying with dependencies + rpm --replacefiles"
    mapfile -t reqs < <(rpm -qp --requires "$f" 2>/dev/null | grep -v -e '^rpmlib(' -e '^/' | awk '{print $1}' | sort -u)
    [ "${#reqs[@]}" -eq 0 ] || dnf5 -y install --setopt=install_weak_deps=False --skip-unavailable "${reqs[@]}"
    # --nosignature: these RPMs are unsigned; each one was already checked
    # against its pinned SHA-256 above, which is stricter than a signature.
    # --noscripts + run_post: scriptlets of alien-converted RPMs need perl.
    rpm -Uvh --replacefiles --nosignature --noscripts "$f"
    run_post "$f"
}

if ! dnf5 -y install --setopt=install_weak_deps=False "${rpms[@]}"; then
    echo "==> installing the external RPMs one by one"
    for f in "${rpms[@]}"; do install_one "$f"; done
fi
for f in "${alias[@]}"; do
    echo "==> $(basename "$f"): needs \"ffmpeg\", provided here by ffmpeg-free (/usr/bin/ffmpeg)"
    mapfile -t reqs < <(rpm -qp --requires "$f" 2>/dev/null | grep -v -e '^rpmlib(' -e '^/' | awk '{print $1}' | grep -vx ffmpeg | sort -u)
    [ "${#reqs[@]}" -eq 0 ] || dnf5 -y install --setopt=install_weak_deps=False "${reqs[@]}"
    # every other requirement is installed just above; the file was checked
    # against its pinned SHA-256
    rpm -Uvh --nodeps --replacefiles --nosignature --noscripts "$f"
    run_post "$f"
done
rpm -q gt-stacer gt-salat tilmithi gt-ipnet gt-markdawin artcraft-launcher gmd-gui rumman sadeem-atomic-tools || true

# Rumman converts files with these tools when they are there (weak dependencies,
# which this build leaves out). Pandoc (documents, ~200 MB) is left out.
if rpm -q rumman >/dev/null 2>&1; then
    dnf5 -y install --setopt=install_weak_deps=False --skip-unavailable \
        ImageMagick ghostscript poppler-utils qpdf pngquant p7zip p7zip-plugins
fi

# Sadeem Atomic Tools, fitted to GNUTUX OS: its package installer (.rpm/.deb
# in a container), uninstaller, app doctor and disk housekeeping stay; the parts
# that would compete with GNUTUX's own tools are switched off:
#  - sadeem-flatpak-setup.service (every boot, as root): installs Sadeem's
#    default Flatpak list and system-wide Flatpak overrides; GNUTUX has its own;
#  - sadeem-init-sandbox (every login): creates a Fedora container (a download
#    of hundreds of MB) and Sadeem's download-manager browser bridge; the
#    package installer creates its container itself when it is first used;
#  - its binfmt rule, which would run every Windows .exe through Sadeem's
#    handler; .exe files open as GNUTUX sets them (Wine where it is installed,
#    otherwise Bottles), and Sadeem's handler stays in "Open with";
#  - its updater's menu entry: GNUTUX Updater updates the system.
if rpm -q sadeem-atomic-tools >/dev/null 2>&1; then
    rm -f /usr/lib/systemd/system/multi-user.target.wants/sadeem-flatpak-setup.service \
          /usr/lib/systemd/user/default.target.wants/sadeem-init-sandbox.service \
          /usr/lib/binfmt.d/sadeem-windows-exe.conf
    systemctl disable sadeem-flatpak-setup.service 2>/dev/null || :
    systemctl --global disable sadeem-init-sandbox.service 2>/dev/null || :
    d=/usr/share/applications/sadeem-updater.desktop
    if [ -f "$d" ]; then
        sed -i '/^NoDisplay=/d' "$d"
        sed -i '0,/^\[Desktop Entry\]/s//[Desktop Entry]\nNoDisplay=true/' "$d"
    fi
    [ ! -e /usr/lib/systemd/user/default.target.wants/sadeem-init-sandbox.service ]
    [ ! -e /usr/lib/binfmt.d/sadeem-windows-exe.conf ]
    grep -q '^NoDisplay=true' "$d"
    echo "==> Sadeem Atomic Tools: fitted to GNUTUX OS"
fi

# GT-IpNet's network tools. The app offers to install the missing ones with
# dnf, which cannot work on this read-only system (its "Install" buttons fell
# back at once), so they come with the system wherever GT-IpNet does.
# The list is GT-IpNet's own (src/main/utils/deps.ts), plus dsniff (arpspoof).
if rpm -q gt-ipnet >/dev/null 2>&1; then
    dnf5 -y install --setopt=install_weak_deps=False --skip-unavailable \
        nmap arp-scan bind-utils mtr traceroute iperf3 speedtest-cli net-tools avahi-tools dsniff
    for t in nmap arp-scan dig nslookup mtr traceroute iperf3 speedtest-cli netstat avahi-browse arpspoof; do
        command -v "$t" >/dev/null 2>&1 && echo "==> GT-IpNet tool: $t" || echo "WARNING: GT-IpNet tool missing: $t" >&2
    done
fi

# GMD's menu entry asks for the icon "gmd", but its package ships it under the
# name gmd-gui (older packages: in hicolor/0x0, not a valid size folder).
for src in /usr/share/icons/hicolor/256x256/apps/gmd-gui.png /usr/share/icons/hicolor/0x0/apps/gmd-gui.png; do
    [ -f "$src" ] || continue
    for n in gmd gmd-gui; do
        dst="/usr/share/icons/hicolor/256x256/apps/$n.png"
        [ "$src" = "$dst" ] || install -Dm644 "$src" "$dst"
    done
    gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || :
    break
done

# The tools GT-STACER and GMD call come from recipes/modules/base.yml: stop the
# build when one is missing rather than ship a page that cannot work.
missing=""
for t in photorec testdisk xorriso unsquashfs bsdtar mkfs.f2fs smartctl rsync 7z unzip \
         yt-dlp ffmpeg wget aria2c curl; do
    command -v "$t" >/dev/null 2>&1 || missing="$missing $t"
done
[ -z "$missing" ] || { echo "ERROR: tools the GNUTUX apps need are missing:$missing" >&2; exit 1; }
echo "==> GT-STACER and GMD tools: all present"

# Brave, next to Firefox (every edition), from Brave's own signed repository.
# It installs under /opt, so it is moved below like the other /opt apps; it is
# updated with the image, so its repository stays disabled on the system.
cat > /etc/yum.repos.d/brave-browser.repo <<'REPO'
[brave-browser]
name=Brave Browser
enabled=1
gpgcheck=1
gpgkey=https://brave-browser-rpm-release.s3.brave.com/brave-core.asc
baseurl=https://brave-browser-rpm-release.s3.brave.com/$basearch
REPO
rpm --import https://brave-browser-rpm-release.s3.brave.com/brave-core.asc
dnf5 -y install --setopt=install_weak_deps=False brave-browser
for r in /etc/yum.repos.d/brave-browser*.repo; do sed -i 's/^enabled=.*/enabled=0/' "$r"; done
rm -f /etc/cron.daily/brave-browser   # only re-adds the repository

mkdir -p /usr/lib/opt /usr/lib/tmpfiles.d
tmpconf=/usr/lib/tmpfiles.d/gnutux-opt.conf
echo "# Generated at build time: /opt apps shipped in /usr/lib/opt" > "$tmpconf"
for entry in /var/opt/*; do
    [ -e "$entry" ] || continue
    app="$(basename "$entry")"
    if printf '%s\n' "$before" | grep -qxF "$app"; then
        continue
    fi
    echo "==> relocating /opt/$app to /usr/lib/opt/$app"
    mv "$entry" "/usr/lib/opt/$app"
    echo "L+ /var/opt/$app - - - - /usr/lib/opt/$app" >> "$tmpconf"
done

# Menu entries that start /opt/<App>/...: point them at /usr/lib/opt directly.
# The /opt/<App> links come from tmpfiles at boot, but on a first boot (and so
# on every live session) they are processed before /var/opt exists and are
# missing; the menu, the welcome screen and the store then treat the app as
# not installed because its program "does not exist".
for d in /usr/share/applications/*.desktop; do
    grep -qE '^(Exec|TryExec)=/opt/' "$d" || continue
    for app in $(grep -oE '^(Exec|TryExec)=/opt/[^/ ]+' "$d" | sed 's|.*=/opt/||' | sort -u); do
        if [ -d "/usr/lib/opt/$app" ]; then
            sed -i -E "s#^(Exec|TryExec)=/opt/$app/#\1=/usr/lib/opt/$app/#" "$d"
            echo "==> $(basename "$d"): runs /usr/lib/opt/$app"
        fi
    done
done
# Links in /usr/bin for the GNUTUX apps installed under /opt, so they also start
# from a terminal by name.
for pair in GT-SALAT/gt-salat GT-MISHKATKIDS/tilmithi GMD/gmd-gui GT-IpNet/gt-ipnet \
            GT-MARKDAWIN/gt-markdawin; do
    src="/usr/lib/opt/$pair"; name="$(basename "$pair")"
    [ -x "$src" ] && [ ! -e "/usr/bin/$name" ] && ln -s "$src" "/usr/bin/$name" || :
done

# Commands in /usr/bin that are links into /opt: point them at /usr/lib/opt, for
# the same reason as the menu entries.
for l in /usr/bin/*; do
    [ -L "$l" ] || continue
    t="$(readlink "$l")"
    case "$t" in
        /opt/*) [ -e "/usr/lib$t" ] && ln -sfn "/usr/lib$t" "$l" && echo "==> $l -> /usr/lib$t" ;;
        /etc/alternatives/*)
            a="$(readlink "$t" || :)"
            case "$a" in /opt/*) [ -e "/usr/lib$a" ] && ln -sfn "/usr/lib$a" "$l" && echo "==> $l -> /usr/lib$a" ;; esac ;;
    esac
done
# Brave's icons are copied by its %post from /opt; install them if it could not.
for s in 16 24 32 48 64 128 256; do
    src="/usr/lib/opt/brave.com/brave/product_logo_$s.png"
    dst="/usr/share/icons/hicolor/${s}x${s}/apps/brave-browser.png"
    [ -f "$src" ] && [ ! -e "$dst" ] && install -Dm644 "$src" "$dst" || :
done
command -v brave-browser >/dev/null || { echo "ERROR: brave-browser is not in the PATH" >&2; exit 1; }
[ -x "$(readlink -f "$(command -v brave-browser)")" ] || { echo "ERROR: brave-browser points nowhere" >&2; exit 1; }
[ -f /usr/share/applications/brave-browser.desktop ] || { echo "ERROR: no Brave menu entry" >&2; exit 1; }
rpm -q brave-browser firefox

# Firefox in the user's language: Fedora's launcher puts the language pack in
# ~/.config/mozilla/extensions, but Firefox reads ~/.mozilla/extensions only, so
# a new user got it in English whatever the system language is.
FFX=/usr/bin/firefox
if grep -q '^MOZ_EXTENSIONS_PROFILE_DIR="$MOZ_CONFIG_DIR/extensions/' "$FFX"; then
    sed -i 's|^MOZ_EXTENSIONS_PROFILE_DIR="$MOZ_CONFIG_DIR/extensions/|MOZ_EXTENSIONS_PROFILE_DIR="$HOME/.mozilla/extensions/|' "$FFX"
    bash -n "$FFX"
    grep '^MOZ_EXTENSIONS_PROFILE_DIR="$HOME/.mozilla/extensions/{' "$FFX"
else
    echo "Firefox's launcher changed: check the place of its language packs"
fi

# Default browser: Brave; Firefox stays in the menu (System Settings > Default
# applications changes it).
python3 - <<'PY'
import configparser, pathlib
p = pathlib.Path("/etc/xdg/mimeapps.list")
c = configparser.ConfigParser(interpolation=None, strict=False, delimiters=("=",))
c.optionxform = str
if p.exists():
    c.read(p, encoding="utf-8")
for s in ("Default Applications", "Added Associations"):
    if not c.has_section(s):
        c.add_section(s)
for t in ("x-scheme-handler/http", "x-scheme-handler/https", "text/html", "application/xhtml+xml"):
    c["Default Applications"][t] = "brave-browser.desktop;org.mozilla.firefox.desktop;firefox.desktop;"
# .rpm and .deb packages cannot be installed directly on this atomic system:
# Sadeem's package installer puts them in a container and adds their menu entry.
if pathlib.Path("/usr/share/applications/sadeem-pkg-installer.desktop").exists():
    for t in ("application/x-rpm", "application/vnd.debian.binary-package", "application/x-deb"):
        c["Default Applications"][t] = "sadeem-pkg-installer.desktop;"
with p.open("w", encoding="utf-8") as f:
    c.write(f, space_around_delimiters=False)
PY
cat /etc/xdg/mimeapps.list

# GNUTUX Store: a copy of its app list, shown on a new system until the store
# can download the current one (a first start without a connection showed an
# empty window). A failure here does not stop the build.
store=/usr/share/gnutux-store/catalog.json
mkdir -p "$(dirname "$store")"
if curl -fsSL --retry 4 --retry-delay 5 -o "$WORK/catalog.json" https://salehgnutux.github.io/GNUTUX-STORE/catalog.json &&
   python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); assert isinstance(d["apps"], list) and d["apps"]' "$WORK/catalog.json"; then
    install -m644 "$WORK/catalog.json" "$store"
    echo "==> GNUTUX Store: app list of $(date -u +%F) included"
else
    echo "WARNING: the GNUTUX Store app list could not be included" >&2
fi

dnf5 clean all
echo "==> external apps installed"
