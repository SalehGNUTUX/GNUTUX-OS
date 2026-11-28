#!/usr/bin/env bash
# GNUTUX OS — automatic updates.
# System: rpm-ostree downloads and prepares ("stages") the new image in the
# background; it becomes active on the next normal restart (no offline install
# at boot). Rollback stays available in the boot menu ("previous").
set -euo pipefail
CONF=/etc/rpm-ostreed.conf
[ -f "$CONF" ] || printf '[Daemon]\n' > "$CONF"
if grep -qE '^#?AutomaticUpdatePolicy=' "$CONF"; then
    sed -i -E 's|^#?AutomaticUpdatePolicy=.*|AutomaticUpdatePolicy=stage|' "$CONF"
else
    sed -i '/^\[Daemon\]/a AutomaticUpdatePolicy=stage' "$CONF"
fi
cat "$CONF"
