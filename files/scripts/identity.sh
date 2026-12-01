#!/usr/bin/env bash
# GNUTUX OS — name, edition and version in os-release.
# Version = release name, e.g. "Salé 12.2026" (files/scripts/release); the build
# date YY.MM.DD is IMAGE_VERSION / BUILD_ID. VERSION_ID stays Fedora's (45) so
# Fedora/RPM Fusion repositories keep working.
set -euo pipefail
EDITION="$(cat /usr/share/gnutux/edition 2>/dev/null || echo standard)"
case "$EDITION" in
    pro)  NAME="GNUTUX OS Pro";  VARIANT="Pro" ;;
    lite) NAME="GNUTUX OS Lite"; VARIANT="Lite" ;;
    *)   NAME="GNUTUX OS";     VARIANT="Standard" ;;
esac
# NVIDIA images (marker written by recipes/modules/nvidia.yml)
[ -e /usr/share/gnutux/nvidia ] && VARIANT="${VARIANT} (NVIDIA)"
# Build number: the build date YY.MM.DD (updates are told apart by it).
GNUTUX_BUILD="$(date -u +%y.%m.%d)"
# Release: city name + month.year (files/scripts/release), and the channel
# chosen when the build started (files/scripts/channel; default from release).
HERE="$(dirname "${BASH_SOURCE[0]}")"
# shellcheck source=/dev/null
. "$HERE/release"
[ -f "$HERE/channel" ] && CHANNEL="$(tr -d '[:space:]' < "$HERE/channel")"
case "${CHANNEL:-stable}" in alpha|beta|stable) ;; *) CHANNEL=stable ;; esac
case "$CHANNEL" in
    alpha) SUFFIX=" Alpha"; ID_SUFFIX="-alpha" ;;
    beta)  SUFFIX=" Beta";  ID_SUFFIX="-beta" ;;
    *)     SUFFIX="";       ID_SUFFIX="" ;;
esac
GNUTUX_VERSION="${NAME_EN} ${NUMBER}${SUFFIX}"          # Salé 12.2026 (Beta)
GNUTUX_RELEASE="${CODENAME}-${NUMBER}${ID_SUFFIX}"       # sale-12.2026(-beta): file and tag names
mkdir -p /usr/share/gnutux
python3 - "$CODENAME" "$NAME_AR" "$NAME_EN" "$NAME_FR" "$NUMBER" "$CHANNEL" "$GNUTUX_BUILD" "$GNUTUX_RELEASE" <<'PY'
import json, sys
c, ar, en, fr, num, ch, build, rel = sys.argv[1:]
json.dump({"codename": c, "name": {"ar": ar, "en": en, "fr": fr}, "number": num, "channel": ch,
           "build": build, "release": rel},
          open("/usr/share/gnutux/release.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
cat /usr/share/gnutux/release.json
echo "${NAME} ${GNUTUX_VERSION} (${EDITION})"
set_key() {  # set_key FILE KEY VALUE
    if grep -q "^$2=" "$1"; then sed -i "s|^$2=.*|$2=\"$3\"|" "$1"; else echo "$2=\"$3\"" >> "$1"; fi
}
for OS_REL in /usr/lib/os-release /etc/os-release; do
    if [ -f "$OS_REL" ] && [ ! -L "$OS_REL" ]; then
        set_key "$OS_REL" NAME "$NAME"
        set_key "$OS_REL" PRETTY_NAME "${NAME} ${GNUTUX_VERSION}"
        set_key "$OS_REL" VERSION "${GNUTUX_VERSION}"
        set_key "$OS_REL" IMAGE_VERSION "${GNUTUX_BUILD}"
        set_key "$OS_REL" BUILD_ID "${GNUTUX_BUILD}"
        set_key "$OS_REL" VERSION_CODENAME "${CODENAME}"
        set_key "$OS_REL" GNUTUX_RELEASE "${GNUTUX_RELEASE}"
        set_key "$OS_REL" GNUTUX_CHANNEL "${CHANNEL}"
        set_key "$OS_REL" VARIANT "$VARIANT"
        set_key "$OS_REL" DEFAULT_HOSTNAME "gnutux"
        set_key "$OS_REL" HOME_URL "https://salehgnutux.github.io/gnutux/"
    fi
done
grep -E '^(NAME|PRETTY_NAME|VERSION|VERSION_ID|VERSION_CODENAME|VARIANT|IMAGE_VERSION|BUILD_ID|GNUTUX_RELEASE|GNUTUX_CHANNEL)=' /usr/lib/os-release
# Drop Fedora's filtered Flatpak remotes; Flathub is configured by default-flatpaks.
rm -f /etc/flatpak/remotes.d/fedora*.flatpakrepo 2>/dev/null || true
