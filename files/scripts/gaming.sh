#!/usr/bin/env bash
# GNUTUX OS Pro — build-time Wine defaults: Windows programs open with Wine
# (shared with the Standard edition's Wine bundle: /usr/libexec/gnutux-wine-defaults).
set -euo pipefail
/usr/libexec/gnutux-wine-defaults /etc/xdg/mimeapps.list
cat /etc/xdg/mimeapps.list
rpm -q wine winetricks wine-dxvk || true
ls /usr/share/applications/wine.desktop
