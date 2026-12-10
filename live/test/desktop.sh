#!/bin/bash
# GNUTUX OS desktop test (CI): the installed system as its user sees it. Skips the
# first-time setup, logs the test user in, and takes a picture of every desktop
# layout with its menu open (and a category opened by the pointer alone), of the
# dock under a window, of the store and of the updater.
exec > /dev/ttyS0 2>&1
U=tester
snap() { N=$((N + 1)); printf 'GNUTUX-SNAP %02d-%s\n' "$N" "$1"; sleep 4; }
mouse() { echo "GNUTUX-MOUSE $*"; sleep 2; }
run() { systemd-run --quiet --machine=$U@.host --user --collect "$@"; }          # in the user's session
ask() { systemd-run --quiet --machine=$U@.host --user --collect --pipe --wait "$@" 2>&1; }
for i in $(seq 1 150); do systemd-analyze >/dev/null 2>&1 && break; sleep 2; done
echo "GNUTUX-DESKTOP-BEGIN"
echo "system language before: $(cat /etc/locale.conf | tr '\n' ' ')"
touch /etc/plasma-setup-done
mkdir -p /etc/plasmalogin.conf.d
printf '[Autologin]\nUser=%s\nSession=plasma\nRelogin=true\n' $U | tee /etc/plasmalogin.conf.d/99-gtest.conf > /etc/plasmalogin.conf
systemctl stop plasma-setup.service 2>/dev/null
systemctl restart display-manager.service
for i in $(seq 1 90); do pgrep -u $U plasmashell >/dev/null && break; sleep 2; done
pgrep -u $U plasmashell >/dev/null || { echo "GNUTUX-DESKTOP-FAILED no desktop"; journalctl -b -u display-manager --no-pager | tail -20; snap failed; echo GNUTUX-DESKTOP-END; exit; }
sleep 40
tr '\0' '\n' < /proc/$(pgrep -u $U plasmashell | head -1)/environ | grep -E '^(LANG|LANGUAGE|LC_)'
snap desktop
pkill -u $U -f gnutux-welcome; sleep 3
for l in modern classic twin dock centered unity topbar; do
    ask plasma-apply-lookandfeel --apply org.gnutux.$l.desktop --resetLayout | tail -2; sleep 14
    mouse 500 300
    snap "$l"
    ask qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu; sleep 5
    snap "$l-menu"
    read -r a b < <(sed -n "s/^$l //p" /run/gtest/hover.txt)
    if [ -n "$b" ]; then mouse $a; mouse $b; sleep 2; snap "$l-hover"; fi
    ask qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu; sleep 3
    if [ "$l" = dock ]; then  # it must hide under a window, and come back
        run --unit=gtest-win dolphin; sleep 10
        ask qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "Window Maximize"; sleep 4
        snap dock-maximized-window
        ask qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut "Window Minimize"; sleep 4
        snap dock-window-gone
        systemctl --machine=$U@.host --user stop gtest-win
    fi
done
ask plasma-apply-lookandfeel --apply org.gnutux.modern.desktop --resetLayout | tail -2; sleep 10
run --unit=gtest-store gnutux-store; sleep 30; snap store; systemctl --machine=$U@.host --user stop gtest-store
run --unit=gtest-updater gnutux-updater; sleep 45; snap updater; systemctl --machine=$U@.host --user stop gtest-updater
ask gnutux-updater --check
echo "--- update parts already here: $(ostree refs --list ostree/container/blob | wc -l)"; ostree refs --list ostree/container/blob | head -2
echo "--- crashes"; coredumpctl --no-legend list 2>/dev/null | tail -5
echo "--- the desktop's errors"; journalctl -b _UID=$(id -u $U) -p err -o cat --no-pager | sort | uniq -c | sort -rn | head -15 | cut -c1-200
echo "GNUTUX-DESKTOP-OK"
echo "GNUTUX-DESKTOP-END"
systemctl poweroff
