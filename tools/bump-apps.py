#!/usr/bin/env python3
"""GNUTUX OS: move the apps baked into the image to their newest release.

    python3 tools/bump-apps.py          # rewrite files/scripts/external-apps.tsv
    python3 tools/bump-apps.py --check  # only say what is newer

For every line of external-apps.tsv (name, sha256, url of a GitHub release
RPM) the newest finished release (no draft, no pre-release) is looked up. When
it carries an x86_64 RPM, the file is downloaded, its SHA-256 computed here and
compared with the one GitHub publishes, and the line is rewritten. Anything
unexpected leaves the line as it is. Run by .github/workflows/update-apps.yml.
Needs a token (GH_TOKEN, GITHUB_TOKEN or `gh auth login`) only for the API's
higher request limit.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
# Baked into the image, and installed by the optional bundles (gnutux-bundle).
LISTS = (ROOT / "files" / "scripts" / "external-apps.tsv", ROOT / "files" / "system" / "usr" / "share" / "gnutux" / "optional-apps.tsv")
# Copies under a fixed name ("rumman-latest.noarch.rpm") and GNOME-only extras
# that some projects attach next to the versioned package.
EXTRA = re.compile(r"-latest[.-]|gnome-helper", re.I)
OTHER_CPU = re.compile(r"aarch64|arm64|armv|armhf|riscv|i386|i686|ppc64|s390", re.I)


def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not t:
        try:
            t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
        except OSError:
            t = ""
    return t


def api(path, tok):
    req = urllib.request.Request("https://api.github.com/" + path, headers={
        "User-Agent": "gnutux-os", "Accept": "application/vnd.github+json"})
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def newest_rpm(repo, tok, name=""):
    """(release tag, asset) of the newest finished release with an x86_64 RPM."""
    rels = [r for r in api(f"repos/{repo}/releases?per_page=20", tok) if not r["draft"] and not r["prerelease"]]
    for rel in sorted(rels, key=lambda r: r["published_at"], reverse=True):
        rpms = [a for a in rel["assets"] if a["name"].endswith(".rpm") and not a["name"].endswith(".src.rpm")
                and not OTHER_CPU.search(a["name"]) and a.get("state", "uploaded") == "uploaded"
                and not EXTRA.search(a["name"])]
        if len(rpms) > 1 and name:  # the package named in the list
            own = [a for a in rpms if re.match(re.escape(name) + r"-\d", a["name"], re.I)]
            rpms = own or rpms
        if len(rpms) == 1:
            return rel["tag_name"], rpms[0]
        if rpms:
            print(f"  {repo} {rel['tag_name']}: {len(rpms)} RPMs match, left alone")
            return None
    return None


def sha256_of(url):
    h = hashlib.sha256()
    req = urllib.request.Request(url, headers={"User-Agent": "gnutux-os"})
    with urllib.request.urlopen(req, timeout=120) as r:
        while chunk := r.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def main():
    check, tok, changed = "--check" in sys.argv, token(), []
    for LIST in LISTS:
        bump(LIST, check, tok, changed)
    finish(changed)


def bump(LIST, check, tok, changed):
    out, before = [], len(changed)
    for line in LIST.read_text(encoding="utf-8").splitlines():
        fields = line.split("\t")
        m = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/download/([^/]+)/", fields[2]) if len(fields) == 3 else None
        if line.startswith("#") or not m:
            out.append(line)
            continue
        name, _sha, url = fields
        try:
            found = newest_rpm(m.group(1), tok, name)
            if found and found[1]["browser_download_url"] != url:
                tag, asset = found
                print(f"{name}: {m.group(2)} -> {tag}")
                if not check:
                    sha = sha256_of(asset["browser_download_url"])
                    published = (asset.get("digest") or "").removeprefix("sha256:")
                    if published and published != sha:
                        raise ValueError("the file does not match GitHub's SHA-256")
                    line = "\t".join((name, sha, asset["browser_download_url"]))
                changed.append(f"{name} {tag}")
        except (OSError, ValueError, KeyError) as ex:
            print(f"::warning::{name}: {ex}; left as it is")
        out.append(line)
    if not check and len(changed) > before:
        LIST.write_text("\n".join(out) + "\n", encoding="utf-8")


def finish(changed):
    print("changed: " + ", ".join(changed) if changed else "every app is at its newest release")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={', '.join(changed)}\n")


if __name__ == "__main__":
    main()
