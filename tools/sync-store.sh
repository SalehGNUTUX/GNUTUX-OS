#!/usr/bin/env bash
# GNUTUX OS: take the store from a copy of the GNUTUX-STORE project.
#   tools/sync-store.sh ../GNUTUX-STORE
# Copies its catalog and pictures to docs/store, renders the pages with this
# site's look (tools/store.json), and copies the desktop app into files/system.
set -euo pipefail
src="$(cd "${1:?usage: tools/sync-store.sh GNUTUX-STORE-FOLDER}" && pwd)"
cd "$(dirname "${BASH_SOURCE[0]}")/.."
python3 -c 'import json,sys; assert len(json.load(open(sys.argv[1]))["apps"]) > 10' "$src/docs/catalog.json"
PYTHONDONTWRITEBYTECODE=1 python3 -c 'import ast,sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' "$src/app/gnutux-store"
mkdir -p docs/store
rm -rf docs/store/media
cp -r "$src/docs/media" docs/store/media
cp "$src/docs/catalog.json" docs/store/catalog.json
PYTHONDONTWRITEBYTECODE=1 python3 "$src/tools/build.py" render --config tools/store.json
install -m 755 "$src/app/gnutux-store" files/system/usr/bin/gnutux-store
install -m 644 "$src/app/org.gnutux.Store.desktop" files/system/usr/share/applications/org.gnutux.Store.desktop
install -m 644 "$src/app/org.gnutux.Store.svg" files/system/usr/share/icons/hicolor/scalable/apps/org.gnutux.Store.svg
