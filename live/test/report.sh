#!/bin/bash
# GNUTUX OS install test (CI): report of the installed system's first boot, on
# the serial console. Handed over by test-install.yml; not part of the image.
exec > /dev/ttyS0 2>&1
for i in $(seq 1 150); do systemd-analyze >/run/sa 2>&1 && break; sleep 2; done
echo GNUTUX-INSTALLED-BEGIN
grep -E '^(PRETTY_NAME|IMAGE_VERSION|GNUTUX_CHANNEL)=' /usr/lib/os-release
cat /run/sa; [ -d /sys/firmware/efi ] && echo "firmware: UEFI" || echo "firmware: BIOS"
echo "cmdline: $(cat /proc/cmdline)"
rpm-ostree status
echo "--- storage"; findmnt -no SOURCE,FSTYPE,OPTIONS /sysroot; df -h /sysroot /boot | cat
echo "--- failed units"; systemctl --failed --no-legend
echo "--- SELinux: $(getenforce)"
echo "--- timers"; systemctl is-enabled rpm-ostreed-automatic.timer gnutux-flatpak-update.timer
echo "--- locale"; systemctl status --no-pager -n 5 gnutux-setup-locale-restore.service | tail -4; localectl status; cat /etc/locale.conf
echo "--- users"; awk -F: '$3>=1000 && $3<60000 {print $1, $3, $6}' /etc/passwd
echo "--- flatpaks"; flatpak list --system --app --columns=application 2>/dev/null
echo "--- apps"; for t in brave-browser firefox gnutux-store gnutux-welcome gmd-gui gt-stacer gt-salat photorec aria2c xorriso unsquashfs bsdtar mkfs.f2fs yt-dlp ffmpeg wget nmap waydroid wine; do
    printf '%-16s %s\n' "$t" "$(command -v $t || echo -)"; done
echo "--- links that point nowhere in /opt"; find /opt/ /var/opt -maxdepth 1 -xtype l 2>/dev/null
echo "--- mimeapps"; cat /etc/xdg/mimeapps.list
echo "--- splash"; journalctl -b -o cat --no-pager | grep -iE 'plymouth' | head -5; cat /etc/plymouth/plymouthd.conf /usr/share/plymouth/plymouthd.defaults 2>/dev/null | grep -i theme
echo "--- errors"; journalctl -b -p err -o short-monotonic --no-pager | head -30
echo "--- who is on the screen"; ps -eo user,comm | grep -E 'plasmalogin|sddm|plasma-setup|plasmashell|kwin' | sort | uniq -c
echo GNUTUX-INSTALLED-END
