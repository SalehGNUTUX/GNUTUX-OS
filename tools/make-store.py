#!/usr/bin/env python3
"""GNUTUX OS: the GNUTUX app store (catalog + web pages), built from GitHub.

    python3 tools/make-store.py            # fetch from GitHub, then render
    python3 tools/make-store.py fetch      # docs/store/catalog.json + docs/store/media/
    python3 tools/make-store.py render     # docs/store/index.html, docs/en/store/index.html

Fetch needs a GitHub token (GH_TOKEN or GITHUB_TOKEN, else `gh auth token`) and
Pillow; segno (optional) adds a QR code for Android downloads.

Which projects are listed:
  - public repositories of the owner only: a repository that is deleted or
    made private disappears at the next update, with its pictures;
  - archived repositories, and those with the topic "gnutux-hide", are hidden;
  - a fork is listed only when it carries commits of the owner (or has the
    topic "gnutux-store"): untouched forks stay out.
Details are detected (kind of app from the release files, icon, screenshots,
category, and the web version: a Pages folder with its own index.html and
web-app manifest); tools/store-overrides.json, then a gnutux.json file in the
repository (the project's own, so the freshest), win over what is detected.
"""
from pathlib import Path
import datetime
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "store"
MEDIA = OUT / "media"
CATALOG = OUT / "catalog.json"
OVERRIDES = ROOT / "tools" / "store-overrides.json"
OWNER = "SalehGNUTUX"
SITE = "https://salehgnutux.github.io/GNUTUX-OS/"

CATEGORIES = [  # order of the sections on the page
    ("islamic", "إسلاميات وقرآن", "Islamic & Quran"),
    ("education", "تعليم وأطفال", "Learning & kids"),
    ("media", "وسائط وتنزيل", "Media & downloads"),
    ("productivity", "إنتاجية وأعمال", "Productivity & business"),
    ("internet", "إنترنت ومواقع", "Internet & websites"),
    ("network", "شبكات", "Networking"),
    ("system", "أدوات النظام", "System tools"),
    ("utilities", "أدوات متنوعة", "Utilities"),
]
KEYWORDS = [  # fallback for new projects without a category
    ("islamic", r"quran|qur'an|salat|prayer|muslim|islam|hisn|zakat|dhikr|dikr|adhkar|قرآن|القرآن|صلاة|إسلام|مسلم|زكاة|ذكر|أذكار"),
    ("education", r"kids|child|learn|educat|school|أطفال|الطفل|تعليم"),
    ("media", r"media|download|video|audio|radio|music|convert|وسائط|تنزيل|فيديو|صوت|إذاع"),
    ("network", r"network|wifi|bluetooth|\bip\b|شبكة|الشبكة"),
    ("system", r"system|grub|package|terminal|disk|usb|boot|kernel|نظام|الطرفية|حزم|أقراص"),
    ("productivity", r"markdown|editor|pos\b|finance|invoice|notes|محرر|مالية|بيع"),
    ("internet", r"social|blog|news|site|web|fediverse|مدونة|موقع|أخبار|تواصل"),
]
PLATFORMS = [  # id, Arabic, English
    ("desktop", "لينكس", "Linux"),
    ("android", "أندرويد", "Android"),
    ("web", "ويب", "Web"),
    ("cli", "الطرفية", "Terminal"),
]
ASSET_KINDS = [  # suffix, kind, platform
    (".apk", "apk", "android"), (".appimage", "appimage", "desktop"), (".deb", "deb", "desktop"),
    (".rpm", "rpm", "desktop"), (".flatpak", "flatpak", "desktop"), (".flatpakref", "flatpak", "desktop"),
    (".snap", "snap", "desktop"), (".exe", "windows", None), (".msi", "windows", None), (".dmg", "mac", None),
]
IMG = re.compile(r"\.(png|webp|jpe?g|svg)$", re.I)
SKIP = re.compile(r"(^|/)(node_modules|vendor|\.git|tests?|third[-_]party|dist-electron|\.github)/", re.I)
SHOTS = re.compile(r"(^|/)(screenshots?|phonescreenshots|teninchscreenshots|seveninchscreenshots|screens|captures|لقطات[^/]*)/", re.I)


# --------------------------------------------------------------------- GitHub
def token():
    t = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not t:
        t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
    if not t:
        sys.exit("make-store: no GitHub token (GH_TOKEN, GITHUB_TOKEN or `gh auth login`)")
    return t


TOKEN = None


def get(url, raw=False):
    if not url.startswith("http"):
        url = "https://api.github.com/" + url
    req = urllib.request.Request(url, headers={"User-Agent": "gnutux-store"})
    if "api.github.com" in url:
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
        if raw:
            return body
        return json.loads(body), r.headers.get("Link", "")


def api(path):
    return get(path)[0]


def api_all(path):
    out, url = [], path
    while url:
        data, link = get(url)
        out += data
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = m.group(1) if m else None
    return out


MANIFESTS = ("manifest.json", "manifest.webmanifest", "site.webmanifest")
WORKERS = ("sw.js", "service-worker.js")


def web_app_url(files, pages):
    """The web version of a project whose site is a presentation page.

    Every folder of the Pages site (the branch root, or docs/) that holds a
    runnable web app is a candidate: its own index.html next to a web-app
    manifest or a service worker (source folders such as src/, public/ and
    node_modules/ are left out). The project page decides among them: a
    candidate it links to wins; among several, the newest version
    (GT-MARKDAWIN-v3.0 over v2.0) and the built copy (dist/). Without such a
    link, a folder named web, app or pwa, then the newest version."""
    if not pages:
        return ""
    apps = set()
    for prefix in ("", "docs/"):
        for p in files:
            if not p.startswith(prefix) or not p.endswith("/index.html"):
                continue
            d = p[len(prefix):-len("/index.html")]
            if not d or re.search(r"(^|/)(src|public|node_modules|assets)(/|$)", d):
                continue
            if any(f"{prefix}{d}/{m}" in files for m in MANIFESTS + WORKERS):
                apps.add(d)
    if not apps:
        return ""

    def rank(d):
        version = tuple(int(n) for n in re.findall(r"\d+", d))
        return (version, d.endswith("dist") or "/dist" in d)

    try:
        front = get(pages, raw=True).decode("utf-8", "replace")
    except (urllib.error.URLError, OSError, ValueError):
        front = ""
    linked = set()
    for href in re.findall(r"""href=["']([^"'#?]+)""", front):
        url = urllib.parse.urljoin(pages, href.strip())
        if not url.startswith(pages):
            continue
        d = url[len(pages):]
        d = re.sub(r"(^|/)index\.html?$", "", d).strip("/")
        if d in apps:
            linked.add(d)
    if linked:
        return pages + max(linked, key=rank) + "/"
    named = [d for d in apps if d.split("/")[0].lower() in ("web", "app", "pwa")]
    return pages + max(named or apps, key=rank) + "/"


def split_bilingual(text):
    """'Arabic text / English text' -> (ar, en); otherwise (text, text)."""
    parts = [s.strip() for s in text.split(" / ")]
    if len(parts) == 2 and re.search(r"[\u0600-\u06FF]", parts[0]) and not re.search(r"[\u0600-\u06FF]", parts[1]):
        return parts[0], parts[1]
    return text.strip(), text.strip()


def raw_file(repo, ref, path):
    q = urllib.parse.quote(path)
    return get(f"https://raw.githubusercontent.com/{OWNER}/{repo}/{ref}/{q}", raw=True)


def fork_is_ours(r):
    """A fork counts as ours only when it carries the owner's commits."""
    if "gnutux-store" in r.get("topics", []):
        return True
    full = api(f"repos/{OWNER}/{r['name']}")
    parent = full.get("parent") or {}
    try:
        cmp = api(f"repos/{parent['full_name']}/compare/{parent['default_branch']}..."
                  f"{OWNER}:{r['default_branch']}")
        return cmp.get("ahead_by", 0) > 0
    except (urllib.error.HTTPError, KeyError):
        # no common history (re-uploaded fork): any commit by the owner?
        try:
            return bool(api(f"repos/{OWNER}/{r['name']}/commits?author={OWNER}&per_page=1"))
        except urllib.error.HTTPError:
            return False


# ------------------------------------------------------------------ detection
def declared_icon(files, repo, site):
    """The icon the project itself names on its own site: the largest icon of
    its web-app manifest, else apple-touch-icon, else <link rel="icon"> (not a
    .ico). It is what the author chose, so it beats any guess from file names
    (GT-NEWSTECH has an older, simpler SVG next to its real PNG logo). The URL
    is mapped back to the file in the repository (site root, docs/ or public/);
    None when the site names nothing found there."""
    if not site:
        return None
    try:
        page = get(site, raw=True).decode("utf-8", "replace")
    except (urllib.error.URLError, OSError, ValueError):
        return None

    def to_path(url):
        path = urllib.parse.urlparse(urllib.parse.urljoin(site, url)).path
        path = urllib.parse.unquote(path).lstrip("/")
        if path.lower().startswith(repo.lower() + "/"):
            path = path[len(repo) + 1:]
        for p in (path, "docs/" + path, "public/" + path):
            if p in files and IMG.search(p) and not p.lower().endswith(".ico"):
                return p
        return None

    def size_of(sizes):
        nums = [int(n) for n in re.findall(r"(\d+)x\d+", sizes or "")]
        return max(nums) if nums else 0

    links = []  # (rank, size, href)
    for tag in re.findall(r"<link\b[^>]*>", page, re.I):
        rel = (re.search(r"""rel=["']([^"']+)""", tag, re.I) or [None, ""])[1].lower()
        href = (re.search(r"""href=["']([^"']+)""", tag, re.I) or [None, ""])[1]
        if not href:
            continue
        if "manifest" in rel:
            try:
                man_url = urllib.parse.urljoin(site, href)
                man = json.loads(get(man_url, raw=True))
                for ic in man.get("icons", []):
                    if "monochrome" not in (ic.get("purpose") or ""):
                        links.append((3, size_of(ic.get("sizes")), urllib.parse.urljoin(man_url, ic.get("src", ""))))
            except (urllib.error.URLError, OSError, ValueError, AttributeError):
                pass
        elif "apple-touch-icon" in rel:
            links.append((2, size_of(re.search(r"""sizes=["']([^"']+)""", tag, re.I) and
                                     re.search(r"""sizes=["']([^"']+)""", tag, re.I)[1]), href))
        elif re.search(r"(^|\s)icon(\s|$)", rel):
            links.append((1, size_of(re.search(r"""sizes=["']([^"']+)""", tag, re.I) and
                                     re.search(r"""sizes=["']([^"']+)""", tag, re.I)[1]), href))
    for _rank, _size, href in sorted(links, reverse=True):
        p = to_path(href)
        if p:
            return p
    return None


def pick_icon(files, repo):
    best, best_score = None, -999
    own = re.sub(r"[^a-z0-9]", "", repo.lower())
    for p, size in files.items():
        if SKIP.search(p) or not IMG.search(p) or size > 5_000_000 or SHOTS.search(p):
            continue
        base = p.rsplit("/", 1)[-1].lower()
        stem = re.sub(r"[^a-z0-9]", "", base.rsplit(".", 1)[0])
        score = None
        if re.match(r"(logo|icon|app[-_]?icon|appicon)([-_.@]|$)", base):
            score = 50
        elif re.search(r"(icon|logo)", base) or (own and stem.startswith(own)):
            score = 45  # gmd-icon.png, gt-zakat-logo.png, gt-stacer.png
        if re.search(r"/hicolor/(256x256|512x512|scalable)/apps/", p) and score is None:
            score = 45
        if score is not None and "gui" in base:
            score += 3
        if re.search(r"fastlane/metadata/android/[^/]+/images/icon\.", p):
            score = 85
        if re.search(r"mipmap-xxxhdpi/ic_launcher(_round)?\.(png|webp)$", p):
            score = 70
        if score is None:
            continue
        if re.search(r"(512|256|192)", p):
            score += 12
        if re.search(r"(^|[^0-9])(16|22|24|32|48|64)(x|px|\.|$)", base):
            score -= 30
        if "favicon" in base or "tray" in base or "mono" in base:
            score -= 25
        if base.endswith(".svg"):
            score += 6
        score -= 3 * p.count("/")
        if score > best_score:
            best, best_score = p, score
    return best


def pick_shots(files, limit=4):
    cands = []
    for p, size in files.items():
        if SKIP.search(p) or not IMG.search(p) or p.lower().endswith(".svg") or size > 8_000_000:
            continue
        base = p.rsplit("/", 1)[-1].lower()
        top = p.count("/") <= 1 and re.match(r"(screenshot|preview|demo)[^/]*$", base)
        if SHOTS.search(p) or top:
            # Android store screenshots: one language only, English first
            order = (0 if "/en-us/" in p.lower() else 1 if "fastlane" not in p else 2, p)
            cands.append(order)
    seen_lang = None
    out = []
    for _, p in sorted(cands):
        m = re.search(r"fastlane/metadata/android/([^/]+)/", p)
        if m:
            seen_lang = seen_lang or m.group(1)
            if m.group(1) != seen_lang:
                continue
        out.append(p)
        if len(out) == limit:
            break
    return out


def category_of(r, text):
    for cat, rx in KEYWORDS:
        if re.search(rx, text, re.I):
            return cat
    return "utilities"


def latest_release(name):
    try:
        rels = api(f"repos/{OWNER}/{name}/releases?per_page=10")
    except urllib.error.HTTPError:
        return None
    for rel in rels:
        if not rel.get("draft"):
            return rel
    return None


def release_assets(rel):
    sums = {}
    for a in rel.get("assets", []):
        n = a["name"].lower()
        if (n.endswith(".sha256") or "sha256sum" in n) and a["size"] < 100_000:
            try:
                txt = get(a["browser_download_url"], raw=True).decode("utf-8", "replace")
                for line in txt.splitlines():
                    m = re.match(r"([0-9a-f]{64})\s+\*?(\S+)", line.strip())
                    if m:
                        sums[Path(m.group(2)).name] = m.group(1)
            except (urllib.error.URLError, OSError):
                pass
    out = []
    for a in rel.get("assets", []):
        n = a["name"].lower()
        for suf, kind, plat in ASSET_KINDS:
            if n.endswith(suf):
                digest = (a.get("digest") or "").removeprefix("sha256:") or sums.get(a["name"], "")
                out.append({"kind": kind, "platform": plat, "name": a["name"], "url": a["browser_download_url"],
                            "size": a["size"], "sha256": digest})
                break
    # debug/unsigned test builds only when there is nothing else of that kind
    def test_build(n):
        return bool(re.search(r"debug|unsigned", n, re.I))
    out = [a for a in out if not test_build(a["name"])
           or not any(b["kind"] == a["kind"] and not test_build(b["name"]) for b in out)]
    for a in out:
        m = re.search(r"(arm64-v8a|armeabi-v7a|aarch64|arm64|armv7l|armv7|armhf|x86_64|amd64|i386|x86|universal)", a["name"], re.I)
        a["arch"] = m.group(1) if m else ""
    return out


# --------------------------------------------------------------------- images
def save_image(data, src, dest_stem, max_w, max_h):
    """Store a picture as WebP (SVG kept as is); returns the file name."""
    if src.lower().endswith(".svg"):
        if len(data) > 300_000 or b"<script" in data.lower():
            return None
        name = dest_stem.name + ".svg"
        (dest_stem.parent / name).write_bytes(data)
        return name
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    im = im.convert("RGBA") if im.mode in ("P", "LA", "RGBA") or "transparency" in im.info else im.convert("RGB")
    im.thumbnail((max_w, max_h), Image.LANCZOS)
    name = dest_stem.name + ".webp"
    im.save(dest_stem.parent / name, "WEBP", quality=80, method=6)
    return name


def qr_svg(url, dest):
    try:
        import segno
    except ImportError:
        return None
    segno.make(url, error="m").save(str(dest), kind="svg", scale=6, border=2, dark="#120E05", light="#F1E9D2")
    return dest.name


# ---------------------------------------------------------------------- fetch
def fetch():
    global TOKEN
    TOKEN = token()
    old = {}
    if CATALOG.exists():
        old = {a["id"]: a for a in json.loads(CATALOG.read_text(encoding="utf-8"))["apps"]}
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    repos = api_all(f"users/{OWNER}/repos?per_page=100&type=owner")
    apps = []
    for r in sorted(repos, key=lambda r: r["name"].lower()):
        name = r["name"]
        if r.get("private") or r.get("archived") or "gnutux-hide" in r.get("topics", []):
            continue
        if r.get("fork") and not fork_is_ours(r):
            continue
        ref = r["default_branch"]
        try:
            tree = api(f"repos/{OWNER}/{name}/git/trees/{ref}?recursive=1").get("tree", [])
        except urllib.error.HTTPError:  # empty repository
            continue
        files = {t["path"]: t.get("size", 0) for t in tree if t["type"] == "blob"}
        blob = {t["path"]: t["sha"] for t in tree if t["type"] == "blob"}
        manifest = {}
        if "gnutux.json" in files:
            try:
                manifest = json.loads(raw_file(name, ref, "gnutux.json"))
            except (ValueError, urllib.error.URLError):
                print(f"  {name}: gnutux.json is not valid JSON, ignored")
        # the project's own gnutux.json is the freshest, so it wins over the overrides file
        ov = {**overrides.get(name, {}), **manifest}
        if ov.get("hide"):
            continue
        print("==>", name)

        rel = latest_release(name)
        assets = release_assets(rel) if rel else []
        kinds = {a["kind"] for a in assets}
        pages = f"https://{OWNER.lower()}.github.io/{name}/" if r.get("has_pages") else ""
        home = (r.get("homepage") or "").strip()
        home = home if home.startswith("https://") else ""
        pwa = any(re.fullmatch(r"(public/|src/|app/)?(manifest\.json|manifest\.webmanifest|site\.webmanifest)", p)
                  for p in files) and any(re.search(r"(^|/)(sw|service-worker)\.js$", p) for p in files)
        android = "apk" in kinds or any(p.endswith("AndroidManifest.xml") for p in files) \
            or any(p.startswith("fastlane/metadata/android/") for p in files)
        desktop = bool(kinds & {"appimage", "deb", "rpm", "flatpak", "snap"})
        cli = r.get("language") == "Shell" and not desktop and not android
        app_url = web_app_url(files, home or pages) if not pwa else ""
        web_url = ov.get("web") or app_url or home or pages
        web = bool(web_url) and (pwa or bool(ov.get("web") or app_url) or not (desktop or android or cli))
        plats = ov.get("platforms") or [p for p, on in
                                         (("desktop", desktop), ("android", android), ("web", web), ("cli", cli)) if on]
        text = " ".join([name, r.get("description") or "", " ".join(r.get("topics", []))])

        # pictures: download only what changed since the last run
        d = MEDIA / name.lower()
        d.mkdir(parents=True, exist_ok=True)
        prev = old.get(name, {})
        keep = set()
        icon_src = ov.get("icon") or declared_icon(files, name, pages) or pick_icon(files, name)
        icon = None
        if icon_src and icon_src in blob:
            if prev.get("icon_src") == [icon_src, blob[icon_src]] and prev.get("icon") and (OUT / prev["icon"]).exists():
                icon = prev["icon"]
            else:
                try:
                    f = save_image(raw_file(name, ref, icon_src), icon_src, d / "icon", 192, 192)
                    icon = f"media/{name.lower()}/{f}" if f else None
                except Exception as ex:  # noqa: BLE001 - a broken picture must not stop the store
                    print(f"  icon {icon_src}: {ex}")
        if icon:
            keep.add(Path(icon).name)
        shot_srcs = ov.get("screenshots") or pick_shots(files)
        shots, shot_src = [], []
        prev_map = dict(zip([tuple(s) for s in prev.get("shot_src", [])], prev.get("shots", [])))
        for i, sp in enumerate(s for s in shot_srcs if s in blob):
            key = (sp, blob[sp])
            if key in prev_map and (OUT / prev_map[key]).exists():
                shots.append(prev_map[key])
            else:
                try:
                    f = save_image(raw_file(name, ref, sp), sp, d / f"shot{i + 1}", 1100, 900)
                except Exception as ex:  # noqa: BLE001
                    print(f"  shot {sp}: {ex}")
                    continue
                if not f:
                    continue
                shots.append(f"media/{name.lower()}/{f}")
            shot_src.append(list(key))
            keep.add(Path(shots[-1]).name)
        apk = next((a for a in assets if a["kind"] == "apk"), None)
        qr = None
        if apk:
            q = qr_svg(apk["url"], d / "qr.svg")
            if q:
                qr = f"media/{name.lower()}/{q}"
                keep.add(q)
        for f in d.iterdir():  # pictures no longer used
            if f.name not in keep:
                f.unlink()

        desc_ar, desc_en = split_bilingual(r.get("description") or "")
        apps.append({
            "id": name,
            "name": {"ar": ov.get("name", {}).get("ar") or name, "en": ov.get("name", {}).get("en") or name},
            "desc": {"ar": ov.get("desc", {}).get("ar") or desc_ar, "en": ov.get("desc", {}).get("en") or desc_en},
            "category": ov.get("category") or category_of(r, text),
            "platforms": plats,
            "repo": r["html_url"],
            "web": web_url if "web" in plats else "",
            "page": (home or pages) if (home or pages) != web_url or "web" not in plats else "",
            "icon": icon, "icon_src": [icon_src, blob[icon_src]] if icon else None,
            "shots": shots, "shot_src": shot_src,
            "qr": qr,
            "version": (rel or {}).get("tag_name", ""),
            "released": ((rel or {}).get("published_at") or "")[:10],
            "updated": (r.get("pushed_at") or "")[:10],
            "license": (r.get("license") or {}).get("spdx_id") or "",
            "language": r.get("language") or "",
            "stars": r.get("stargazers_count", 0),
            "fork": bool(r.get("fork")),
            "assets": assets,
        })

    # projects gone from GitHub (deleted, private, hidden): drop their pictures
    ids = {a["id"].lower() for a in apps}
    if MEDIA.exists():
        for d in MEDIA.iterdir():
            if d.is_dir() and d.name not in ids:
                print("  removed:", d.name)
                shutil.rmtree(d)
    apps.sort(key=lambda a: a["updated"], reverse=True)
    data = {"owner": OWNER, "apps": apps}
    # keep the old date when nothing changed, so the file (and git) stay quiet
    oldfull = json.loads(CATALOG.read_text(encoding="utf-8")) if CATALOG.exists() else {}
    same = {k: v for k, v in oldfull.items() if k != "generated"} == data
    data = {"generated": oldfull.get("generated") if same else
            datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), **data}
    OUT.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"catalog: {len(apps)} apps")


# --------------------------------------------------------------------- render
T = {
    "ar": {"dir": "rtl", "title": "متجر GNUTUX", "root": "../", "media": "", "other": ("English", "../en/store/"),
           "site": "الموقع", "wiki": "الويكي", "store": "المتجر",
           "sub": "كل مشاريع GNUTUX الحرة في مكان واحد: برامج لينكس، وتطبيقات الهاتف، وتطبيقات الويب والمواقع، وأدوات الطرفية.",
           "search": "ابحث عن تطبيق…", "all": "الكل", "apps": "تطبيقاً", "empty": "لا يوجد تطبيق يطابق بحثك.",
           "download": "تنزيل", "open": "افتح", "source": "الشيفرة المصدرية", "page": "صفحة المشروع",
           "version": "الإصدار", "updated": "آخر تحديث", "license": "الرخصة", "close": "إغلاق",
           "scan": "امسح الرمز بهاتفك لتنزيل التطبيق", "sha": "بصمات SHA-256 للتحقق من الملفات", "copy": "نسخ", "copied": "نُسخ ✓",
           "cli_hint": "أداة طرفية: تعليمات التثبيت في صفحة المشروع على GitHub.",
           "on_os": "على نظام GNUTUX OS تجد كثيراً من هذه البرامج جاهزة، وغيرها بنقرة من برنامج الترحيب.",
           "gen": "حُدّثت القائمة تلقائياً من GitHub في", "fork": "نسخة معدّلة من مشروع آخر",
           "kinds": {"apk": "APK", "appimage": "AppImage", "deb": "DEB", "rpm": "RPM", "flatpak": "Flatpak",
                     "snap": "Snap", "windows": "ويندوز", "mac": "ماك"},
           "sys": "نظامك:", "fams": {"deb": "ديبيان / أوبونتو / مينت", "rpm": "فيدورا / أوبن سوزي",
                                     "atomic": "GNUTUX OS / نظام ذرّي", "other": "توزيعة أخرى"},
           "best": "الأنسب لنظامك"},
    "en": {"dir": "ltr", "title": "GNUTUX Store", "root": "../../", "media": "../../store/", "other": ("العربية", "../../store/"),
           "site": "Website", "wiki": "Wiki", "store": "Store",
           "sub": "Every free GNUTUX project in one place: Linux apps, phone apps, web apps and websites, and terminal tools.",
           "search": "Search apps…", "all": "All", "apps": "apps", "empty": "No app matches your search.",
           "download": "Download", "open": "Open", "source": "Source code", "page": "Project page",
           "version": "Version", "updated": "Updated", "license": "License", "close": "Close",
           "scan": "Scan the code with your phone to download the app", "sha": "SHA-256 checksums to verify the files", "copy": "Copy", "copied": "Copied ✓",
           "cli_hint": "A terminal tool: install instructions are on its GitHub page.",
           "on_os": "On GNUTUX OS many of these apps come ready, and others are one click away in the welcome app.",
           "gen": "List updated automatically from GitHub on", "fork": "Modified version of another project",
           "kinds": {"apk": "APK", "appimage": "AppImage", "deb": "DEB", "rpm": "RPM", "flatpak": "Flatpak",
                     "snap": "Snap", "windows": "Windows", "mac": "macOS"},
           "sys": "Your system:", "fams": {"deb": "Debian / Ubuntu / Mint", "rpm": "Fedora / openSUSE",
                                           "atomic": "GNUTUX OS / atomic", "other": "Other distribution"},
           "best": "Best for your system"},
}

# Font Awesome Free icons (tools/fa.py), the same set as the main site.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fa import fa  # noqa: E402

ICONS = {"desktop": ("linux", "brands"), "android": ("android", "brands"), "web": ("globe", "solid"),
         "cli": ("terminal", "solid"), "all": ("table-cells-large", "solid"), "search": ("magnifying-glass", "solid")}


def svg(name, cls="ic"):
    n, style = ICONS[name]
    return fa(n, style, cls)


def e(s):
    return html.escape(str(s), quote=True)


def letter_icon(name):
    s = re.sub(r"^(GT[-_ ]|gt[-_])", "", name).strip() or name
    return s[0].upper()


def render_page(k, data):
    t = T[k]
    apps = data["apps"]
    plat_name = {p: (ar if k == "ar" else en) for p, ar, en in PLATFORMS}
    cats = [(c, ar if k == "ar" else en) for c, ar, en in CATEGORIES]
    counts = {p: sum(p in a["platforms"] for a in apps) for p, *_ in PLATFORMS}

    def card(a):
        icon = (f'<img src="{e(t["media"] + a["icon"])}" alt="" loading="lazy">' if a["icon"]
                else f'<span class="letter">{e(letter_icon(a["name"]["en"]))}</span>')
        badges = "".join(f'<span class="pl" title="{e(plat_name[p])}">{svg(p)}{e(plat_name[p])}</span>'
                         for p in a["platforms"])
        q = " ".join([a["id"], a["name"]["ar"], a["name"]["en"], a["desc"]["ar"], a["desc"]["en"]]).lower()
        return (f'<button type="button" class="app" data-id="{e(a["id"])}" data-plat="{e(" ".join(a["platforms"]))}" '
                f'data-q="{e(q)}"><span class="ico">{icon}</span><span class="txt"><b>{e(a["name"][k])}</b>'
                f'<span class="desc">{e(a["desc"][k])}</span><span class="pls">{badges}</span></span></button>')

    sections = []
    for c, label in cats:
        items = [a for a in apps if a["category"] == c]
        if items:
            sections.append(f'<section class="cat" data-cat="{c}"><h2>{e(label)} <span class="n">{len(items)}</span></h2>'
                            f'<div class="st-grid">{"".join(card(a) for a in items)}</div></section>')
    plat_chips = [f'<button type="button" class="chip on" data-plat="all">{svg("all")}{e(t["all"])} '
                  f'<span class="n">{len(apps)}</span></button>']
    plat_chips += [f'<button type="button" class="chip" data-plat="{p}">{svg(p)}{e(plat_name[p])} '
                   f'<span class="n">{counts[p]}</span></button>' for p, *_ in PLATFORMS if counts[p]]
    cat_chips = [f'<button type="button" class="chip on" data-cat="all">{e(t["all"])}</button>']
    cat_chips += [f'<button type="button" class="chip" data-cat="{c}">{e(label)}</button>'
                  for c, label in cats if any(a["category"] == c for a in apps)]

    public = [{key: a[key] for key in ("id", "name", "desc", "platforms", "repo", "web", "page", "icon", "shots",
                                         "qr", "version", "released", "updated", "license", "fork", "assets")}
              for a in apps]
    payload = json.dumps({"apps": public, "t": {key: t[key] for key in (
        "download", "open", "source", "page", "version", "updated", "license", "close", "scan", "sha", "copy",
        "copied", "cli_hint", "fork", "kinds", "sys", "fams", "best")}, "plat": plat_name, "media": t["media"], "lang": k},
        ensure_ascii=False).replace("</", "<\\/")
    a = t["root"] + "assets/"
    site_home = t["root"] if k == "ar" else t["root"] + "en/"
    wiki = site_home + "wiki/"
    gen = (data.get("generated") or "")[:10]
    return f"""<!doctype html>
<html lang="{k}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['sub'])}">
<link rel="icon" href="{a}favicon.png">
<link rel="stylesheet" href="{a}site.css">
<link rel="stylesheet" href="{a}store.css">
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{site_home}"><img src="{a}logo.png" alt="">GNUTUX OS</a>
  <nav><a href="{site_home}">{e(t['site'])}</a><a href="{wiki}">{e(t['wiki'])}</a><a href="./" aria-current="page">{e(t['store'])}</a></nav>
  <a class="lang" href="{t['other'][1]}">{t['other'][0]}</a>
</div></header>
<main class="store"><div class="wrap">
<div class="intro">
  <h1>{e(t['title'])}</h1>
  <p>{e(t['sub'])}</p>
</div>
<div class="controls">
  <label class="search">{svg("search")}<input id="q" type="search" placeholder="{e(t['search'])}" autocomplete="off"></label>
  <div class="chips" id="plats">{''.join(plat_chips)}</div>
  <div class="chips small" id="cats">{''.join(cat_chips)}</div>
</div>
{''.join(sections)}
<p class="empty" id="empty" hidden>{e(t['empty'])}</p>
<p class="foot">{e(t['on_os'])}<br>{e(t['gen'])} <span dir="ltr">{e(gen)}</span></p>
</div></main>
<dialog id="dlg"><div class="dlg-in" id="dlgbody"></div></dialog>
<script id="data" type="application/json">{payload}</script>
<script src="{a}store.js"></script>
</body>
</html>
"""


def render():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    (DOCS / "assets" / "store.css").write_text(STORE_CSS, encoding="utf-8")
    (DOCS / "assets" / "store.js").write_text(STORE_JS, encoding="utf-8")
    for k, out in (("ar", OUT / "index.html"), ("en", DOCS / "en" / "store" / "index.html")):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_page(k, data), encoding="utf-8")
        print(out.relative_to(ROOT))


STORE_CSS = """
/* the filters hide cards and sections with the hidden attribute: .app's display:flex must not win */
.store [hidden] { display:none !important; }
.store { padding:34px 0 72px; }
.intro h1 { color:var(--gold-hi); font-size:clamp(2rem,5vw,3rem); margin:.1em 0 .1em; }
.intro p { color:var(--muted); margin:0 0 1.4em; max-width:760px; }
.controls { position:sticky; top:64px; z-index:5; padding:12px 0 10px; margin-bottom:8px;
  background:linear-gradient(180deg,var(--bg) 78%,rgba(7,6,10,0)); }
.search { display:flex; align-items:center; gap:10px; background:var(--glass); border:1px solid var(--line);
  border-radius:14px; padding:0 14px; max-width:520px; }
.search:focus-within { border-color:var(--gold); box-shadow:0 0 0 3px rgba(217,170,42,.18); }
.search input { flex:1; background:none; border:0; color:var(--ink); font:inherit; padding:11px 0; outline:none; }
.ic { width:18px; height:18px; flex:none; fill:currentColor; }
.search .ic { color:var(--gold); }
.chips { display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; }
.chip { display:inline-flex; align-items:center; gap:7px; font:inherit; color:var(--ink); cursor:pointer;
  background:rgba(217,170,42,.07); border:1px solid var(--line); border-radius:999px; padding:6px 14px; }
.chip:hover { border-color:var(--gold); }
.chip.on { background:linear-gradient(180deg,var(--gold-hi),var(--gold)); color:#120E05; border-color:transparent; font-weight:700; }
.chips.small .chip { padding:3px 12px; font-size:.92rem; }
.chip .n, h2 .n { font-size:.8em; opacity:.75; }
.cat { padding:22px 0 6px; }
.cat h2 { font-size:1.35rem; display:flex; align-items:baseline; gap:10px; border-bottom:1px solid var(--line);
  padding-bottom:8px; margin-bottom:16px; }
.st-grid { display:grid; gap:14px; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); }
.app { display:flex; gap:14px; align-items:flex-start; text-align:start; font:inherit; color:var(--ink); cursor:pointer;
  background:var(--glass); border:1px solid var(--line); border-radius:18px; padding:16px;
  box-shadow:inset 0 1px rgba(255,240,200,.07),0 10px 26px rgba(0,0,0,.4); transition:transform .15s, border-color .15s; }
.app:hover, .app:focus-visible { transform:translateY(-2px); border-color:var(--gold); outline:none; }
.ico { width:64px; height:64px; flex:none; border-radius:16px; overflow:hidden; display:grid; place-items:center;
  background:rgba(255,255,255,.04); }
.ico img { width:100%; height:100%; object-fit:contain; }
.letter { width:100%; height:100%; display:grid; place-items:center; font-weight:800; font-size:1.9rem; color:#120E05;
  background:radial-gradient(circle at 30% 25%,var(--gold-hi),var(--gold) 60%,#8a6a12); }
.txt { display:flex; flex-direction:column; gap:4px; min-width:0; }
.txt b { font-size:1.05rem; }
.desc { color:var(--muted); font-size:.93rem; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.pls { display:flex; flex-wrap:wrap; gap:6px; margin-top:4px; }
.pl { display:inline-flex; align-items:center; gap:4px; font-size:.78rem; color:var(--gold-hi);
  border:1px solid var(--line); border-radius:999px; padding:1px 9px 1px 7px; }
.pl .ic { width:14px; height:14px; }
.empty { text-align:center; color:var(--muted); padding:40px 0; }
.foot { color:var(--muted); font-size:.9rem; margin-top:40px; text-align:center; }
dialog { border:1px solid var(--line); border-radius:22px; padding:0; color:var(--ink); max-width:min(860px,94vw);
  width:100%; max-height:90vh; background:#0d0b08; box-shadow:0 30px 80px rgba(0,0,0,.7); }
dialog::backdrop { background:rgba(0,0,0,.65); backdrop-filter:blur(4px); }
.dlg-in { padding:24px; }
.dh { display:flex; gap:16px; align-items:center; }
.dh .ico { width:84px; height:84px; border-radius:20px; }
.dh h2 { margin:0; font-size:1.5rem; }
.dh .meta { color:var(--muted); font-size:.88rem; }
.x { margin-inline-start:auto; align-self:flex-start; background:none; border:1px solid var(--line); color:var(--ink);
  border-radius:999px; width:36px; height:36px; cursor:pointer; font-size:1.2rem; }
.gal { display:flex; gap:12px; overflow-x:auto; padding:16px 0 6px; scroll-snap-type:x mandatory; }
.gal img { height:300px; max-width:85%; border-radius:12px; border:1px solid var(--line); scroll-snap-align:start; object-fit:contain; background:#000; }
.dsec { margin-top:18px; }
.dsec h3 { color:var(--gold-hi); font-size:1rem; display:flex; align-items:center; gap:8px; margin:0 0 8px; }
.dl { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.dl .btn { margin:0; padding:.5em 1.1em; }
.dl small { opacity:.72; font-weight:600; }
.sysbar { display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:0 0 10px; font-size:.85rem; color:var(--muted); }
.sysbar button { font:inherit; color:var(--ink); cursor:pointer; background:rgba(217,170,42,.07);
  border:1px solid var(--line); border-radius:999px; padding:2px 10px; }
.sysbar button.on { border-color:var(--gold); color:var(--gold-hi); font-weight:700; }
.sums { margin-top:10px; font-size:.85rem; }
.sums summary { cursor:pointer; color:var(--muted); }
.sums .sha { display:grid; grid-template-columns:1fr auto; gap:2px 10px; margin-top:8px; padding-top:8px; border-top:1px solid rgba(217,170,42,.15); }
.sums .sha span { grid-column:1 / -1; color:var(--ink); }
.sha { display:flex; gap:8px; align-items:center; font-size:.8rem; color:var(--muted); margin-top:6px; flex-wrap:wrap; }
.sha code { direction:ltr; unicode-bidi:isolate; word-break:break-all; }
.sha button { font:inherit; background:none; border:1px solid var(--line); color:var(--ink); border-radius:8px; cursor:pointer; padding:0 8px; }
.qr { display:flex; gap:14px; align-items:center; margin-top:10px; }
.qr img { width:120px; height:120px; border-radius:10px; }
.links { display:flex; flex-wrap:wrap; gap:8px; margin-top:20px; }
@media (max-width:640px) { .gal img { height:220px; } .st-grid { grid-template-columns:1fr; }
  /* phones: the filters scroll with the page (sticky, they covered half the
     screen and the cards under them), each row of chips swipes sideways */
  .controls { position:static; background:none; padding-bottom:0; }
  .chips { flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; padding-bottom:4px;
    -webkit-overflow-scrolling:touch; overscroll-behavior-x:contain; }
  .chips::-webkit-scrollbar { display:none; }
  .chip { flex:none; white-space:nowrap; } }
@media (prefers-reduced-motion:reduce) { .app { transition:none; } }
"""

STORE_JS = r"""(function () {
  var D = JSON.parse(document.getElementById("data").textContent), T = D.t;
  var byId = {}; D.apps.forEach(function (a) { byId[a.id] = a; });
  var state = { plat: "all", cat: "all", q: "" };
  var q = document.getElementById("q"), empty = document.getElementById("empty");
  function apply() {
    var any = false, words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    document.querySelectorAll(".cat").forEach(function (sec) {
      var vis = 0, catOk = state.cat === "all" || sec.dataset.cat === state.cat;
      sec.querySelectorAll(".app").forEach(function (c) {
        var ok = catOk && (state.plat === "all" || (" " + c.dataset.plat + " ").indexOf(" " + state.plat + " ") >= 0)
          && words.every(function (w) { return c.dataset.q.indexOf(w) >= 0; });
        c.hidden = !ok; if (ok) vis++;
      });
      sec.hidden = vis === 0; if (vis) any = true;
    });
    empty.hidden = any;
  }
  function chips(id, key) {
    document.getElementById(id).addEventListener("click", function (ev) {
      var b = ev.target.closest(".chip"); if (!b) return;
      this.querySelectorAll(".chip").forEach(function (c) { c.classList.toggle("on", c === b); });
      state[key] = b.dataset[key]; apply();
    });
  }
  chips("plats", "plat"); chips("cats", "cat");
  q.addEventListener("input", function () { state.q = q.value; apply(); });

  var dlg = document.getElementById("dlg"), body = document.getElementById("dlgbody");
  function esc(s) { var d = document.createElement("div"); d.textContent = s == null ? "" : String(s); return d.innerHTML; }
  function size(n) { return n > 1048576 ? (n / 1048576).toFixed(n > 104857600 ? 0 : 1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB"; }
  function icon(a, cls) {
    var card = document.querySelector('.app[data-id="' + CSS.escape(a.id) + '"] .ico');
    return '<span class="ico">' + (card ? card.innerHTML : "") + "</span>";
  }
  function plIcon(p) {
    var b = document.querySelector('.chip[data-plat="' + p + '"] svg');
    return b ? b.outerHTML : "";
  }
  // The visitor's system: which Linux package to suggest first, for which CPU.
  // Browsers only say "Linux"; the distribution shows in some user agents
  // (Firefox on Ubuntu, Fedora...). The visitor's own choice is remembered.
  var UA = navigator.userAgent, FAMKEY = "gnutux-store-system";
  function guessFam() {
    try { var f = localStorage.getItem(FAMKEY); if (f && T.fams[f]) return f; } catch (e) {}
    if (/GNUTUX|Kinoite|Silverblue|Bazzite|Aurora|Bluefin/i.test(UA)) return "atomic";
    if (/Ubuntu|Debian|Mint|Kali|Pop!_OS|elementary|Zorin|Deepin|Raspbian|Devuan|MX Linux/i.test(UA)) return "deb";
    if (/Fedora|Red Hat|RHEL|CentOS|openSUSE|SUSE|Mageia|Rocky|Alma|Nobara/i.test(UA)) return "rpm";
    return "other";
  }
  var fam = guessFam(), arch = /aarch64|arm64|armv8/i.test(UA) ? "arm64" : /armv7|armv6|arm/i.test(UA) ? "armv7" : "x86_64";
  if (navigator.userAgentData && navigator.userAgentData.getHighEntropyValues)
    navigator.userAgentData.getHighEntropyValues(["architecture", "bitness"]).then(function (v) {
      if (v.architecture === "arm") arch = v.bitness === "32" ? "armv7" : "arm64";
      else if (v.architecture === "x86") arch = "x86_64";
    }).catch(function () {});
  function archOf(x) {
    var n = (x.arch || x.name || "").toLowerCase();
    if (/aarch64|arm64/.test(n)) return "arm64";
    if (/armv7|armhf|armeabi|armv6|arm32/.test(n)) return "armv7";
    if (/x86_64|amd64|x64/.test(n)) return "x86_64";
    if (/i386|i686|x86/.test(n)) return "x86";
    return "";
  }
  var ORDER = { deb: ["deb", "appimage", "flatpak", "snap", "rpm"], rpm: ["rpm", "flatpak", "appimage", "snap", "deb"],
                atomic: ["flatpak", "appimage", "rpm", "snap", "deb"], other: ["appimage", "flatpak", "snap", "deb", "rpm"] };
  function rank(items) {
    var o = ORDER[fam];
    return items.map(function (x, i) {
      var a = archOf(x), k = o.indexOf(x.kind);
      return { x: x, s: (a && a !== arch ? 100 : 0) + (k < 0 ? 50 : k * 10), i: i };
    }).sort(function (p, q) { return p.s - q.s || p.i - q.i; }).map(function (p) { return p.x; });
  }
  function sysbar() {
    return '<div class="sysbar">' + esc(T.sys) + Object.keys(T.fams).map(function (f) {
      return '<button type="button" data-fam="' + f + '"' + (f === fam ? ' class="on"' : "") + ">" + esc(T.fams[f]) + "</button>";
    }).join("") + "</div>";
  }
  var current = null;

  function show(id) {
    var a = byId[id]; if (!a) return; current = id;
    var h = '<div class="dh">' + icon(a) + "<div><h2>" + esc(a.name[D.lang]) + '</h2><div class="meta">';
    var meta = [];
    if (a.version) meta.push(esc(T.version) + ' <span dir="ltr">' + esc(a.version) + "</span>");
    if (a.updated) meta.push(esc(T.updated) + ' <span dir="ltr">' + esc(a.updated) + "</span>");
    if (a.license && a.license !== "NOASSERTION") meta.push(esc(T.license) + " " + esc(a.license));
    h += meta.join(" · ") + (a.fork ? "<br>" + esc(T.fork) : "") + '</div></div><button type="button" class="x" aria-label="' + esc(T.close) + '">×</button></div>';
    if (a.shots.length) h += '<div class="gal">' + a.shots.map(function (s) { return '<img loading="lazy" alt="" src="' + esc(D.media + s) + '">'; }).join("") + "</div>";
    h += "<p>" + esc(a.desc[D.lang]) + "</p>";
    a.platforms.forEach(function (p) {
      var items = a.assets.filter(function (x) { return x.platform === p; });
      if (p === "desktop") items = rank(items);
      var s = '<div class="dsec"><h3>' + plIcon(p) + esc(D.plat[p]) + "</h3>";
      if (p === "web" && a.web) s += '<div class="dl"><a class="btn gold" href="' + esc(a.web) + '">' + esc(T.open) + "</a></div>";
      else if (p === "cli") s += "<p>" + esc(T.cli_hint) + "</p>";
      if (items.length) {
        if (p === "desktop" && items.length > 1) s += sysbar();
        s += '<div class="dl">' + items.map(function (x) {
          var dup = items.filter(function (y) { return y.kind === x.kind; }).length > 1;
          var extra = dup ? (x.arch || archOf(x) || x.name) : "";
          return '<a class="btn ' + (x === items[0] ? "gold" : "glass") + '" href="' + esc(x.url) + '"' +
            (x === items[0] && p === "desktop" && items.length > 1 ? ' title="' + esc(T.best) + '"' : "") + ">" + esc(T.download) + " " +
            esc(T.kinds[x.kind] || x.kind) + (extra ? ' <small dir="ltr">' + esc(extra) + "</small>" : "") +
            " <small>" + size(x.size) + "</small></a>";
        }).join("") + "</div>";
        var sums = items.filter(function (x) { return x.sha256; });
        if (sums.length) s += '<details class="sums"><summary>' + esc(T.sha) + "</summary>" + sums.map(function (x) {
          return '<div class="sha"><span dir="ltr">' + esc(x.name) + '</span><code>' + esc(x.sha256) +
            '</code><button type="button" data-copy="' + esc(x.sha256) + '">' + esc(T.copy) + "</button></div>";
        }).join("") + "</details>";
        if (p === "android" && a.qr) s += '<div class="qr"><img alt="QR" src="' + esc(D.media + a.qr) + '"><span>' + esc(T.scan) + "</span></div>";
      }
      if (p !== "web" && p !== "cli" && !items.length && a.page) s += '<div class="dl"><a class="btn glass" href="' + esc(a.page) + '">' + esc(T.page) + "</a></div>";
      h += s + "</div>";
    });
    h += '<div class="links"><a class="btn glass" href="' + esc(a.repo) + '">' + esc(T.source) + "</a>";
    if (a.page) h += '<a class="btn glass" href="' + esc(a.page) + '">' + esc(T.page) + "</a>";
    h += "</div>";
    body.innerHTML = h;
    if (!dlg.open) dlg.showModal();
    if (location.hash !== "#" + id) history.replaceState(null, "", "#" + encodeURIComponent(id));
  }
  document.addEventListener("click", function (ev) {
    var c = ev.target.closest(".app"); if (c) { show(c.dataset.id); return; }
    if (ev.target.closest(".x") || ev.target === dlg) dlg.close();
    var fb = ev.target.closest("[data-fam]");
    if (fb) { fam = fb.dataset.fam; try { localStorage.setItem(FAMKEY, fam); } catch (e) {} if (current) show(current); return; }
    var cp = ev.target.closest("[data-copy]");
    if (cp) navigator.clipboard.writeText(cp.dataset.copy).then(function () {
      cp.textContent = T.copied; setTimeout(function () { cp.textContent = T.copy; }, 1500);
    });
  });
  dlg.addEventListener("close", function () { history.replaceState(null, "", location.pathname + location.search); });
  if (location.hash.length > 1) show(decodeURIComponent(location.hash.slice(1)));
  apply();
})();
"""


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("fetch", "all"):
        fetch()
    if step in ("render", "all"):
        render()
