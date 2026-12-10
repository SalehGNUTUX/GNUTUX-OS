#!/bin/bash
# GNUTUX OS desktop test (CI): the installed system as its user sees it. Skips the
# first-time setup, logs the test user in, and takes a picture of every desktop
# layout with its menu open (and a category opened by the pointer alone), of the
# dock under a window, of the store and of the updater.
exec > /dev/ttyS0 2>&1
U=tester
snap() { N=$((N + 1)); printf 'GNUTUX-SNAP %02d-%s\n' "$N" "$1"; sleep 4; }
mouse() { echo "GNUTUX-MOUSE $*"; sleep 2; }
# Commands run as the user, with the environment of their desktop
ask() { runuser -u $U -- env "${SESSION[@]}" timeout 60 "$@" 2>&1; }
run() { runuser -u $U -- env "${SESSION[@]}" setsid "$@" >/dev/null 2>&1 & }
bad() { FAILED=$((FAILED + 1)); echo "GNUTUX-DESKTOP-BAD $*"; }
FAILED=0
bus() { ask busctl --user call "$@" || bad "call $*"; }
for i in $(seq 1 150); do systemd-analyze >/dev/null 2>&1 && break; sleep 2; done
echo "GNUTUX-DESKTOP-BEGIN"
echo "system language before: $(cat /etc/locale.conf | tr '\n' ' ')"
grep -q '^LANG="\?ar_MA' /etc/locale.conf || bad "the country chosen in the installer (Morocco) was not kept"
journalctl -b -o cat --no-pager | grep -i "ordering cycle\|deleted to break" && bad "units that wait for each other"
touch /etc/plasma-setup-done
mkdir -p /etc/plasmalogin.conf.d
printf '[Autologin]\nUser=%s\nSession=plasma\nRelogin=true\n' $U | tee /etc/plasmalogin.conf.d/99-gtest.conf > /etc/plasmalogin.conf
systemctl stop plasma-setup.service 2>/dev/null
systemctl restart display-manager.service
for i in $(seq 1 90); do pgrep -u $U plasmashell >/dev/null && break; sleep 2; done
pgrep -u $U plasmashell >/dev/null || { echo "GNUTUX-DESKTOP-FAILED no desktop"; journalctl -b -u display-manager --no-pager | tail -20; snap failed; echo GNUTUX-DESKTOP-END; exit; }
sleep 40
mapfile -d '' -t SESSION < <(grep -zE '^(WAYLAND_DISPLAY|DISPLAY|XAUTHORITY|XDG_|DBUS_|KDE_|QT_|LANG|LC_|PATH=|HOME=)' /proc/$(pgrep -u $U plasmashell | head -1)/environ)
ask kwriteconfig6 --file kscreenlockerrc --group Daemon --key Autolock false
bus org.freedesktop.ScreenSaver /ScreenSaver org.kde.screensaver configure
tr '\0' '\n' < /proc/$(pgrep -u $U plasmashell | head -1)/environ | grep -E '^(LANG|LANGUAGE|LC_)'
snap desktop
pkill -u $U -f gnutux-welcome; sleep 3
for l in modern classic twin dock centered unity topbar; do
    ask plasma-apply-lookandfeel --apply org.gnutux.$l.desktop --resetLayout | tail -2; sleep 14
    now="$(ask kreadconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage)"
    [ "$now" = "org.gnutux.$l.desktop" ] || bad "layout $l was not applied (now: $now)"
    grep -hE '^(plugin|switchCategoryOnHover|applicationsDisplay|panelVisibility)=' /home/$U/.config/plasma-org.kde.plasma.desktop-appletsrc /home/$U/.config/plasmashellrc | grep -E 'kick|switch|applicationsD|Visib' | tr '\n' ' '; echo "<- $l"
    mouse 500 300
    snap "$l"
    bus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell activateLauncherMenu; sleep 5
    snap "$l-menu"
    # two categories, per thousand of the screen (Arabic, 1280x800): the second must open without a click
    read -r x1 y1 x2 y2 < <(sed -n "s/^$l //p" /run/gtest/hover.txt)
    if [ -n "$y2" ]; then mouse $x1 $y1; mouse $x2 $((y2 - 8)); mouse $((x2 + 4)) $y2; sleep 2; snap "$l-hover"; fi
    bus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell activateLauncherMenu; sleep 3
    if [ "$l" = dock ]; then  # it must hide under a window, and come back
        run dolphin; sleep 10; pgrep -u $U dolphin >/dev/null || bad "no window to cover the dock"
        bus org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component invokeShortcut s "Window Maximize"; sleep 4
        snap dock-maximized-window
        bus org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component invokeShortcut s "Window Minimize"; sleep 4
        snap dock-window-gone
        pkill -u $U dolphin; sleep 3
    fi
done
ask plasma-apply-lookandfeel --apply org.gnutux.modern.desktop --resetLayout | tail -2; sleep 10
run gnutux-store; sleep 30; snap store; pkill -u $U -f bin/gnutux-store || bad "the store was not running"
run gnutux-updater; sleep 45; snap updater; pkill -u $U -f bin/gnutux-updater || bad "the updater was not running"
ask gnutux-updater --check
echo "--- update parts already here: $(ostree refs --list ostree/container/blob | wc -l)"; ostree refs --list ostree/container/blob | head -2
for b in brave-browser firefox; do
    run $b --new-window about:blank; sleep 25; snap "$b"
    pkill -u $U -f "${b%-browser}" || bad "$b was not running"; sleep 4
done
echo "--- firefox language"; ls /usr/lib64/firefox/langpacks | grep -E "ar@|fr@" ; grep -rhs "intl.locale" /usr/lib64/firefox/defaults /usr/lib64/firefox/browser/defaults /etc/firefox; ls -R /etc/firefox 2>/dev/null | head; cat /etc/firefox/policies/policies.json 2>/dev/null
run firefox --new-window about:support; sleep 20; snap firefox-second-start; pkill -u $U -f firefox; sleep 4
ls /home/$U/.mozilla/extensions/*/ 2>/dev/null
grep -qs "langpack-ar@firefox" /home/$U/.config/mozilla/firefox/*/extensions.json || bad "Firefox did not take the Arabic language"
echo "--- hardware check"; journalctl -b _UID=$(id -u $U) -o cat --no-pager | grep -i "hwcheck\|grub-boot\|bootflag" | head; ask systemctl --user show gnutux-hwcheck.service -p Result -p ExecMainStatus -p TimeoutStartUSec
[ "$(ask systemctl --user show gnutux-hwcheck.service -P Result)" = success ] || bad "the hardware check did not run"
echo "--- restart button"  # the updater's own code: Plasma's prompt must appear
run python3 -c "import runpy; runpy.run_path('/usr/bin/gnutux-updater', run_name='test')['Updater'].restart()"; sleep 6; snap restart-prompt
echo "--- crashes"; coredumpctl --no-legend list 2>/dev/null | tail -5
echo "--- the desktop's errors"; journalctl -b _UID=$(id -u $U) -p err -o cat --no-pager | sort | uniq -c | sort -rn | head -15 | cut -c1-200
[ "$FAILED" = 0 ] && echo "GNUTUX-DESKTOP-OK"
echo "GNUTUX-DESKTOP-END"
systemctl poweroff
