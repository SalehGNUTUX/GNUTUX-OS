#!/usr/bin/env bash
# GNUTUX OS — download the pinned APKs in android-apps.tsv into the image.
# Each file is checked against its SHA-256; a mismatch stops the build.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST=/usr/share/gnutux/android
mkdir -p "$DEST"
while IFS=$'\t' read -r name sha url; do
    [ -z "${name:-}" ] && continue
    case "$name" in \#*) continue ;; esac
    file="$DEST/$name.apk"
    echo "==> $name: $url"
    curl -fL --retry 5 --retry-delay 5 --connect-timeout 30 -o "$file" "$url"
    echo "$sha  $file" | sha256sum -c -
    chmod 644 "$file"
done < "$HERE/android-apps.tsv"
