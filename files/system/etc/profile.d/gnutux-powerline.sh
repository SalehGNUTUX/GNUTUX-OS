# GNUTUX OS: Powerline prompt in interactive bash (Konsole and other terminals).
# Turn it off for one user with:  touch ~/.config/gnutux/no-powerline
if [ -n "${BASH_VERSION:-}" ] && [[ $- == *i* ]] && [ "${TERM:-dumb}" != dumb ] \
   && [ -f /usr/share/powerline/bash/powerline.sh ] && command -v powerline-daemon >/dev/null 2>&1 \
   && [ ! -e "${XDG_CONFIG_HOME:-$HOME/.config}/gnutux/no-powerline" ]; then
    powerline-daemon -q 2>/dev/null
    POWERLINE_BASH_CONTINUATION=1
    POWERLINE_BASH_SELECT=1
    . /usr/share/powerline/bash/powerline.sh
fi
