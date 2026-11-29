#!/usr/bin/env bash
# GNUTUX OS — name, edition and version in os-release.
# Version = build date YY.MM.DD (e.g. 26.12.05). VERSION_ID stays Fedora's (45)
# so Fedora/RPM Fusion repositories keep working.
set -euo pipefail
EDITION="$(cat /usr/share/gnutux/edition 2>/dev/null || echo standard)"
case "$EDITION" in
    pro)  NAME="GNUTUX OS Pro";  VARIANT="Pro" ;;
    lite) NAME="GNUTUX OS Lite"; VARIANT="Lite" ;;
    *)   NAME="GNUTUX OS";     VARIANT="Standard" ;;
esac
# NVIDIA images (marker written by recipes/modules/nvidia.yml)
[ -e /usr/share/gnutux/nvidia ] && VARIANT="${VARIANT} (NVIDIA)"
GNUTUX_VERSION="$(date -u +%y.%m.%d)"
echo "${NAME} ${GNUTUX_VERSION} (${EDITION})"
set_key() {  # set_key FILE KEY VALUE
    if grep -q "^$2=" "$1"; then sed -i "s|^$2=.*|$2=\"$3\"|" "$1"; else echo "$2=\"$3\"" >> "$1"; fi
}
for OS_REL in /usr/lib/os-release /etc/os-release; do
    if [ -f "$OS_REL" ] && [ ! -L "$OS_REL" ]; then
        set_key "$OS_REL" NAME "$NAME"
        set_key "$OS_REL" PRETTY_NAME "${NAME} ${GNUTUX_VERSION}"
        set_key "$OS_REL" VERSION "${GNUTUX_VERSION}"
        set_key "$OS_REL" IMAGE_VERSION "${GNUTUX_VERSION}"
        set_key "$OS_REL" VARIANT "$VARIANT"
        set_key "$OS_REL" DEFAULT_HOSTNAME "gnutux"
        set_key "$OS_REL" HOME_URL "https://salehgnutux.github.io/gnutux/"
    fi
done
grep -E '^(NAME|PRETTY_NAME|VERSION|VERSION_ID|VARIANT|IMAGE_VERSION)=' /usr/lib/os-release
# Drop Fedora's filtered Flatpak remotes; Flathub is configured by default-flatpaks.
rm -f /etc/flatpak/remotes.d/fedora*.flatpakrepo 2>/dev/null || true
