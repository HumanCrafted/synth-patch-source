#!/usr/bin/env python3
"""Assemble the GitHub Pages site in _site/.

- Renders site/content.md (all the page's text) into site/template.html (the
  layout) as _site/index.html. The format is described at the top of
  content.md. Anything it doesn't recognise stops the build with the line
  number, so nothing is dropped quietly.
- Copies the rest of site/ (styles, favicon, CNAME), plus the repo's examples,
  modules, parts and doc images, so the page can show them and every file is
  served at a stable URL (source.synthpatch.io/modules/...).

Standard library only.
"""
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = ROOT / "_site"

LIST_LABELS = {"Menu", "Buttons", "Links"}
LABELS = LIST_LABELS | {
    "Title", "Description", "Share description",
    "Anchor", "Layout", "Note", "Caption", "Image", "Image in dark mode", "Image description",
    "Tag", "File", "Link", "Chips",
}
LAYOUTS = {"points", "formats", "stats", "cards"}
LABEL_RE = re.compile(r"^([A-Z][a-z]+(?: [a-z]+)*):(?:\s+(.*))?$")
LINK_ITEM_RE = re.compile(r"^- \[([^\]]+)\]\(([^)\s]+)\)$")


class ContentError(Exception):
    pass


# Inline markdown: `code`, **bold**, [text](url)

def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f"<code>{html.escape(part[1:-1], quote=False)}</code>")
            continue
        part = html.escape(part, quote=False)
        part = re.sub(
            r"\[([^\]]+)\]\(([^)\s]+)\)",
            lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>',
            part,
        )
        part = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
        out.append(part)
    return "".join(out)


def attr(text):
    return html.escape(text)


# Parsing: lines -> items. An item is ("para", text), ("code", lang, text),
# ("label", name, value), ("list", name, [(text, url)]), ("h1"|"h2"|"h3", text) or ("end",).

def parse(text):
    # Blank out the opening comment but keep its lines, so line numbers in errors match the file.
    text = re.sub(r"\A\s*<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    lines = text.split("\n")
    items = []
    para = []
    i = 0

    def flush():
        if para:
            items.append(("para", " ".join(l.strip() for l in para), para_line[0]))
            para.clear()

    para_line = [0]
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        n = i + 1
        if line.startswith("```"):
            flush()
            lang = line[3:].strip()
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i].rstrip())
                i += 1
            if i == len(lines):
                raise ContentError(f"line {n}: code block is never closed with ```")
            items.append(("code", lang, "\n".join(body), n))
            i += 1
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.+)$", line)
        if m:
            flush()
            items.append((f"h{len(m.group(1))}", m.group(2).strip(), n))
            i += 1
            continue
        if line.strip() == "---":
            flush()
            items.append(("end", n))
            i += 1
            continue
        m = LABEL_RE.match(line)
        if m and not para:
            name, value = m.group(1), (m.group(2) or "").strip()
            if name in LIST_LABELS:
                if value:
                    raise ContentError(f"line {n}: {name}: takes a list on the lines below it")
                entries = []
                i += 1
                while i < len(lines) and lines[i].startswith("- "):
                    lm = LINK_ITEM_RE.match(lines[i].rstrip())
                    if not lm:
                        raise ContentError(f"line {i + 1}: expected - [text](url) under {name}:")
                    entries.append((lm.group(1), lm.group(2)))
                    i += 1
                if not entries:
                    raise ContentError(f"line {n}: {name}: has no - [text](url) lines under it")
                items.append(("list", name, entries, n))
                continue
            if name in LABELS:
                if not value:
                    raise ContentError(f"line {n}: {name}: has no value")
                items.append(("label", name, value, n))
                i += 1
                continue
            if len(name.split()) <= 3 and len(line) < 80:
                raise ContentError(f'line {n}: "{name}:" isn\'t a known label ({", ".join(sorted(LABELS))})')
        if line.startswith("- "):
            raise ContentError(f"line {n}: a list needs a label above it (Buttons:, Links: or Menu:)")
        if not para:
            para_line[0] = n
        para.append(line)
        i += 1
    flush()
    return items


# Rendering helpers

def buttons(entries):
    out = []
    for k, (text, url) in enumerate(entries):
        cls = "button primary" if k == 0 else "button"
        out.append(f'<a class="{cls}" href="{attr(url)}">{inline(text)}</a>')
    return '<div class="actions">\n  ' + "\n  ".join(out) + "\n</div>"


def links(entries, extra=""):
    cls = f"links {extra}".strip()
    return f'<p class="{cls}">' + " ".join(f'<a href="{attr(u)}">{inline(t)}</a>' for t, u in entries) + "</p>"


def code(lang, body, small=False):
    cls = ' class="json"' if lang == "json" else ""
    box = "code small" if small else "code"
    return f'<div class="{box}">\n<pre><code{cls}>{html.escape(body, quote=False)}</code></pre>\n</div>'


def file_header(value):
    m = re.match(r"^(.*?)\s*\(([^)]+)\)$", value)
    path, note = (m.group(1), m.group(2)) if m else (value, "")
    note_html = f" <span>{html.escape(note)}</span>" if note else ""
    return f'<div class="file">{html.escape(path)}{note_html}</div>'


def unexpected(item, where):
    kind = item[0]
    what = f"{item[1]}:" if kind in ("label", "list") else {"para": "text", "code": "code block"}.get(kind, kind)
    raise ContentError(f"line {item[-1]}: {what} isn't used {where}")


# Pieces of the page

def render_hero(items):
    title = None
    paras, out_after = [], []
    image = {}
    for it in items:
        if it[0] == "h1":
            title = it[1]
        elif it[0] == "para":
            paras.append(it[1])
        elif it[0] == "list" and it[1] == "Buttons":
            out_after.append(buttons(it[2]))
        elif it[0] == "label" and it[1] == "Note":
            out_after.append(f'<p class="meta">{inline(it[2])}</p>')
        elif it[0] == "label" and it[1] in ("Image", "Image in dark mode", "Image description", "Caption"):
            image[it[1]] = it[2]
        else:
            unexpected(it, "in the headline section")
    if not title:
        raise ContentError('the page needs a "# " headline')
    out = [f"<h1>{inline(title)}</h1>"]
    out += [f'<p class="lead">{inline(p)}</p>' for p in paras[:1]]
    out += [f"<p>{inline(p)}</p>" for p in paras[1:]]
    out += out_after
    if image:
        out.append(figure(image, "panel"))
    return '<section class="hero wrap">\n' + "\n".join(out) + "\n</section>"


def figure(image, cls):
    """An Image:, with its optional dark-mode version, description and caption."""
    if "Image" not in image:
        raise ContentError("Image in dark mode:, Image description: or Caption: needs an Image: line")
    dark = image.get("Image in dark mode")
    source = f'<source srcset="{attr(dark)}" media="(prefers-color-scheme: dark)">' if dark else ""
    lazy = "" if cls == "panel" else ' loading="lazy"'
    return (
        f'<figure class="{cls}"><picture>'
        + source
        + f'<img src="{attr(image["Image"])}"{image_size(image["Image"])} alt="{attr(image.get("Image description", ""))}"{lazy}>'
        + "</picture>"
        + (f"<figcaption>{inline(image['Caption'])}</figcaption>" if "Caption" in image else "")
        + "</figure>"
    )


def image_size(path):
    """width/height attributes from a PNG's header, so the page doesn't jump as images load."""
    # Paths are as served: repo folders (examples/...) or files in site/ (images/...).
    f = next((p for p in (ROOT / path, SITE / path) if p.exists()), None)
    if f is None:
        raise ContentError(f"image not found: {path}")
    data = f.read_bytes()[:30]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        return f' width="{w}" height="{h}"'
    if data[:4] == b"RIFF" and data[8:16] == b"WEBPVP8 ":
        w = int.from_bytes(data[26:28], "little") & 0x3FFF
        h = int.from_bytes(data[28:30], "little") & 0x3FFF
        return f' width="{w}" height="{h}"'
    return ""


def render_block(layout, title, items):
    """One ### block, laid out for its section."""
    labels = {it[1]: it for it in items if it[0] == "label"}
    if layout == "points":
        body = []
        for it in items:
            if it[0] == "para":
                body.append(f"<p>{inline(it[1])}</p>")
            else:
                unexpected(it, "in a points block")
        return f"<div>\n<h3>{inline(title)}</h3>\n" + "\n".join(body) + "\n</div>"

    if layout == "stats":
        link = labels.get("Link")
        paras = [it for it in items if it[0] == "para"]
        for it in items:
            if it[0] not in ("para",) and not (it[0] == "label" and it[1] == "Link"):
                unexpected(it, "in a stats block")
        if not link or len(paras) != 1:
            raise ContentError(f'stat "{title}" needs a Link: and one line of text')
        return f'<a class="stat" href="{attr(link[2])}"><b>{inline(title)}</b><span>{inline(paras[0][1])}</span></a>'

    if layout == "formats":
        text, side = [], []
        tag = ""
        for it in items:
            if it[0] == "label" and it[1] == "Tag":
                tag = f' <span class="tag">{html.escape(it[2])}</span>'
            elif it[0] == "para":
                text.append(f"<p>{inline(it[1])}</p>")
            elif it[0] == "list" and it[1] == "Links":
                text.append(links(it[2]))
            elif it[0] == "label" and it[1] == "File":
                side.append(file_header(it[2]))
            elif it[0] == "code":
                cls = ' class="json"' if it[1] == "json" else ""
                side.append(f"<pre><code{cls}>{html.escape(it[2], quote=False)}</code></pre>")
            else:
                unexpected(it, "in a formats block")
        return (
            '<div class="format">\n<div class="format-text">\n'
            + f"<h3>{inline(title)}{tag}</h3>\n" + "\n".join(text)
            + '\n</div>\n<div class="code">\n' + "\n".join(side) + "\n</div>\n</div>"
        )

    if layout == "cards":
        body = []
        img = {}
        for it in items:
            if it[0] == "para":
                body.append(f"<p>{inline(it[1])}</p>")
            elif it[0] == "code":
                body.append(code(it[1], it[2], small=True))
            elif it[0] == "label" and it[1] == "Note":
                body.append(f'<p class="note">{inline(it[2])}</p>')
            elif it[0] == "label" and it[1] in ("Image", "Image description"):
                img[it[1]] = it[2]
                if it[1] == "Image":
                    body.append("{{image}}")
            elif it[0] == "list" and it[1] == "Links":
                body.append(links(it[2]))
            else:
                unexpected(it, "in a card")
        html_body = "\n".join(body)
        if "Image" in img:
            tag = f'<img class="shot" src="{attr(img["Image"])}"{image_size(img["Image"])} alt="{attr(img.get("Image description", ""))}" loading="lazy">'
            html_body = html_body.replace("{{image}}", tag)
        return f'<div class="card">\n<h3>{inline(title)}</h3>\n{html_body}\n</div>'

    raise ContentError(f'"### {title}" needs a Layout: in its section')


GROUP_CLASS = {"points": "points", "stats": "stats", "cards": "cards"}


def render_section(title, items):
    anchor = layout = None
    head, blocks, tail = [], [], []
    current = None
    state = "head"
    for it in items:
        if it[0] == "label" and it[1] == "Anchor":
            anchor = it[2]
            continue
        if it[0] == "label" and it[1] == "Layout":
            layout = it[2]
            if layout not in LAYOUTS:
                raise ContentError(f"line {it[-1]}: Layout: is one of {', '.join(sorted(LAYOUTS))}")
            continue
        if it[0] == "h3":
            current = (it[1], [])
            blocks.append(current)
            state = "blocks"
            continue
        if it[0] == "end":
            state = "tail"
            continue
        if state == "blocks":
            current[1].append(it)
        else:
            (head if state == "head" else tail).append(it)

    def loose(part, first_is_lead):
        out = []
        lead_done = not first_is_lead
        image = {}

        def flush_image():
            if image:
                out.append(figure(image, "shot-wide"))
                image.clear()

        for it in part:
            if it[0] == "label" and it[1] in ("Image", "Image in dark mode", "Image description", "Caption"):
                image[it[1]] = it[2]
                continue
            flush_image()
            if it[0] == "para":
                if not lead_done:
                    out.append(f'<p class="lead">{inline(it[1])}</p>')
                    lead_done = True
                else:
                    out.append(f"<p>{inline(it[1])}</p>")
            elif it[0] == "list" and it[1] == "Buttons":
                out.append(buttons(it[2]))
            elif it[0] == "list" and it[1] == "Links":
                out.append(links(it[2], "lead-links"))
            elif it[0] == "label" and it[1] == "Chips":
                chips = "".join(f"<li>{inline(c.strip())}</li>" for c in it[2].split(","))
                out.append(f'<ul class="chips">{chips}</ul>')
            elif it[0] == "code":
                out.append(code(it[1], it[2]))
            else:
                unexpected(it, f'in "## {title}"')
        flush_image()
        return out

    out = [f"<h2>{inline(title)}</h2>"] + loose(head, True)
    if blocks:
        if not layout:
            raise ContentError(f'"## {title}" has ### blocks, so it needs a Layout:')
        rendered = [render_block(layout, t, its) for t, its in blocks]
        if layout == "formats":
            out += rendered
        else:
            out.append(f'<div class="{GROUP_CLASS[layout]}">\n' + "\n".join(rendered) + "\n</div>")
    out += loose(tail, False)
    id_attr = f' id="{attr(anchor)}"' if anchor else ""
    cls = f"{anchor} wrap" if anchor else "wrap"
    return f'<section class="{cls}"{id_attr}>\n' + "\n".join(out) + "\n</section>"


def render(text):
    items = parse(text)
    page, hero, sections = {}, [], []
    menu = None
    target = "page"
    for it in items:
        if it[0] == "h1":
            target = "hero"
        elif it[0] == "h2":
            sections.append((it[1], []))
            target = "section"
            continue
        if target == "page":
            if it[0] == "label" and it[1] in ("Title", "Description", "Share description"):
                page[it[1]] = it[2]
            elif it[0] == "list" and it[1] == "Menu":
                menu = it[2]
            else:
                unexpected(it, "before the # headline")
        elif target == "hero":
            hero.append(it)
        else:
            sections[-1][1].append(it)
    for need in ("Title", "Description"):
        if need not in page:
            raise ContentError(f"{need}: is missing from the top of the file")
    main = [render_hero(hero)] + [render_section(t, its) for t, its in sections]
    menu_html = "\n        ".join(f'<a href="{attr(u)}">{inline(t)}</a>' for t, u in (menu or []))
    return {
        "title": attr(page["Title"]),
        "description": attr(page["Description"]),
        "share_description": attr(page.get("Share description", page["Description"])),
        "menu": menu_html,
        "main": "\n\n".join(main),
    }


def main():
    try:
        slots = render((SITE / "content.md").read_text())
    except ContentError as e:
        sys.exit(f"site/content.md: {e}")
    page = (SITE / "template.html").read_text()
    for key, value in slots.items():
        page = page.replace("{{" + key + "}}", value)
    placeholders = sorted(set(re.findall(r"[\w.-]*-placeholder", page)))
    if placeholders:
        print(f"Warning: the page still has placeholders: {', '.join(placeholders)}", file=sys.stderr)
    left = re.findall(r"\{\{\w+\}\}", page)
    if left:
        sys.exit(f"site/template.html: nothing fills {', '.join(left)}")

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE, OUT, ignore=shutil.ignore_patterns("content.md", "template.html", ".DS_Store"))
    (OUT / "index.html").write_text(page)
    for folder in ("examples", "modules", "parts"):
        shutil.copytree(ROOT / folder, OUT / folder, ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copytree(ROOT / "docs" / "images", OUT / "docs" / "images", ignore=shutil.ignore_patterns(".DS_Store"))
    print("Built _site/ from site/content.md")


if __name__ == "__main__":
    main()
