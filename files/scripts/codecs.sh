#!/usr/bin/env bash
# GNUTUX OS — full codecs from RPM Fusion, next to Fedora's *-free builds.
#
# RPM Fusion's libavcodec-freeworld needs exactly the FFmpeg version of Fedora's
# libavcodec-free. When RPM Fusion is a few days ahead, that version is still in
# Fedora's updates-testing: take FFmpeg's own packages (nothing else) from there
# rather than let every system update wait.
set -euo pipefail
PKGS=(libavcodec-freeworld gstreamer1-plugins-bad-freeworld gstreamer1-plugins-ugly libheif-freeworld)
if ! dnf5 -y install "${PKGS[@]}"; then
    echo "==> RPM Fusion is ahead of Fedora's updates: FFmpeg from updates-testing"
    only='ffmpeg*,libavcodec*,libavdevice*,libavfilter*,libavformat*,libavutil*,libpostproc*,libswresample*,libswscale*,openapv*'
    testing=(--enablerepo=updates-testing "--setopt=updates-testing.includepkgs=$only")
    mapfile -t have < <(rpm -qa --qf '%{NAME}\n' 'ffmpeg*' 'libav*-free' 'libsw*-free' 'libpostproc*-free' 'openapv*' | sort -u)
    dnf5 -y "${testing[@]}" upgrade "${have[@]}"
    dnf5 -y "${testing[@]}" install "${PKGS[@]}"
fi
rpm -q "${PKGS[@]}" libavcodec-free
dnf5 clean all
