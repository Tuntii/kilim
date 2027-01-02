#!/usr/bin/env python3
"""Builds the documentation site (kilim.tuntii.com) into _site/.

The guides are the Markdown files in docs/, plus ROADMAP.md and CHANGELOG.md;
the API reference comes from `iyi doc --json`. Needs Python 3 with the
`markdown` and `pygments` packages, and iyi on PATH (or --api FILE).

    python3 scripts/build-docs.py [--out _site] [--api api.json] [--shots DIR]
    python3 scripts/build-docs.py --self-test
"""

import argparse
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import textwrap
import zlib

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/Tuntii/kilim"
SITE = "https://kilim.tuntii.com/"
ABOUT = "kilim, a retained-mode GUI library for the iyi language: native on Windows, macOS and Linux."

# (section, [(source relative to ROOT, output page, title)])
NAV = [
    ("Getting started", [
        ("docs/index.md", "index.html", "Overview"),
        ("docs/quick-start.md", "quick-start.html", "Quick start"),
        ("docs/installation.md", "installation.html", "Installation"),
        ("docs/tutorial.md", "tutorial.html", "Tutorial: a notes app"),
        ("docs/examples.md", "examples.html", "Examples"),
    ]),
    ("Guides", [
        ("docs/layout.md", "layout.html", "Layout"),
        ("docs/widgets.md", "widgets.html", "Widgets"),
        ("docs/text-input.md", "text-input.html", "Text input"),
        ("docs/text.md", "text.html", "Text and fonts"),
        ("docs/windows.md", "windows.html", "Windows, timers and threads"),
        ("docs/drag-and-drop.md", "drag-and-drop.html", "Drag and drop"),
        ("docs/theming.md", "theming.html", "Theming"),
        ("docs/styling.md", "styling.html", "Styling with stylesheets"),
        ("docs/images.md", "images.html", "Images"),
        ("docs/custom-widgets.md", "custom-widgets.html", "Custom widgets"),
        ("docs/performance.md", "performance.html", "Fast apps"),
        ("docs/platforms.md", "platforms.html", "Platforms and performance"),
        ("docs/telemetry.md", "telemetry.html", "Error reports"),
    ]),
    ("Project", [
        ("ROADMAP.md", "roadmap.html", "Roadmap"),
        ("CHANGELOG.md", "changelog.html", "Changelog"),
        ("docs/contributing.md", "contributing.html", "Contributing"),
    ]),
]
PAGES = {src: (out, title) for _, items in NAV for src, out, title in items}

# Pages whose iyi code blocks are copied from these files: the build fails if one no
# longer is. Import lines are left out of the comparison (inside the repo they differ).
CODE_FROM = {"docs/index.md": ["examples/notes_check.iyi"],
             "docs/tutorial.md": ["examples/notes_app.iyi", "examples/notes.iyi", "examples/notes_check.iyi"],
             "docs/text-input.md": ["examples/server_app.iyi", "examples/server_check.iyi"]}

# The search index: {"t": title, "u": url, "x": text}, written as search.json.
INDEX = []

# Pages made of commit messages: their text is shown as it is written, tags included.
PLAIN = {"CHANGELOG.md"}

# Screenshots made by examples/docs_shots.iyi: name -> (width, height) in pixels, 2x.
SHOTS = {}
SHOT_MARK = re.compile(r"^<!-- shot: ([\w-]+) \| (.+?) -->$", re.M)

# API modules by group; anything not named lands in "Internals".
API_GROUPS = [
    ("Facade", ["kilim"]),
    ("Widgets", ["kilim/label", "kilim/button", "kilim/checkbox", "kilim/textbox", "kilim/number_field", "kilim/color_field", "kilim/mask_field", "kilim/autocomplete", "kilim/password_field", "kilim/search_field", "kilim/read_field", "kilim/text_area",
                 "kilim/dropdown", "kilim/list_view", "kilim/table", "kilim/markdown_view", "kilim/scroll", "kilim/box", "kilim/grid", "kilim/stack", "kilim/image_view",
                 "kilim/split_pane", "kilim/spinner", "kilim/form", "kilim/dialog", "kilim/toast"]),
    ("Core", ["kilim/widget", "kilim/ui", "kilim/canvas", "kilim/event", "kilim/geom", "kilim/theme",
              "kilim/image", "kilim/inbox", "kilim/timers", "kilim/clipboard", "kilim/testing"]),
    ("Windows", ["kilim/file_dialog", "kilim/win_window", "kilim/mac_window", "kilim/x11_window"]),
]


def version():
    s = open(os.path.join(ROOT, "docs/quick-start.md"), encoding="utf-8").read()
    m = re.search(r"github\.com/tuntii/kilim (v[0-9.]+)", s)
    return m.group(1) if m else ""


def bmp_to_png(src, dst):
    """A 32-bit BMP (kilim's screenshots) as an RGB PNG; returns (width, height)."""
    b = open(src, "rb").read()
    off, = struct.unpack_from("<I", b, 10)
    w, h, _, bpp = struct.unpack_from("<iihH", b, 18)
    if bpp != 32:
        raise ValueError("%s: %d bits per pixel, want 32" % (src, bpp))
    top_down = h < 0
    h = abs(h)
    raw = bytearray()
    for y in range(h):
        row = y if top_down else h - 1 - y
        px = b[off + row * w * 4: off + (row + 1) * w * 4]
        raw.append(0)
        rgb = bytearray(w * 3)
        rgb[0::3] = px[2::4]
        rgb[1::3] = px[1::4]
        rgb[2::3] = px[0::4]
        raw += rgb

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    open(dst, "wb").write(png)
    return w, h


def convert_shots(shots_dir, out_dir):
    os.makedirs(os.path.join(out_dir, "shots"), exist_ok=True)
    for f in sorted(os.listdir(shots_dir)):
        if f.endswith(".bmp"):
            size = bmp_to_png(os.path.join(shots_dir, f), os.path.join(out_dir, "shots", f[:-4] + ".png"))
            if f.endswith("-light.bmp"):
                SHOTS[f[:-len("-light.bmp")]] = size


def shot_html(m):
    """A screenshot in the reader's light or dark scheme, shown at 1x; nothing if it was not made."""
    name, alt = m.group(1), html.escape(m.group(2))
    if name not in SHOTS:
        return ""
    w, h = SHOTS[name]
    return ('<figure class="shot"><picture><source srcset="shots/%s-dark.png" media="(prefers-color-scheme: dark)">'
            '<img src="shots/%s-light.png" alt="%s" width="%d" height="%d" loading="lazy"></picture>'
            '<figcaption>%s</figcaption></figure>' % (name, name, alt, w // 2, h // 2, alt))


def check_code(src, text):
    sources = "".join(open(os.path.join(ROOT, f), encoding="utf-8").read() for f in CODE_FROM[src])
    for block in re.findall(r"^```iyi\n(.*?)^```", text, flags=re.M | re.S):
        code = "".join(l for l in block.splitlines(True) if not l.startswith("import ")).strip("\n")
        if code and code not in sources:
            sys.exit("%s: a code block is not in %s any more:\n%s" % (src, ", ".join(CODE_FROM[src]), code[:300]))


def md(text, tags=True):
    text = re.sub(r"^```iyi\b", "```crystal", text, flags=re.M)  # Pygments reads iyi as Crystal
    text = SHOT_MARK.sub(shot_html, text)
    conv = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "codehilite"] + ["md_in_html"] * tags, extension_configs={
        "toc": {"permalink": "#", "toc_depth": "2-3"},
        "codehilite": {"css_class": "hl", "guess_lang": False},
    })
    if not tags:
        conv.preprocessors.deregister("html_block")
        conv.inlinePatterns.deregister("html")
    body = conv.convert(text)
    return body, conv.toc_tokens


def link(url, src, prefix):
    """Where a link in the file src leads on the site, whose root is at prefix."""
    if re.match(r"^(https?:|mailto:|#|/)", url):
        return url
    if url.startswith("api/"):
        return prefix + url
    path, _, frag = url.partition("#")
    target = os.path.normpath(os.path.join(os.path.dirname(src), path)).replace("\\", "/")
    if target in PAGES:
        new = prefix + PAGES[target][0]
    elif target == "README.md":
        new = REPO + "#readme"
    else:
        new = "%s/blob/master/%s" % (REPO, target)
    return new + ("#" + frag if frag else "")


def rewrite_links(body, src, prefix):
    """Links between pages become .html; links to other repo files go to GitHub."""
    return re.sub(r'href="([^"]+)"', lambda m: 'href="%s"' % link(m.group(1), src, prefix), body)


def full_markdown(src, text):
    """A guide for llms-full.txt: its address, no site-only HTML, every link absolute."""
    url = page_url(PAGES[src][0])

    def fix(m):
        if m.group(1):  # a code span is left as it is
            return m.group(1)
        to = m.group(2)
        if to.startswith("#"):
            to = url + to
        elif to.startswith("../assets/"):  # pictures are copied to img/
            to = SITE + "img/" + os.path.basename(to)
        else:
            to = link(to, src, SITE).replace(SITE + "index.html", SITE)
        return "](%s)" % to

    parts = re.split(r"(^ *```.*?^ *``` *$)", text, flags=re.M | re.S)
    for i in range(0, len(parts), 2):  # the odd parts are code blocks
        prose = re.sub(r"<!--.*?-->|<picture>.*?</picture>|<p class=\"go\">.*?</p>|</?div\b[^>]*>", "", parts[i], flags=re.S)
        parts[i] = re.sub(r"\n{3,}", "\n\n", re.sub(r"(`[^`\n]*`)|\]\(([^)\s]+)\)", fix, prose))
    return "Page: %s\n\n%s\n" % (url, "".join(parts).strip())


def copy_pictures(body, src, out_dir):
    """Pictures under assets/ are copied to img/, next to the pages."""
    def fix(m):
        path = os.path.normpath(os.path.join(ROOT, os.path.dirname(src), m.group(2)))
        if not path.startswith(os.path.join(ROOT, "assets") + os.sep):  # assets/../ leads elsewhere
            return m.group(0)
        os.makedirs(os.path.join(out_dir, "img"), exist_ok=True)
        shutil.copy(path, os.path.join(out_dir, "img"))
        return '%s="img/%s"' % (m.group(1), os.path.basename(path))

    return re.sub(r'\b(src|srcset)="((?:\.\./)*assets/[^"]+)"', fix, body)


def toc_html(tokens):
    items = []
    for t in tokens:
        for h in [t] + t.get("children", []):
            if h["level"] in (2, 3):
                items.append('<li class="l%d"><a href="#%s">%s</a></li>' % (h["level"], h["id"], h["name"]))
    return '<nav class="toc"><p>On this page</p><ul>%s</ul></nav>' % "".join(items) if len(items) > 1 else ""


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("#", " ").split()


def index_page(title, out, body):
    """One entry per page and per h2/h3 section, with the start of its text."""
    parts = re.split(r'<h([23]) id="([^"]+)">(.*?)</h\1>', body)
    INDEX.append({"t": title, "u": out, "x": " ".join(plain(parts[0]))[:160]})
    for i in range(1, len(parts), 4):
        head = " ".join(plain(parts[i + 2]))
        INDEX.append({"t": "%s › %s" % (title, head), "u": "%s#%s" % (out, parts[i + 1]),
                      "x": " ".join(plain(parts[i + 3]))[:160]})


def nav_html(current, prefix, api_modules):
    out = []
    for section, items in NAV:
        out.append("<p>%s</p><ul>" % section)
        for _, page, title in items:
            cls = ' class="here"' if page == current else ""
            out.append('<li><a%s href="%s%s">%s</a></li>' % (cls, prefix, page, title))
        out.append("</ul>")
    out.append("<p>API reference</p><ul>")
    cls = ' class="here"' if current == "api/index.html" else ""
    out.append('<li><a%s href="%sapi/index.html">All modules</a></li>' % (cls, prefix))
    for group, mods in API_GROUPS[:2]:
        for m in mods:
            if m in api_modules:
                page = "api/%s.html" % slug(m)
                cls = ' class="here"' if page == current else ""
                out.append('<li><a%s href="%s%s"><code>%s</code></a></li>' % (cls, prefix, page, m))
    out.append("</ul>")
    return "".join(out)


def slug(module):
    return module.replace("/", "-")


def first_paragraph(body):
    """The start of the page's first paragraph, for search results and link previews."""
    m = re.search(r"<p>(.*?)</p>", body, flags=re.S)
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).split()) if m else ""
    return textwrap.shorten(text, 160, placeholder="…") or ABOUT


def page_url(out):
    """The one address of a page: the overview is /, not /index.html."""
    return SITE + ("" if out == "index.html" else out)


def json_ld(description):
    """What the project is, for search engines: schema.org's SoftwareSourceCode."""
    data = {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": "kilim",
            "description": description, "url": SITE, "codeRepository": REPO, "programmingLanguage": "iyi",
            "license": "https://spdx.org/licenses/Apache-2.0.html", "version": version().lstrip("v")}
    # "<" as \u003c, so that no text can close the script tag
    return '<script type="application/ld+json">%s</script>' % json.dumps(data).replace("<", "\\u003c")


def seo_html(title, description, current):
    if not current:  # 404.html answers for every missing address
        return '<meta name="robots" content="noindex">'
    ld = [json_ld(description)] if current == "index.html" else []
    url, title, description = page_url(current), html.escape(title), html.escape(description)
    return "\n".join([
        '<link rel="canonical" href="%s">' % url,
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="kilim">',
        '<meta property="og:title" content="%s">' % title,
        '<meta property="og:description" content="%s">' % description,
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="%simg/social.png">' % SITE,
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="A settings screen made with kilim, in light and dark">',
        '<meta name="twitter:card" content="summary_large_image">'] + ld)


def page(title, body, current, prefix, api_modules, toc="", description=ABOUT):
    tpl = open(os.path.join(ROOT, "docs/site/template.html"), encoding="utf-8").read()
    head_title = "kilim: a GUI library for the iyi language" if current == "index.html" else title + " · kilim"
    return (tpl.replace("{{head_title}}", html.escape(head_title))
               .replace("{{description}}", html.escape(description))
               .replace("{{seo}}", seo_html(head_title, description, current))
               .replace("{{prefix}}", prefix)
               .replace("{{version}}", version())
               .replace("{{nav}}", nav_html(current, prefix, api_modules))
               .replace("{{toc}}", toc)
               .replace("{{body}}", body))


def write(out_dir, rel, text):
    path = os.path.join(out_dir, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def doc_html(doc):
    """A doc comment: plain prose with `code`, so inline Markdown is enough."""
    if not doc:
        return ""
    return markdown.markdown(doc)


def api_pages(out_dir, api, api_modules):
    mods = {m["module"]: m["api"] for m in api["modules"] if m["module"].startswith("kilim")}
    grouped = []
    named = set()
    for group, names in API_GROUPS:
        grouped.append((group, [n for n in names if n in mods]))
        named.update(names)
    grouped.append(("Internals", sorted(n for n in mods if n not in named)))

    idx = ["<h1>API reference</h1>",
           "<p>Every public module, type and method of kilim %s, with the doc comments from the source "
           "(<code>iyi doc --json</code>). Builders for everyday use are in <a href=\"kilim.html\"><code>kilim</code></a>; "
           "the guides explain how the pieces fit.</p>" % html.escape(version())]
    for group, names in grouped:
        idx.append("<h2>%s</h2><ul class=\"modlist\">" % group)
        for n in names:
            first = ", ".join(t["name"] for t in mods[n]["types"] if t.get("visibility") == "pub")
            idx.append('<li><a href="%s.html"><code>%s</code></a> <span>%s</span></li>' % (slug(n), n, html.escape(first)))
        idx.append("</ul>")
    write(out_dir, "api/index.html", page("API reference", "\n".join(idx), "api/index.html", "../", api_modules,
                                          description=first_paragraph(idx[1])))

    for n, a in mods.items():
        names = [t["name"] for t in a["types"] if t.get("visibility") == "pub"] + [f["name"] for f in a["functions"]]
        parts = ['<h1><code>%s</code></h1>' % n,
                 '<p class="import"><code>import github.com/tuntii/kilim%s</code></p>' % ("" if n == "kilim" else "/" + n),
                 '<p><a href="%s/blob/master/%s.iyi">Source</a></p>' % (REPO, n)]
        toc = []
        mod_url = "api/%s.html" % slug(n)
        INDEX.append({"t": n, "u": mod_url, "x": "module"})
        if a["functions"]:
            parts.append('<h2 id="functions">Functions</h2>')
            toc.append(("functions", "Functions"))
            for f in sorted(a["functions"], key=lambda f: f["name"]):
                parts.append(member(f, n, None, mod_url))
        for t in sorted(a["types"], key=lambda t: t["name"]):
            if t.get("visibility") != "pub":
                continue
            tid = "type-" + t["name"]
            toc.append((tid, t["name"]))
            parts.append('<h2 id="%s"><span class="kind">%s</span> %s</h2>' % (tid, html.escape(t["kind"]), t["name"]))
            parts.append(doc_html(t.get("doc")))
            INDEX.append({"t": t["name"], "u": "%s#%s" % (mod_url, tid), "x": "%s in %s" % (t["kind"], n)})
            for m in sorted(t.get("methods", []), key=lambda m: (m["name"] != "initialize", m["name"])):
                parts.append(member(m, n, t["name"], mod_url))
        toc_block = ('<nav class="toc"><p>On this page</p><ul>%s</ul></nav>' %
                     "".join('<li class="l2"><a href="#%s">%s</a></li>' % (i, html.escape(t)) for i, t in toc)) if len(toc) > 1 else ""
        write(out_dir, "api/%s.html" % slug(n), page(n, "\n".join(parts), "api/%s.html" % slug(n), "../", api_modules, toc_block,
                                                    textwrap.shorten("%s: %s" % (n, ", ".join(names) or "module"), 160, placeholder="…")))


def member(m, module, owner, page_url):
    sig = m.get("rendered") or m["name"]
    mid = "m-%s-%s" % (owner or "fn", re.sub(r"[^A-Za-z0-9_]", lambda c: "_%x" % ord(c.group()), m["name"]))
    name = m["name"] if owner is None else "%s#%s" % (owner, m["name"])
    INDEX.append({"t": name, "u": "%s#%s" % (page_url, mid), "x": (m.get("doc") or sig).split("\n")[0][:160]})
    return '<div class="member" id="%s"><pre class="sig"><code>%s</code></pre>%s</div>' % (
        mid, html.escape(sig), doc_html(m.get("doc")))


def self_test():
    """A changelog entry with tags and an odd link in it comes out as text."""
    text = ('* a <b id="t">tag</b> [here](javascript:t()) and [there](https://example.com)\n\n'
            '<script>t()</script>\n\n## One <img src="t">\n\n## Two &lt;img src="t"&gt;\n')
    body, tokens = md(text, tags=False)
    out = rewrite_links(body, "CHANGELOG.md", "") + toc_html(tokens)
    for bad in ("<b ", "<script", "<img", 'href="javascript:'):
        assert bad not in out, out
    assert "&lt;script&gt;" in out and 'href="https://example.com"' in out, out
    img = '<img src="assets/../README.md">'
    assert copy_pictures(img, "CHANGELOG.md", os.devnull) == img
    assert "<kbd>" in md("<kbd>x</kbd>")[0]
    ld = json_ld("</script>")
    assert ld.count("</") == 1 and json.loads(ld.split(">", 1)[1][:-len("</script>")])["description"] == "</script>", ld
    assert "ld+json" in seo_html("t", "d", "index.html") and "ld+json" not in seo_html("t", "d", "layout.html")
    full = full_markdown("docs/layout.md", '<div class="pair" markdown="1">\n<!-- shot: a | b -->\n[a](#x) [b](index.md) '
                         '[c](../ROADMAP.md) ![d](../assets/e.png) `[f](g.md)`\n</div>\n```\n<div>[h](i.md)\n```\n')
    assert full == ("Page: %slayout.html\n\n[a](%slayout.html#x) [b](%s) [c](%sroadmap.html) ![d](%simg/e.png) `[f](g.md)`\n\n"
                    "```\n<div>[h](i.md)\n```\n" % ((SITE,) * 5)), full
    print("self-test OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "_site"))
    ap.add_argument("--api", help="iyi doc --json output; run iyi when left out")
    ap.add_argument("--shots", help="folder of examples/docs_shots.iyi's BMPs; pages show no screenshots without it")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    if args.api:
        api = json.load(open(args.api, encoding="utf-8"))
    else:
        api = json.loads(subprocess.run(["iyi", "doc", "--json"], cwd=ROOT, check=True,
                                        capture_output=True, text=True).stdout)
    api_modules = {m["module"] for m in api["modules"]}

    if os.path.isdir(args.out):
        shutil.rmtree(args.out)
    os.makedirs(args.out)

    if args.shots:
        convert_shots(args.shots, args.out)

    about = {}
    full = []
    for src, (out, title) in PAGES.items():
        text = open(os.path.join(ROOT, src), encoding="utf-8").read()
        if src in CODE_FROM:
            check_code(src, text)
        body, tokens = md(text, tags=src not in PLAIN)
        body = copy_pictures(rewrite_links(body, src, ""), src, args.out)
        index_page(title, out, body)
        write(args.out, out, page(title, body, out, "", api_modules, toc_html(tokens), first_paragraph(body)))
        about[out] = first_paragraph(body)
        if src not in PLAIN:
            full.append(full_markdown(src, text))

    api_pages(args.out, api, api_modules)

    write(args.out, "search.json", json.dumps(INDEX, ensure_ascii=False, separators=(",", ":")))
    shutil.copy(os.path.join(ROOT, "docs/site/style.css"), os.path.join(args.out, "style.css"))
    shutil.copy(os.path.join(ROOT, "docs/site/search.js"), os.path.join(args.out, "search.js"))
    shutil.copy(os.path.join(ROOT, "assets/logo.svg"), os.path.join(args.out, "logo.svg"))
    shutil.copy(os.path.join(ROOT, "assets/readme/social.png"), os.path.join(args.out, "img"))
    write(args.out, "404.html", page("Not found", "<h1>Not found</h1><p>No page here. Start from the "
                                     '<a href="/">overview</a>.</p>', "", "/", api_modules))
    pages = [out for out, _ in PAGES.values()] + ["api/index.html"] + sorted(
        "api/%s.html" % slug(m) for m in api_modules if m.startswith("kilim"))
    write(args.out, "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' %
          "".join("<url><loc>%s</loc></url>\n" % page_url(p) for p in pages))
    write(args.out, "robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE)
    # The guides for language models: llmstxt.org.
    write(args.out, "llms-full.txt", "\n".join(full))
    write(args.out, "llms.txt", "# kilim\n\n> %s\n\nSource: %s\nAll guides in one file: %sllms-full.txt\n" % (ABOUT, REPO, SITE) + "".join(
        "\n## %s\n\n%s" % (section, "".join("- [%s](%s): %s\n" % (t, page_url(o), about[o]) for _, o, t in items))
        for section, items in NAV) + "\n## API\n\n- [API reference](%s): Every public module, type and method.\n" % page_url("api/index.html"))
    print("built %d pages into %s" % (len(PAGES) + len(api_modules), args.out))


if __name__ == "__main__":
    sys.exit(main())
