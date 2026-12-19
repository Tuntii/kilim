#!/usr/bin/env python3
"""Builds the documentation site (kilim.rustapi.cloud) into _site/.

The guides are the Markdown files in docs/, plus ROADMAP.md and CHANGELOG.md;
the API reference comes from `iyi doc --json`. Needs Python 3 with the
`markdown` and `pygments` packages, and iyi on PATH (or --api FILE).

    python3 scripts/build-docs.py [--out _site] [--api api.json]
"""

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/Tuntii/kilim"

# (section, [(source relative to ROOT, output page, title)])
NAV = [
    ("Getting started", [
        ("docs/index.md", "index.html", "Overview"),
        ("docs/quick-start.md", "quick-start.html", "Quick start"),
        ("docs/installation.md", "installation.html", "Installation"),
    ]),
    ("Guides", [
        ("docs/layout.md", "layout.html", "Layout"),
        ("docs/widgets.md", "widgets.html", "Widgets"),
        ("docs/text.md", "text.html", "Text and fonts"),
        ("docs/windows.md", "windows.html", "Windows, timers and threads"),
        ("docs/drag-and-drop.md", "drag-and-drop.html", "Drag and drop"),
        ("docs/theming.md", "theming.html", "Theming"),
        ("docs/images.md", "images.html", "Images"),
        ("docs/custom-widgets.md", "custom-widgets.html", "Custom widgets"),
        ("docs/platforms.md", "platforms.html", "Platforms and performance"),
    ]),
    ("Project", [
        ("ROADMAP.md", "roadmap.html", "Roadmap"),
        ("CHANGELOG.md", "changelog.html", "Changelog"),
        ("docs/contributing.md", "contributing.html", "Contributing"),
    ]),
]
PAGES = {src: (out, title) for _, items in NAV for src, out, title in items}

# API modules by group; anything not named lands in "Internals".
API_GROUPS = [
    ("Facade", ["kilim"]),
    ("Widgets", ["kilim/label", "kilim/button", "kilim/checkbox", "kilim/textbox", "kilim/text_area",
                 "kilim/dropdown", "kilim/list_view", "kilim/scroll", "kilim/box", "kilim/image_view",
                 "kilim/dialog"]),
    ("Core", ["kilim/widget", "kilim/ui", "kilim/canvas", "kilim/event", "kilim/geom", "kilim/theme",
              "kilim/image", "kilim/inbox", "kilim/timers", "kilim/clipboard", "kilim/testing"]),
    ("Windows", ["kilim/win_window", "kilim/mac_window", "kilim/x11_window", "kilim/sdl_window"]),
]


def version():
    s = open(os.path.join(ROOT, "docs/quick-start.md"), encoding="utf-8").read()
    m = re.search(r"github\.com/tuntii/kilim (v[0-9.]+)", s)
    return m.group(1) if m else ""


def md(text):
    text = re.sub(r"^```iyi\b", "```crystal", text, flags=re.M)  # Pygments reads iyi as Crystal
    conv = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "codehilite"], extension_configs={
        "toc": {"permalink": "#", "toc_depth": "2-3"},
        "codehilite": {"css_class": "hl", "guess_lang": False},
    })
    body = conv.convert(text)
    return body, conv.toc_tokens


def rewrite_links(body, src, prefix):
    """Links between pages become .html; links to other repo files go to GitHub."""
    base = os.path.dirname(src)

    def fix(m):
        url = m.group(1)
        if re.match(r"^([a-z]+:|#|/)", url):
            return m.group(0)
        if url.startswith("api/"):
            return 'href="%s%s"' % (prefix, url)
        path, _, frag = url.partition("#")
        target = os.path.normpath(os.path.join(base, path)).replace("\\", "/")
        if target in PAGES:
            new = prefix + PAGES[target][0]
        elif target == "README.md":
            new = REPO + "#readme"
        else:
            new = "%s/blob/master/%s" % (REPO, target)
        return 'href="%s%s"' % (new, "#" + frag if frag else "")

    return re.sub(r'href="([^"]+)"', fix, body)


def toc_html(tokens):
    items = []
    for t in tokens:
        for h in [t] + t.get("children", []):
            if h["level"] in (2, 3):
                items.append('<li class="l%d"><a href="#%s">%s</a></li>' % (h["level"], h["id"], h["name"]))
    return '<nav class="toc"><p>On this page</p><ul>%s</ul></nav>' % "".join(items) if len(items) > 1 else ""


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


def page(title, body, current, prefix, api_modules, toc=""):
    tpl = open(os.path.join(ROOT, "docs/site/template.html"), encoding="utf-8").read()
    return (tpl.replace("{{title}}", html.escape(title))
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
    write(out_dir, "api/index.html", page("API reference", "\n".join(idx), "api/index.html", "../", api_modules))

    for n, a in mods.items():
        parts = ['<h1><code>%s</code></h1>' % n,
                 '<p class="import"><code>import github.com/tuntii/kilim%s</code></p>' % ("" if n == "kilim" else "/" + n),
                 '<p><a href="%s/blob/master/%s.iyi">Source</a></p>' % (REPO, n)]
        toc = []
        if a["functions"]:
            parts.append('<h2 id="functions">Functions</h2>')
            toc.append(("functions", "Functions"))
            for f in sorted(a["functions"], key=lambda f: f["name"]):
                parts.append(member(f))
        for t in sorted(a["types"], key=lambda t: t["name"]):
            if t.get("visibility") != "pub":
                continue
            tid = "type-" + t["name"]
            toc.append((tid, t["name"]))
            parts.append('<h2 id="%s"><span class="kind">%s</span> %s</h2>' % (tid, html.escape(t["kind"]), t["name"]))
            parts.append(doc_html(t.get("doc")))
            for m in sorted(t.get("methods", []), key=lambda m: (m["name"] != "initialize", m["name"])):
                parts.append(member(m))
        toc_block = ('<nav class="toc"><p>On this page</p><ul>%s</ul></nav>' %
                     "".join('<li class="l2"><a href="#%s">%s</a></li>' % (i, html.escape(t)) for i, t in toc)) if len(toc) > 1 else ""
        write(out_dir, "api/%s.html" % slug(n), page(n, "\n".join(parts), "api/%s.html" % slug(n), "../", api_modules, toc_block))


def member(m):
    sig = m.get("rendered") or m["name"]
    return '<div class="member"><pre class="sig"><code>%s</code></pre>%s</div>' % (html.escape(sig), doc_html(m.get("doc")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "_site"))
    ap.add_argument("--api", help="iyi doc --json output; run iyi when left out")
    args = ap.parse_args()

    if args.api:
        api = json.load(open(args.api, encoding="utf-8"))
    else:
        api = json.loads(subprocess.run(["iyi", "doc", "--json"], cwd=ROOT, check=True,
                                        capture_output=True, text=True).stdout)
    api_modules = {m["module"] for m in api["modules"]}

    if os.path.isdir(args.out):
        shutil.rmtree(args.out)
    os.makedirs(args.out)

    for src, (out, title) in PAGES.items():
        text = open(os.path.join(ROOT, src), encoding="utf-8").read()
        body, tokens = md(text)
        body = rewrite_links(body, src, "")
        write(args.out, out, page(title, body, out, "", api_modules, toc_html(tokens)))

    api_pages(args.out, api, api_modules)

    shutil.copy(os.path.join(ROOT, "docs/site/style.css"), os.path.join(args.out, "style.css"))
    shutil.copy(os.path.join(ROOT, "assets/logo.svg"), os.path.join(args.out, "logo.svg"))
    write(args.out, "404.html", page("Not found", "<h1>Not found</h1><p>No page here. Start from the "
                                     '<a href="/">overview</a>.</p>', "", "/", api_modules))
    print("built %d pages into %s" % (len(PAGES) + len(api_modules), args.out))


if __name__ == "__main__":
    sys.exit(main())
