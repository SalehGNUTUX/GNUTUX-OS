#!/usr/bin/env bash
# GNUTUX OS — replace KDE's plasma-welcome with GNUTUX Welcome.
# Remove the package when nothing depends on it; otherwise only disable its
# autostart so it never pops up next to ours.
set -euo pipefail
if rpm -q plasma-welcome >/dev/null 2>&1; then
    if [ -z "$(rpm -q --whatrequires plasma-welcome 2>/dev/null | grep -v '^no package')" ]; then
        dnf5 -y remove --no-autoremove plasma-welcome || dnf5 -y remove plasma-welcome
        echo "==> plasma-welcome removed"
    else
        for f in $(rpm -ql plasma-welcome | grep '/autostart/.*\.desktop$' || true); do
            grep -q '^Hidden=true' "$f" || echo 'Hidden=true' >> "$f"
            echo "==> disabled autostart $f"
        done
    fi
fi
python3 -c "import gi; gi.require_version('Gtk','4.0'); gi.require_version('Adw','1'); from gi.repository import Adw; print('libadwaita', Adw.get_major_version(), Adw.get_minor_version())"
python3 -m py_compile /usr/bin/gnutux-welcome && rm -rf /usr/bin/__pycache__
