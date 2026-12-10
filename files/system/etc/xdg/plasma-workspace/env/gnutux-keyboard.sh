# GNUTUX OS — Arabic keyboard next to the one chosen at install time.
# Sourced by startplasma before Plasma starts, so it applies from the first
# session. Only runs when the user has no keyboard settings yet; afterwards
# System Settings > Keyboard is in charge. Switch layouts with Alt+Shift.
gnutux_kxkb="${XDG_CONFIG_HOME:-$HOME/.config}/kxkbrc"
# Repair the file earlier versions wrote when the system had no keyboard set:
# localectl prints "(unset)", which was taken for a layout name, and KDE then
# dropped the whole list (English only, Alt+Shift did nothing).
if [ -e "$gnutux_kxkb" ] && grep -q '^LayoutList=(unset)' "$gnutux_kxkb"; then
    rm -f "$gnutux_kxkb"
fi
if [ ! -e "$gnutux_kxkb" ]; then
    gnutux_status="$(localectl status 2>/dev/null)"
    gnutux_layouts="$(printf '%s\n' "$gnutux_status" | sed -n 's/^ *X11 Layout: *//p' | head -n1)"
    gnutux_variants="$(printf '%s\n' "$gnutux_status" | sed -n 's/^ *X11 Variant: *//p' | head -n1)"
    # "(unset)", "n/a": no keyboard chosen on this system
    case "$gnutux_layouts" in *'('*|*/*|'') gnutux_layouts=us; gnutux_variants= ;; esac
    case "$gnutux_variants" in *'('*|*/*) gnutux_variants= ;; esac
    # Arabic already chosen? Besides "ara" the installer offers country layouts
    # (Morocco: ma, Egypt: eg, ...), whose variants may be Latin, Tifinagh...
    gnutux_arabic=no
    gnutux_i=1
    for gnutux_l in $(printf '%s' "$gnutux_layouts" | tr ',' ' '); do
        gnutux_v="$(printf '%s,' "$gnutux_variants" | cut -d, -f"$gnutux_i")"
        case "$gnutux_l:$gnutux_v" in
            ara:*|eg:|iq:|ma:|sy:|dz:ar|pk:ara) gnutux_arabic=yes ;;
        esac
        gnutux_i=$((gnutux_i + 1))
    done
    case "$gnutux_arabic:$gnutux_layouts" in
        yes:*,*) ;;   # next to another layout: nothing to add
        yes:*)
            # Arabic only: add a Latin layout (passwords, commands, addresses)
            gnutux_layouts="${gnutux_layouts},us"
            gnutux_variants="${gnutux_variants},"
            ;;
        *)
            # one variant slot per existing layout, then an empty one for Arabic
            gnutux_n="$(printf '%s' "$gnutux_layouts" | tr -cd ',' | wc -c)"
            while [ "$(printf '%s' "$gnutux_variants" | tr -cd ',' | wc -c)" -lt "$gnutux_n" ]; do
                gnutux_variants="${gnutux_variants},"
            done
            gnutux_layouts="${gnutux_layouts},ara"
            gnutux_variants="${gnutux_variants},"
            ;;
    esac
    mkdir -p "$(dirname "$gnutux_kxkb")"
    cat > "$gnutux_kxkb" <<KXKB
[Layout]
DisplayNames=
LayoutList=${gnutux_layouts}
VariantList=${gnutux_variants}
Use=true
ResetOldOptions=true
Options=grp:alt_shift_toggle
KXKB
fi
unset gnutux_kxkb gnutux_status gnutux_layouts gnutux_variants gnutux_n gnutux_arabic gnutux_i gnutux_l gnutux_v
