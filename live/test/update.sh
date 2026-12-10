#!/bin/bash
# GNUTUX OS update test (CI): what the GNUTUX Updater does, on the installed
# system and without an ISO. Two boots of the same disk:
#   update   look for an update, move to the other channel (a real download of a
#            signed image), then power off
#   updated  is the new system running, are the user's files there; go back to
#            the previous system
# The channel is in the file "channel" next to this script on the test disc.
exec > /dev/ttyS0 2>&1
step="$1"; want="$(cat /run/gtest/channel)"; [ "$want" = stable ] && tag=latest || tag=beta
for i in $(seq 1 150); do systemd-analyze >/dev/null 2>&1 && break; sleep 2; done
for i in $(seq 1 60); do curl -fsS -o /dev/null https://ghcr.io/v2/ -w '' 2>/dev/null; [ $? != 6 ] && break; sleep 2; done
echo "GNUTUX-UPDATE-BEGIN $step"
booted() { rpm-ostree status --json | python3 -c '
import json,sys
d=[x for x in json.load(sys.stdin)["deployments"] if x.get("booted")][0]
print(d["container-image-reference"], d["checksum"][:12])'; }
echo "booted: $(booted)"
if [ "$step" = update ]; then
    gnutux-updater --check; echo "check: exit $?"
    booted > /var/lib/gtest-before; echo keep > /var/home/gtest-file
    if timeout 2400 gnutux-updater --channel "$want"; then
        rpm-ostree status
        /usr/libexec/gnutux-update-check --json
        echo GNUTUX-UPDATE-OK
    fi
else
    echo "before: $(cat /var/lib/gtest-before)"
    rpm-ostree status
    echo "--- failed units"; systemctl --failed --no-legend
    if [[ "$(booted)" == *":$tag "* && "$(booted)" != "$(cat /var/lib/gtest-before)" && -f /var/home/gtest-file ]]; then
        # images older than the updater do not have it
        if command -v gnutux-updater; then gnutux-updater --rollback; else rpm-ostree rollback; fi &&
            rpm-ostree status | head -8 && echo GNUTUX-UPDATE-OK
    fi
fi
echo "GNUTUX-UPDATE-END"
systemctl poweroff
