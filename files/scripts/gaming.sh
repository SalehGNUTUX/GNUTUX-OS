#!/usr/bin/env bash
# GNUTUX OS — build-time gaming/Wine defaults.
# Windows programs (.exe/.msi/.lnk) open with Wine on double click; Bottles
# stays available from "Open with". Existing defaults in the file are kept.
set -euo pipefail
python3 - <<'PY'
import configparser, pathlib
p = pathlib.Path("/etc/xdg/mimeapps.list")
cp = configparser.RawConfigParser(strict=False, delimiters=("=",))
cp.optionxform = str
if p.exists():
    cp.read(p)
for sec in ("Default Applications", "Added Associations"):
    if not cp.has_section(sec):
        cp.add_section(sec)
for mime in ("application/x-ms-dos-executable", "application/x-msdownload",
             "application/vnd.microsoft.portable-executable", "application/x-msi",
             "application/x-ms-shortcut", "application/x-wine-extension-msp"):
    cp.set("Default Applications", mime, "wine.desktop")
    cp.set("Added Associations", mime, "wine.desktop;com.usebottles.bottles.desktop;")
p.parent.mkdir(parents=True, exist_ok=True)
with p.open("w") as f:
    cp.write(f, space_around_delimiters=False)
print(p.read_text())
PY
# Report what the image ships, for the build log.
rpm -q wine winetricks wine-dxvk || true
ls /usr/share/applications/wine.desktop
