# GNUTUX OS: in Arabic, Western (Maghreb) digits 0123456789 by default, not ٠١٢٣٤٥٦٧٨٩.
# Qt formats numbers with LC_NUMERIC and dates/times with LC_TIME. Arabic formats
# of the Mashriq (ar_EG, ar_SA...) use Eastern digits; the Maghreb ones (ar_MA,
# ar_DZ, ar_TN) use Western digits. Sourced by Plasma at login, after it has set
# the locale: a format the user chose in System Settings > Region is kept.
_gnutux_digits() {
    for _var in LC_NUMERIC LC_TIME; do
        eval "_val=\${LC_ALL:-\${$_var:-\$LANG}}"
        case "$_val" in
            ar_MA*|ar_DZ*|ar_TN*) continue ;;
            ar_*) ;;
            *) continue ;;
        esac
        # set by the user in Region settings? keep it
        [ -n "$(kreadconfig6 --file plasma-localerc --group Formats --key "$_var" 2>/dev/null)" ] && continue
        export "$_var=ar_MA.UTF-8"
    done
    unset _var _val
}
[ -z "$LC_ALL" ] && _gnutux_digits
unset -f _gnutux_digits
