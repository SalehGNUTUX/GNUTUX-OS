#!/usr/bin/env bash
# GNUTUX OS Lite — keep only Arabic, English and French, drop documentation and
# Plasma's stock wallpapers. The Standard and Pro editions keep every language.
set -euo pipefail

keep_lang() {  # C, ar*, en*, fr* (and the ar/en/fr variants such as ar_MA, en_GB, fr_CA)
    case "$1" in C|C.*|POSIX|ar|ar[_@.-]*|en|en[_@.-]*|fr|fr[_@.-]*) return 0 ;; esac
    return 1
}
size() { du -sm "$@" 2>/dev/null | awk '{s+=$1} END{print s+0 " MB"}'; }
echo "Before: locale $(size /usr/share/locale /usr/lib/locale), doc $(size /usr/share/doc), wallpapers $(size /usr/share/wallpapers)"

# 1. glibc: the three locales instead of all of them (locale-archive is ~230 MB)
if rpm -q glibc-all-langpacks >/dev/null 2>&1; then
    dnf5 -y install glibc-langpack-ar glibc-langpack-en glibc-langpack-fr
    dnf5 -y remove glibc-all-langpacks
fi
locale -a | grep -q '^ar_' && locale -a | grep -q '^fr_' && locale -a | grep -q '^en_US'

# 2. Program translations, Qt translations, translated man pages and help
for d in /usr/share/locale/*/ /usr/share/man/*/ /usr/share/help/*/; do
    d="${d%/}"; n="${d##*/}"
    case "$d" in /usr/share/man/man*) continue ;; esac
    keep_lang "$n" || rm -rf "$d"
done
for f in /usr/share/qt6/translations/*.qm; do
    n="${f##*/}"; n="${n%.qm}"; lang="${n#*_}"   # qtbase_ar, qt_help_fr ...
    lang="${lang##*_}"; keep_lang "$lang" || [ "$lang" = "$n" ] || rm -f "$f"
done
for f in /usr/lib64/firefox/langpacks/langpack-*@firefox.mozilla.org.xpi; do
    [ -e "$f" ] || continue
    n="${f##*/langpack-}"; n="${n%@*}"
    keep_lang "$n" || rm -f "$f"
done
# ibus emoji names in every language (~150 MB): keep ar, en, fr
for f in /usr/share/ibus/dicts/emoji-*.dict; do
    [ -e "$f" ] || continue
    n="${f##*/emoji-}"; n="${n%.dict}"
    keep_lang "$n" || rm -f "$f"
done

# 3. Documentation (licenses stay in /usr/share/licenses)
rm -rf /usr/share/doc/*

# 4. Wallpapers: the GNUTUX ones and Fedora's default (Plasma's fallback)
default="$(readlink /usr/share/wallpapers/Default 2>/dev/null || :)"
for d in /usr/share/wallpapers/*; do
    n="${d##*/}"
    case "$n" in GNUTUX*|Next|Default|Fedora|"$default") continue ;; esac
    rm -rf "$d"
done

echo "After: locale $(size /usr/share/locale /usr/lib/locale), doc $(size /usr/share/doc), wallpapers $(size /usr/share/wallpapers)"
