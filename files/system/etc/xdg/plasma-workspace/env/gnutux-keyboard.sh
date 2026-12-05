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
    case ",$gnutux_layouts," in
        *,ara,*)
            # Arabic already chosen: add a Latin layout if it is the only one
            if [ "$gnutux_layouts" = ara ]; then
                gnutux_layouts="ara,us"
                gnutux_variants="${gnutux_variants},"
            fi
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
unset gnutux_kxkb gnutux_status gnutux_layouts gnutux_variants gnutux_n
