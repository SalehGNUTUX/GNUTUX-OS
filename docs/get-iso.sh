#!/bin/sh
# GNUTUX OS — download the newest ISO from the GitHub releases, join its parts
# and verify it, in one command:
#   curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh            # Standard
#   curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh -s pro     # Pro
#   curl -fsSL https://salehgnutux.github.io/GNUTUX-OS/get-iso.sh | sh -s lite    # Lite
# The ISO is saved in the current folder. Parts are deleted once joined.
# GNUTUX_DRY=1 prints what would be downloaded, without downloading.
set -eu

REPO=SalehGNUTUX/GNUTUX-OS
edition="${1:-standard}"
case "$edition" in
    standard) prefix=gnutux-os- ;;
    pro) prefix=gnutux-os-pro- ;;
    lite) prefix=gnutux-os-lite- ;;
    *) echo "usage: sh get-iso.sh [standard|pro|lite]" >&2; exit 2 ;;
esac

echo "==> GNUTUX OS: looking for the newest ${edition} ISO..."
urls="$(curl -fsSL "https://api.github.com/repos/${REPO}/releases?per_page=30" |
        grep -o '"browser_download_url": *"[^"]*"' | sed 's/.*"\(https[^"]*\)"/\1/')"
# Releases are listed newest first. Stable releases only: "<city>-<month.year>"
# (e.g. gnutux-os-sale-12.2026, gnutux-os-sale-26.12.27) or, before city names, the date (26.12.02).
# Alpha/beta releases end in -alpha/-beta and are skipped; "gnutux-os-" + one
# word excludes "gnutux-os-pro-..." and "gnutux-os-lite-...".
tag="$(printf '%s\n' "$urls" | sed -n -E "s#.*/download/(${prefix}([0-9][0-9.]*|[a-z]+-[0-9]+(\.[0-9]+)+))/.*#\1#p" | head -n1)"
# No stable release yet (or only test releases left): the newest beta or alpha.
[ -n "$tag" ] || tag="$(printf '%s\n' "$urls" | sed -n -E "s#.*/download/(${prefix}[a-z]+-[0-9]+(\.[0-9]+)+-(alpha|beta))/.*#\1#p" | head -n1)"
[ -n "$tag" ] || { echo "No ${edition} ISO has been published yet." >&2; exit 1; }
files="$(printf '%s\n' "$urls" | grep "/download/${tag}/")"
sumurl="$(printf '%s\n' "$files" | grep '\.sha256$')"
iso="$(basename "$sumurl" .sha256)"
parts="$(printf '%s\n' "$files" | grep '\.part[0-9][0-9]*$' | sort)"
n="$(printf '%s\n' "$parts" | wc -l)"
echo "==> ${iso} (${n} parts)"

if [ "${GNUTUX_DRY:-0}" = 1 ]; then
    printf '%s\n' "$parts" "$sumurl"
    exit 0
fi

i=0
for url in $parts; do
    i=$((i + 1))
    echo "==> part ${i}/${n}"
    curl -fL --retry 5 -C - -o "$(basename "$url")" "$url"
done
curl -fsSL -o "${iso}.sha256" "$sumurl"

echo "==> joining the parts"
cat "${iso}".part* > "$iso"
echo "==> verifying"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c "${iso}.sha256"
else
    expected="$(cut -d' ' -f1 "${iso}.sha256")"
    actual="$(shasum -a 256 "$iso" | cut -d' ' -f1)"
    [ "$expected" = "$actual" ] && echo "${iso}: OK" || { echo "${iso}: FAILED" >&2; exit 1; }
fi
for url in $parts; do rm -f -- "$(basename "$url")"; done
echo "==> done: $(pwd)/${iso}"
echo "    Write it to a USB stick (8 GB or more) with Fedora Media Writer or Ventoy."
