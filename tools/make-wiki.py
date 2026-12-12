#!/usr/bin/env python3
"""GNUTUX OS: build the wiki pages of the website from wiki/{ar,en}/*.md.

Run from the repository root, after tools/make-site.py:
    python3 tools/make-wiki.py
Output: docs/wiki/*.html (Arabic) and docs/en/wiki/*.html (English), using the
site's stylesheet. Home.md becomes index.html; links to other .md pages become
links to their .html pages. Code blocks get the same "Copy" button as the
home page.

Only the Markdown the wiki uses is supported: headings, paragraphs, lists
(nested by indentation, with code blocks inside items), fenced code, tables,
**bold**, `code`, [links](url), bare https:// links and pictures.

A picture is a line of its own: ![caption](../../docs/assets/wiki/name.jpg).
The path is relative to wiki/{ar,en}/, so it also shows on GitHub; on the site
it points into docs/assets. Pictures on consecutive lines form a gallery.
A line "<!-- slides: install -->" (or tour) puts a slide show there.
"""
from pathlib import Path
import slides  # the slide shows (tools/slides.py)
import html
import re

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "wiki"
DOCS = ROOT / "docs"
REPO = "https://github.com/SalehGNUTUX/GNUTUX-OS"

L = {
    "ar": {"dir": "rtl", "out": DOCS / "wiki", "root": "../", "other": ("English", "../en/wiki/"),
           "site": "الموقع", "wiki": "الويكي", "store": "المتجر", "edit": "عدّل هذه الصفحة على GitHub",
           "copy": ("نسخ", "نُسخ ✓")},
    "en": {"dir": "ltr", "out": DOCS / "en" / "wiki", "root": "../../", "other": ("العربية", "../../wiki/"),
           "site": "Website", "wiki": "Wiki", "store": "Store", "edit": "Edit this page on GitHub",
           "copy": ("Copy", "Copied ✓")},
}

WIKI_CSS = """
.wiki { padding:40px 0 72px; }
.wiki h1 { color:var(--gold-hi); font-size:clamp(1.8rem,4vw,2.6rem); margin:.2em 0 .6em; }
.wiki h2 { margin-top:1.8em; }
.wiki h3 { color:var(--ink); margin-top:1.4em; }
.wiki li { margin:.35em 0; }
.wiki table { margin:1em 0; }
.wiki td code, .wiki p code, .wiki li code { direction:ltr; unicode-bidi:isolate; background:rgba(217,170,42,.12);
  border-radius:6px; padding:1px 6px; font-size:.92em; }
.wiki .cmd { margin:.6em 0; }
.wiki .edit { margin-top:48px; color:var(--muted); font-size:.92rem; }
.crumbs { color:var(--muted); font-size:.95rem; }
.wiki figure { margin:1.2em 0; }
.wiki figure img { display:block; width:100%; height:auto; border:1px solid rgba(217,170,42,.35);
  border-radius:12px; box-shadow:0 8px 28px rgba(0,0,0,.45); }
.wiki figcaption { color:var(--muted); font-size:.92rem; margin-top:.5em; text-align:center; }
.wiki .gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(420px,1fr)); gap:18px; margin:1.2em 0; }
.wiki .gallery figure { margin:0; }
.wiki .one { max-width:900px; margin-inline:auto; }
.crumbs a { text-decoration:none; }
"""


IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def inline(s):
    out, pos = [], 0
    # code spans first, so nothing inside them is formatted
    for m in re.finditer(r"`([^`]+)`", s):
        out.append(fmt(s[pos:m.start()]))
        out.append(f"<code>{html.escape(m.group(1))}</code>")
        pos = m.end()
    out.append(fmt(s[pos:]))
    return "".join(out)


def fmt(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

    def link(m):
        text, url = m.group(1), m.group(2)
        if not re.match(r"[a-z]+:", url) and url.endswith(".md"):
            url = "index.html" if url == "Home.md" else url[:-3] + ".html"
        return f'<a href="{url}">{text}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r'(?<!href=")(https://[^\s<]+[^\s<.,:;)،])', r'<a dir="ltr" href="\1">\1</a>', s)
    return s


class Doc:
    def __init__(self, lang):
        self.cp, self.done = L[lang]["copy"]
        self.root = L[lang]["root"]
        self.lang, self.slides = lang, False
        self.title = None

    def code(self, text):
        return (f'<div class="cmd"><pre>{html.escape(text)}</pre><button type="button" class="copy" '
                f'data-done="{html.escape(self.done)}">{html.escape(self.cp)}</button></div>')

    def blocks(self, lines):
        out, i = [], 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif line.startswith("```"):
                j = i + 1
                while j < len(lines) and not lines[j].startswith("```"):
                    j += 1
                out.append(self.code("\n".join(lines[i + 1:j])))
                i = j + 1
            elif m := re.fullmatch(r"<!-- slides: (\w+) -->", line.strip()):
                out.append(slides.render(m.group(1), self.lang, self.root + "assets/"))
                self.slides = True
                i += 1
            elif IMG.fullmatch(line.strip()):
                j = i
                while j < len(lines) and IMG.fullmatch(lines[j].strip()):
                    j += 1
                figs = [self.figure(*IMG.fullmatch(l.strip()).groups()) for l in lines[i:j]]
                out.append(figs[0].replace("<figure>", '<figure class="one">', 1) if len(figs) == 1
                           else f'<div class="gallery">{"".join(figs)}</div>')
                i = j
            elif m := re.match(r"(#{1,3}) (.*)", line):
                n = len(m.group(1))
                if n == 1 and self.title is None:
                    self.title = m.group(2)
                out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
                i += 1
            elif line.startswith("|"):
                j = i
                while j < len(lines) and lines[j].startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j]))
                i = j
            elif re.match(r"(- |\d+\. )", line):
                i = self.lst(lines, i, out)
            else:
                j = i
                while j < len(lines) and lines[j].strip() and not re.match(r"(#|```|\||- |\d+\. |!\[)", lines[j]):
                    j += 1
                out.append(f"<p>{inline(' '.join(l.strip() for l in lines[i:j]))}</p>")
                i = j
        return "\n".join(out)

    def figure(self, cap, src):
        if src.startswith("../../docs/"):
            src = self.root + src[len("../../docs/"):]
        src, cap_t = html.escape(src), html.escape(cap)
        return (f'<figure><a href="{src}"><img loading="lazy" src="{src}" alt="{cap_t}" width="1280" height="800"></a>'
                f"<figcaption>{inline(cap)}</figcaption></figure>")

    def lst(self, lines, i, out):
        ordered = bool(re.match(r"\d+\. ", lines[i]))
        items = []
        while i < len(lines):
            m = re.match(r"(- |\d+\. )(.*)", lines[i])
            if not m or bool(re.match(r"\d", m.group(1))) != ordered:
                break
            ind = len(m.group(1))
            body = [m.group(2)]
            i += 1
            while i < len(lines):
                l = lines[i]
                if l.startswith(" " * ind) or (not l.strip() and i + 1 < len(lines) and lines[i + 1].startswith(" " * ind)):
                    body.append(l[ind:])
                    i += 1
                else:
                    break
            items.append(body)
            # a blank line between items keeps the same list
            if i < len(lines) and not lines[i].strip() and i + 1 < len(lines) and re.match(r"(- |\d+\. )", lines[i + 1]):
                i += 1
        tag = "ol" if ordered else "ul"
        lis = []
        for body in items:
            first, rest = body[0], body[1:]
            inner = inline(first)
            if any(x.strip() for x in rest):
                inner = f"<p>{inner}</p>" + self.blocks(rest)
            lis.append(f"<li>{inner}</li>")
        out.append(f"<{tag}>{''.join(lis)}</{tag}>")
        return i

    def table(self, rows):
        cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
        head, body = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
        th = "".join(f"<th>{inline(c)}</th>" for c in head)
        trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
        return f"<table><tr>{th}</tr>{trs}</table>"


def page(lang, md, name):
    t = L[lang]
    doc = Doc(lang)
    body = doc.blocks(md.splitlines())
    a = t["root"] + "assets/"
    site_home = t["root"] if lang == "ar" else t["root"] + "en/"
    crumbs = f'<a href="{site_home}">{t["site"]}</a> › <a href="index.html">{t["wiki"]}</a>'
    other = t["other"][1] + ("index.html" if name == "Home" else f"{name}.html")
    src = f"{REPO}/blob/main/wiki/{lang}/{name}.md"
    title = f"{doc.title} · GNUTUX OS" if name != "Home" else doc.title
    return f"""<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="icon" href="{a}favicon.png">
<link rel="stylesheet" href="{a}site.css">
<link rel="stylesheet" href="{a}wiki.css">{slides.HEAD.format(a=a) if doc.slides else ""}
</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{site_home}"><img src="{a}logo.png" alt="">GNUTUX OS</a>
  <nav><a href="{site_home}">{t['site']}</a><a href="index.html">{t['wiki']}</a><a href="../store/">{t['store']}</a></nav>
  <a class="lang" href="{other}">{t['other'][0]}</a>
</div></header>
<main class="wiki"><div class="wrap">
<p class="crumbs">{crumbs}</p>
{body}
<p class="edit"><a href="{src}">{t['edit']}</a></p>
</div></main>
<script>
document.querySelectorAll(".cmd .copy").forEach(function (b) {{
  var label = b.textContent;
  b.addEventListener("click", function () {{
    var text = b.parentElement.querySelector("pre").textContent;
    navigator.clipboard.writeText(text).then(function () {{
      b.textContent = b.dataset.done;
      setTimeout(function () {{ b.textContent = label; }}, 1600);
    }});
  }});
}});
</script>{slides.SCRIPT.format(a=a) if doc.slides else ""}
</body>
</html>
"""


def main():
    (DOCS / "assets" / "wiki.css").write_text(WIKI_CSS, encoding="utf-8")
    for lang, t in L.items():
        t["out"].mkdir(parents=True, exist_ok=True)
        for f in sorted((SRC / lang).glob("*.md")):
            name = f.stem
            out = t["out"] / ("index.html" if name == "Home" else f"{name}.html")
            out.write_text(page(lang, f.read_text(encoding="utf-8"), name), encoding="utf-8")
            print(out.relative_to(ROOT))


if __name__ == "__main__":
    main()
