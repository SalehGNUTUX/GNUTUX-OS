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

# Make /opt a writable target during the build (it points into /var).
mkdir -p /var/opt

rpms=()
while IFS=$'\t' read -r name sha url; do
    [ -z "${name:-}" ] && continue
    case "$name" in \#*) continue ;; esac
    file="$WORK/$(basename "$url")"
    echo "==> $name: $url"
    curl -fL --retry 5 --retry-delay 5 --connect-timeout 30 -o "$file" "$url"
    echo "$sha  $file" | sha256sum -c -
    rpms+=("$file")
done < "$LIST"

[ "${#rpms[@]}" -gt 0 ] || { echo "no RPMs listed" >&2; exit 1; }

# Snapshot /var/opt so only what these packages add is relocated.
before="$(ls -1A /var/opt)"

dnf5 -y install --setopt=install_weak_deps=False "${rpms[@]}"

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

dnf5 clean all
echo "==> external apps installed"
