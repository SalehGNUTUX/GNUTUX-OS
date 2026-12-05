#!/usr/bin/env bash
# GNUTUX OS — install the pinned external RPMs listed in external-apps.tsv.
#
# Runs at image build time (BlueBuild "script" module). Every download is checked
# against its pinned SHA-256; a mismatch stops the build rather than shipping an
# unverified binary.
#
# Atomic images have /opt -> /var/opt, and /var is not part of the image on
# updates. Packages that install under /opt (Electron apps, XDM) are therefore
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
LITE_APPS=" gt-stacer gt-salat gmd "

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
rpm -q gt-stacer gt-salat tilmithi gt-ipnet gt-markdawin artcraft-launcher xdm-app gmd-gui || true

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

# GMD's menu entry asks for the icon "gmd", but its package ships it as
# hicolor/0x0/apps/gmd-gui.png (not a valid size folder): install it properly.
if [ -f /usr/share/icons/hicolor/0x0/apps/gmd-gui.png ]; then
    for n in gmd gmd-gui; do
        install -Dm644 /usr/share/icons/hicolor/0x0/apps/gmd-gui.png "/usr/share/icons/hicolor/256x256/apps/$n.png"
    done
    gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || :
fi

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
            GT-MARKDAWIN/gt-markdawin xdm-app/bin/xdm-app; do
    src="/usr/lib/opt/$pair"; name="$(basename "$pair")"
    [ -x "$src" ] && [ ! -e "/usr/bin/$name" ] && ln -s "$src" "/usr/bin/$name" || :
done

dnf5 clean all
echo "==> external apps installed"
