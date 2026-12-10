#!/bin/bash
# GNUTUX OS install test (CI): after a failed installation, what the target
# looks like and why systemd-tmpfiles fails there. Run by drive.py.
R=/mnt/sysroot
export SYSTEMD_LOG_TARGET=console SYSTEMD_LOG_COLOR=0
rpm -q systemd kernel-core anaconda-core
echo "== messages of the installer's own runs"
journalctl -b -t systemd-tmpfiles -o cat --no-pager | sort | uniq -c | tail -20
if [ -d $R/usr ]; then
    echo "== target"; namei -om $R/var/home; ls -lanZ $R/var
    grep -rnE '^[^#]*[[:space:]]/(var/)?home' $R/usr/lib/tmpfiles.d $R/etc/tmpfiles.d
    echo "== by hand"; SYSTEMD_LOG_LEVEL=debug systemd-tmpfiles --create --boot --root=$R --prefix=/var/home 2>&1 | tail -40
    echo "exit ${PIPESTATUS[0]}"
    echo "== the same in an empty folder"
    mkdir -p /tmp/r/usr/lib/tmpfiles.d /tmp/r/etc /tmp/r/var
    cp $R/usr/lib/tmpfiles.d/rpm-ostree-0-integration.conf /tmp/r/usr/lib/tmpfiles.d/
    cp $R/etc/passwd $R/etc/group /tmp/r/etc/
    systemd-tmpfiles --create --boot --root=/tmp/r --prefix=/var/home 2>&1 | tail; echo "exit ${PIPESTATUS[0]}"
fi
