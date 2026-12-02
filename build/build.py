#!/usr/bin/env python3
"""Build The Kaamchor Protocol.

    python3 build/build.py            # HTML + PDF + poster
    python3 build/build.py --no-pdf   # skip headless Chrome

Reads constitution/, doctrine/, playbooks/ and CHANGELOG.md (read-only) and writes:
    dist/kaamchor-protocol.html          single self-contained file
    dist/kaamchor-protocol.pdf           via headless Chrome (skipped if Chrome is missing)
    dist/kaamchor-protocol-poster.html   one-page card (+ .pdf)

Markdown is converted with the `markdown` package, installed into build/.venv on
first run. If that fails, a small built-in converter is used instead.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import importlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
DIST = ROOT / "dist"
DIAGRAM_DIR = BUILD / "diagrams"
VENV = BUILD / ".venv"
CHROME_MAC = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

TITLE = "The Kaamchor Protocol"
SUBTITLE = "A framework for integrating networks, data, intelligence and interfaces"

# name -> (figure number, caption, default file-stem prefix, default position)
DIAGRAMS = {
    "stack": (1, "The stack", "B1-", "after-first-p"),
    "two-paths": (2, "Two paths: every domain has a primary and a fallback", "B3-", "top"),
    "tier-ladder": (3, "The tier ladder: T0 to T3", "B4-", "top"),
}
MARKER_RE = re.compile(r"^[ \t]*<!--\s*diagram:\s*([\w-]+)\s*-->[ \t]*$", re.M)
TOKEN = "KPDIAGRAM-{}-KPEND"
TOKEN_P_RE = re.compile(r"<p>\s*KPDIAGRAM-([\w-]+?)-KPEND\s*</p>")


def log(msg: str) -> None:
    print(f"[build] {msg}")


# ---------------------------------------------------------------------------
# Dependency bootstrap
# ---------------------------------------------------------------------------

def load_markdown():
    """Return the `markdown` module, bootstrapping build/.venv if needed, else None."""
    try:
        import markdown  # type: ignore
        return markdown
    except ImportError:
        pass
    if os.environ.get("KP_NO_BOOTSTRAP"):
        return None
    py = VENV / "bin" / "python"
    in_venv = Path(sys.prefix).resolve() == VENV.resolve()
    try:
        if not py.exists():
            log("creating build/.venv (first run) ...")
            venv.EnvBuilder(with_pip=True, clear=True).create(VENV)
        check = subprocess.run([str(py), "-c", "import markdown"], capture_output=True)
        if check.returncode != 0:
            log("installing the `markdown` package into build/.venv ...")
            subprocess.run([str(py), "-m", "pip", "install", "-q", "--disable-pip-version-check",
                            "markdown>=3.5"], check=True, timeout=300)
        if in_venv:
            importlib.invalidate_caches()
            import markdown  # type: ignore
            return markdown
        os.environ["KP_NO_BOOTSTRAP"] = "1"
        os.execv(str(py), [str(py), str(Path(__file__).resolve()), *sys.argv[1:]])
    except Exception as exc:  # network down, no pip, etc.
        log(f"WARNING: could not set up the markdown package ({exc}); using built-in converter.")
    return None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def slugify(text: str, sep: str = "-") -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[\s_-]+", sep, text).strip(sep) or "section"


def strip_md(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: m.group(1) or m.group(2), text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)\*(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_(?!\s)(.+?)_(?!\w)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def natural_key(p: Path):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace").lstrip("﻿").replace("\r\n", "\n")


def fmt_date(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%B %Y')}"


FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([\w+#.-]*)")
LIST_RE = re.compile(r"^( *)([-*+]|\d{1,9}[.)])[ \t]+(.*)$")
HR_RE = re.compile(r"^ {0,3}([-*_])([ \t]*\1){2,}[ \t]*$")


def outside_fences(text: str, fn) -> str:
    """Apply fn(line) -> line to every line not inside a fenced code block."""
    out, fence = [], None
    for line in text.split("\n"):
        m = FENCE_RE.match(line)
        if fence:
            out.append(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if m:
            fence = m.group(1)
            out.append(line)
            continue
        out.append(fn(line))
    return "\n".join(out)


def normalize_markdown(text: str) -> str:
    """Make CommonMark-style input safe for Python-Markdown:
    - re-indent nested lists to 4 spaces per level (writers often use 2 or 3),
    - insert blank lines before lists, tables and fences that follow a paragraph,
    - shift every heading down one level (file H1 -> document H2, ## -> H3 ...)."""
    text = text.replace("\t", "    ")
    lines = text.split("\n")
    out: list[str] = []
    stack: list[int] = []  # marker indents of open list items
    fence = None
    prev = ""
    for line in lines:
        m_f = FENCE_RE.match(line)
        if fence:
            out.append(line)
            if m_f and m_f.group(1)[0] == fence[0] and len(m_f.group(1)) >= len(fence):
                fence = None
            prev = line
            continue
        if m_f:
            if prev.strip() and not stack:
                out.append("")
            fence = m_f.group(1)
            out.append(line)
            prev = line
            continue
        if not line.strip():
            out.append(line)
            prev = line
            continue
        indent = len(line) - len(line.lstrip(" "))
        m = LIST_RE.match(line) if not HR_RE.match(line) else None
        if m:
            if not stack and prev.strip() and not LIST_RE.match(prev):
                out.append("")
            while stack and indent < stack[-1]:
                stack.pop()
            if stack and indent == stack[-1]:
                stack.pop()
            level = len(stack)
            stack.append(indent)
            out.append(" " * (4 * level) + m.group(2) + " " + m.group(3))
        elif stack and indent > 0:
            while stack and indent <= stack[-1]:
                stack.pop()
            out.append(" " * (4 * len(stack)) + line.lstrip(" "))
        else:
            if indent == 0:
                stack = []
            if line.lstrip().startswith("|") and prev.strip() and not prev.lstrip().startswith("|"):
                out.append("")
            out.append(line)
        prev = line
    text = "\n".join(out)
    return outside_fences(text, lambda l: re.sub(r"^(#{1,5})(?=[ \t])", r"#\1", l))


# ---------------------------------------------------------------------------
# Fallback converter (used only if the markdown package is unavailable)
# ---------------------------------------------------------------------------

def _inline(text: str) -> str:
    stash: list[str] = []

    def keep(s: str) -> str:
        stash.append(s)
        return f"\x00{len(stash) - 1}\x00"

    text = re.sub(r"(`+)(.+?)\1", lambda m: keep("<code>" + html.escape(m.group(2).strip()) + "</code>"), text)
    text = re.sub(r"<!--.*?-->", lambda m: keep(m.group(0)), text)
    text = re.sub(r"<(https?://[^>\s]+)>",
                  lambda m: keep(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)",
                  lambda m: keep(f'<a href="{html.escape(m.group(2))}">') + m.group(1) + keep("</a>"), text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: f"<strong>{m.group(1) or m.group(2)}</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<!\s)\*(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\w_])_(?![\s_])(.+?)(?<!\s)_(?![\w_])", r"<em>\1</em>", text)
    text = re.sub(r"(?: {2,}|\\)\n", "<br>\n", text)
    while "\x00" in text:
        text = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)
    return text


def _cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{1,}:?\s*(\|\s*:?-{1,}:?\s*)*\|?\s*$")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _starts_block(lines: list[str], i: int) -> bool:
    line = lines[i]
    return bool(FENCE_RE.match(line) or re.match(r"^#{1,6}\s", line) or HR_RE.match(line)
                or line.lstrip().startswith(">") or LIST_RE.match(line)
                or ("|" in line and i + 1 < len(lines) and _TABLE_SEP.match(lines[i + 1]) and "-" in lines[i + 1]))


def _blocks(lines: list[str], prefix: str, slugs: set) -> str:
    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = FENCE_RE.match(line)
        if m:
            fence, lang, body = m.group(1), m.group(2), []
            i += 1
            while i < n and not lines[i].lstrip().startswith(fence):
                body.append(lines[i])
                i += 1
            i += 1
            cls = f' class="language-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(body))}\n</code></pre>")
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            lvl, txt = len(m.group(1)), m.group(2)
            sid = base = f"{prefix}-{slugify(txt)}"
            k = 1
            while sid in slugs:
                sid = f"{base}_{k}"
                k += 1
            slugs.add(sid)
            out.append(f'<h{lvl} id="{sid}">{_inline(txt)}</h{lvl}>')
            i += 1
            continue
        if HR_RE.match(line):
            out.append("<hr>")
            i += 1
            continue
        if line.lstrip().startswith(">"):
            body = []
            while i < n and lines[i].strip() and (lines[i].lstrip().startswith(">") or not _starts_block(lines, i)):
                body.append(re.sub(r"^\s*> ?", "", lines[i]))
                i += 1
            out.append("<blockquote>\n" + _blocks(body, prefix, slugs) + "\n</blockquote>")
            continue
        if "|" in line and i + 1 < n and _TABLE_SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
            head = _cells(line)
            aligns = []
            for c in _cells(lines[i + 1]):
                c = c.strip()
                aligns.append("center" if c.startswith(":") and c.endswith(":") else
                              "right" if c.endswith(":") else "left" if c.startswith(":") else "")
            i += 2
            rows = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(_cells(lines[i]))
                i += 1

            def st(j):
                a = aligns[j] if j < len(aligns) else ""
                return f' style="text-align: {a};"' if a else ""
            t = ["<table>", "<thead>", "<tr>"] + [f"<th{st(j)}>{_inline(c)}</th>" for j, c in enumerate(head)]
            t += ["</tr>", "</thead>", "<tbody>"]
            for r in rows:
                r = (r + [""] * len(head))[:len(head)]
                t.append("<tr>" + "".join(f"<td{st(j)}>{_inline(c)}</td>" for j, c in enumerate(r)) + "</tr>")
            t += ["</tbody>", "</table>"]
            out.append("\n".join(t))
            continue
        m = LIST_RE.match(line)
        if m:
            base = len(m.group(1))
            ordered = m.group(2)[0].isdigit()
            start = int(re.sub(r"\D", "", m.group(2))) if ordered else 1
            items: list[list[str]] = []
            while i < n:
                ln = lines[i]
                if not ln.strip():
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (_indent(lines[j]) > base or
                                  (LIST_RE.match(lines[j]) and _indent(lines[j]) == base)):
                        items[-1].append("")
                        i += 1
                        continue
                    break
                mm = LIST_RE.match(ln)
                if mm and len(mm.group(1)) == base and not HR_RE.match(ln):
                    if mm.group(2)[0].isdigit() != ordered:
                        break
                    items.append([mm.group(3)])
                elif _indent(ln) > base or not _starts_block(lines, i):
                    items[-1].append(ln)
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            attr = f' start="{start}"' if ordered and start != 1 else ""
            lis = []
            for it in items:
                rest = [l for l in it[1:]]
                ind = min((_indent(l) for l in rest if l.strip()), default=0)
                content = [it[0]] + [l[ind:] for l in rest]
                if "" in content:
                    inner = _blocks(content, prefix, slugs)
                else:
                    k = 1
                    while k < len(content) and not _starts_block(content, k):
                        k += 1
                    inner = _inline("\n".join(c.strip() for c in content[:k]))
                    if k < len(content):
                        inner += "\n" + _blocks(content[k:], prefix, slugs)
                lis.append(f"<li>{inner}</li>")
            out.append(f"<{tag}{attr}>\n" + "\n".join(lis) + f"\n</{tag}>")
            continue
        if line.lstrip().startswith("<"):
            body = []
            while i < n and lines[i].strip():
                body.append(lines[i])
                i += 1
            out.append("\n".join(body))
            continue
        para = []
        while i < n and lines[i].strip() and (not para or not _starts_block(lines, i)):
            para.append(lines[i].lstrip())
            i += 1
        out.append("<p>" + _inline("\n".join(para)) + "</p>")
    return "\n".join(out)


class Converter:
    def __init__(self, md_module):
        self.md = md_module

    def __call__(self, text: str, prefix: str) -> str:
        if self.md is None:
            return _blocks(text.split("\n"), prefix, set())
        m = self.md.Markdown(
            extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"],
            extension_configs={"toc": {"slugify": lambda v, sep: f"{prefix}{sep}{slugify(v, sep)}"}},
            output_format="html",
        )
        return m.convert(text)


# ---------------------------------------------------------------------------
# Source model
# ---------------------------------------------------------------------------

class Part:
    def __init__(self, path: Path | None, secno: str, sid: str, title: str, body: str, stub: bool):
        self.path, self.secno, self.id, self.title, self.body, self.stub = path, secno, sid, title, body, stub
        self.html = ""


def split_title(text: str) -> tuple[str | None, str]:
    """Remove and return the first H1 of a file."""
    m = re.search(r"^#[ \t]+(.+?)[ \t#]*$", text, re.M)
    if not m:
        return None, text
    return m.group(1).strip(), text[:m.start()] + text[m.end():]


def clean_title(raw: str | None, path: Path, secno: str) -> str:
    if raw:
        t = strip_md(raw)
        t = re.sub(r"^(§\s*)?" + re.escape(secno) + r"\b[\s.:·|—–-]*", "", t, flags=re.I).strip()
    else:
        t = ""
    if not t:
        stem = re.sub(r"^(KP-C-\d+|[A-Z]\d+)[-_ ]*", "", path.stem)
        t = stem.replace("-", " ").replace("_", " ")
    if t == t.lower():
        t = t[:1].upper() + t[1:]
    return t


def is_stub(body: str) -> bool:
    b = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    b = re.sub(r"^\s*#+\s.*$", "", b, flags=re.M).strip()
    return len(b) < 40 or bool(re.fullmatch(r"(?i)\W*(todo|tbd|stub|draft pending)\W*", b))


def load_part(path: Path, secno: str, sid: str) -> Part:
    text = read(path)
    raw, body = split_title(text)
    return Part(path, secno, sid, clean_title(raw, path, secno), body, is_stub(body))


def load_layer(folder: str, pattern: str, secno_re: str) -> list[Part]:
    parts = []
    for p in sorted((ROOT / folder).glob(pattern), key=natural_key):
        m = re.match(secno_re, p.stem)
        secno = m.group(0) if m else p.stem
        parts.append(load_part(p, secno, slugify(p.stem)))
    return parts


def changelog_meta() -> tuple[str, str]:
    version, date = "v0.1 (draft)", fmt_date(dt.date.today())
    p = ROOT / "CHANGELOG.md"
    if not p.exists():
        return version, date
    for line in read(p).split("\n"):
        if line.startswith("## "):
            h = strip_md(line[3:])
            mv = re.search(r"(?<![\w.])v?(\d+\.\d+(?:\.\d+)?(?:-[0-9A-Za-z.]+)?)", h)
            if mv:
                version = "v" + mv.group(1)
                if "draft" in h.lower() and "draft" not in version.lower():
                    version += " (draft)"
            md = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", h)
            if md:
                try:
                    date = fmt_date(dt.date(*map(int, md.groups())))
                except ValueError:
                    pass
            else:
                mt = re.search(r"\b\d{1,2}\s+[A-Z][a-z]+\.?\s+\d{4}\b|\b[A-Z][a-z]+\.?\s+\d{1,2},?\s+\d{4}\b", h)
                if mt:
                    date = mt.group(0)
            break
    return version, date


# ---------------------------------------------------------------------------
# HTML assembly
# ---------------------------------------------------------------------------

def load_svg(name: str) -> str:
    p = DIAGRAM_DIR / f"{name}.svg"
    if not p.exists():
        log(f"WARNING: diagram {p.relative_to(ROOT)} not found")
        return f'<p class="stub">Diagram “{html.escape(name)}” is missing.</p>'
    svg = read(p)
    svg = re.sub(r"<\?xml.*?\?>\s*", "", svg, flags=re.S)
    svg = re.sub(r"<!DOCTYPE.*?>\s*", "", svg, flags=re.S)
    return svg.strip()


def figure(name: str, with_id: bool = True) -> str:
    num, caption, _, _ = DIAGRAMS.get(name, (0, name, "", ""))
    fid = f' id="fig-{name}"' if with_id else ""
    label = f'<span class="figno">Figure {num}</span> ' if num else ""
    return (f'<figure class="diagram"{fid}>{load_svg(name)}'
            f"<figcaption>{label}{html.escape(caption)}</figcaption></figure>")


def postprocess(part: Part, h: str, placed: set) -> str:
    # diagrams placed by marker
    def repl(m):
        name = m.group(1)
        first = name not in placed
        placed.add(name)
        return figure(name, with_id=first)
    h = TOKEN_P_RE.sub(repl, h)
    # tables scroll horizontally on narrow screens
    h = h.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    # cross-file links: ../constitution/A5-principles.md#x -> #a4-principles
    h = re.sub(r'href="(?:[^"#]*/)?((?:[A-Z]\d+|KP-C-\d+)[^"/#]*?)\.md(#[^"]*)?"',
               lambda m: f'href="#{slugify(m.group(1))}"', h)
    h = re.sub(r'href="(?:\.\./)?CHANGELOG\.md(#[^"]*)?"', 'href="#changelog"', h)
    # deep links for principles: #p1, #p2 ...
    if part.id.startswith("a4"):
        used: set[str] = set()

        def tr(m):
            pid = "p" + m.group(2)
            if pid in used:
                return m.group(0)
            used.add(pid)
            return f'<tr id="{pid}">{m.group(1)}'
        h = re.sub(r"<tr>(\s*<td[^>]*>(?:<strong>)?\s*P?(\d+)\.?\s*(?:</strong>)?\s*</td>)", tr, h)

        def hd(m):
            pid = "p" + m.group(3)
            if pid in used:
                return m.group(0)
            used.add(pid)
            return f'<span class="anchor" id="{pid}"></span>{m.group(0)}'
        h = re.sub(r"<h([3-6])([^>]*)>\s*(?:<strong>)?(?:Principle\s+)?P?(\d+)\b", hd, h)
    return h


def render_part(part: Part, convert: Converter, placed: set, defaults: dict[str, str]) -> str:
    body = MARKER_RE.sub(lambda m: "\n\n" + TOKEN.format(m.group(1)) + "\n\n", part.body)
    h = convert(normalize_markdown(body), part.id) if not part.stub else ""
    if part.stub:
        tokens = [TOKEN.format(n) for n in MARKER_RE.findall(part.body)]
        h = "".join(f"<p>{t}</p>" for t in tokens)
        h += ('<p class="stub">This section has not been drafted yet'
              f'{" (" + html.escape(part.path.relative_to(ROOT).as_posix()) + ")" if part.path else ""}.</p>')
    h = postprocess(part, h, placed)
    for name, where in defaults.items():
        if name in placed:
            continue
        placed.add(name)
        fig = figure(name)
        if where == "after-first-p" and "</p>" in h and not h.lstrip().startswith('<p class="stub"'):
            idx = h.index("</p>") + len("</p>")
            h = h[:idx] + "\n" + fig + h[idx:]
        else:
            h = fig + "\n" + h
    secno = f'<a class="secno" href="#{part.id}">{html.escape(part.secno)}</a>' if part.secno else ""
    cls = "part stub-part" if part.stub else "part"
    return (f'<section class="{cls}" id="{part.id}">\n'
            f'<h2 class="sec">{secno}<span class="sectitle">{html.escape(part.title)}</span></h2>\n'
            f"{h}\n</section>")


CSS = r"""
:root{
  --bg:#fbfaf7;--ink:#1c1b19;--muted:#5f5a51;--rule:#d9d3c7;--soft:#f2efe8;
  --accent:#8a5a1c;--link:#7a4a12;--code-bg:#f0ece3;--target:#f6ead6;
  --serif:"Iowan Old Style","Charter","Sitka Text",Cambria,Georgia,serif;
  --sans:-apple-system,BlinkMacSystemFont,"Inter","Segoe UI","Helvetica Neue",Arial,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
@media screen{:root{color-scheme:light dark}}
@media screen and (prefers-color-scheme:dark){
  :root{--bg:#161614;--ink:#e8e5dd;--muted:#a39e93;--rule:#3a3732;--soft:#1f1e1b;
        --accent:#d9a55b;--link:#e2b36f;--code-bg:#24221e;--target:#2b2418}
}
*{box-sizing:border-box}
html{background:var(--bg);scroll-padding-top:1.5rem}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--serif);font-size:1.0625rem;
     line-height:1.68;-webkit-text-size-adjust:100%;text-rendering:optimizeLegibility;
     font-variant-numeric:oldstyle-nums proportional-nums}
main{max-width:72ch;margin:0 auto;padding:4rem 16px 6rem}
a{color:var(--link);text-decoration-thickness:1px;text-underline-offset:.16em}
a:hover{text-decoration-thickness:2px}
p{margin:0 0 1em;hyphens:auto;overflow-wrap:break-word}
strong{font-weight:650}

/* title block */
.titleblock{padding-bottom:2.5rem;margin-bottom:2.5rem;border-bottom:3px double var(--ink)}
.kicker{font-family:var(--sans);font-size:.72rem;font-weight:700;letter-spacing:.14em;
        text-transform:uppercase;color:var(--accent);margin:0 0 1.25rem}
.doc-title{font-family:var(--serif);font-weight:600;font-size:clamp(2.2rem,6vw,3.1rem);
           line-height:1.05;letter-spacing:-.015em;margin:0}
.subtitle{font-style:italic;font-size:1.25rem;line-height:1.4;color:var(--muted);margin:.75rem 0 1.75rem}
.meta{display:flex;flex-wrap:wrap;gap:.5rem 2.5rem;margin:0 0 1.5rem;font-family:var(--sans);font-size:.9rem}
.meta div{display:flex;flex-direction:column}
.meta dt{font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:600}
.meta dd{margin:0;font-weight:600;font-variant-numeric:lining-nums tabular-nums}
.restriction{display:inline-block;font-family:var(--sans);font-size:.72rem;font-weight:700;
             letter-spacing:.12em;text-transform:uppercase;color:var(--accent);
             border:1.5px solid var(--accent);padding:.35rem .7rem;margin:0}

/* table of contents */
.toc{margin:0 0 3rem;font-family:var(--sans);font-size:.95rem}
.toc summary{cursor:pointer;font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;
             color:var(--muted);padding:.4rem 0;list-style-position:outside}
.toc ol{list-style:none;margin:0;padding:0}
.toc>details>ol>li{margin:1rem 0 0}
.toc .toc-layer{font-weight:700;color:var(--ink);text-decoration:none;display:block;
                border-bottom:1px solid var(--rule);padding-bottom:.3rem;margin-bottom:.3rem}
.toc .toc-layer span{color:var(--accent);margin-right:.5rem}
.toc li li a{display:grid;grid-template-columns:4.75rem 1fr auto;gap:.5rem;padding:.18rem 0;
             color:var(--ink);text-decoration:none;font-family:var(--serif);font-size:1rem}
.toc li li a:hover .t{text-decoration:underline}
.toc .no{font-family:var(--sans);font-weight:700;font-size:.82rem;color:var(--accent);padding-top:.12rem;
         font-variant-numeric:lining-nums tabular-nums}
.toc .pending{font-family:var(--sans);font-size:.68rem;letter-spacing:.08em;text-transform:uppercase;
              color:var(--muted);padding-top:.2rem}
.toc .empty{color:var(--muted);font-style:italic;font-family:var(--serif)}

/* layers and sections */
.layer{margin-top:5rem}
.layer-head{border-top:3px double var(--ink);padding-top:1.5rem;margin:0 0 1rem}
.layer-head .label{display:block;font-family:var(--sans);font-size:.75rem;font-weight:700;letter-spacing:.16em;
                   text-transform:uppercase;color:var(--accent);margin-bottom:.35rem}
.layer-head h1{font-family:var(--serif);font-weight:600;font-size:2.1rem;line-height:1.15;margin:0}
.layer-head a{color:inherit;text-decoration:none}
.layer-head .sep{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.part{margin-top:3.25rem}
h2.sec{display:flex;gap:1rem;align-items:baseline;font-family:var(--serif);font-weight:600;font-size:1.6rem;
       line-height:1.25;margin:0 0 1.25rem;padding-top:1.1rem;border-top:1px solid var(--rule)}
.secno{flex:none;font-family:var(--sans);font-size:.95rem;font-weight:700;letter-spacing:.04em;
       color:var(--accent);text-decoration:none;min-width:2.6rem;font-variant-numeric:lining-nums tabular-nums}
.secno:hover{text-decoration:underline}
h3,h4,h5,h6{font-family:var(--sans);line-height:1.3;margin:2rem 0 .6rem}
h3{font-size:1.12rem;font-weight:700}
h4{font-size:.95rem;font-weight:700}
h5,h6{font-size:.78rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
ul,ol{margin:0 0 1.1em;padding-left:1.5em}
li{margin:.3em 0}
li>ul,li>ol{margin:.3em 0 .3em}
li::marker{color:var(--muted)}
ol>li::marker{font-family:var(--sans);font-size:.85em;font-weight:600;font-variant-numeric:lining-nums}
blockquote{margin:1.5rem 0;padding:.1rem 0 .1rem 1.25rem;border-left:3px solid var(--accent);color:var(--muted)}
blockquote p:last-child{margin-bottom:0}
hr{border:0;border-top:1px solid var(--rule);width:35%;margin:2.5rem auto}
code{font-family:var(--mono);font-size:.84em;background:var(--code-bg);padding:.1em .32em;border-radius:3px}
pre{background:var(--code-bg);padding:1rem 1.1rem;border-radius:4px;overflow-x:auto;line-height:1.5;font-size:.95em}
pre code{background:none;padding:0;font-size:.82em}

/* tables */
.table-wrap{overflow-x:auto;margin:1.5rem 0 1.75rem}
table{width:100%;border-collapse:collapse;font-size:.93rem;line-height:1.5;font-variant-numeric:lining-nums}
th{font-family:var(--sans);font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;
   text-align:left;color:var(--muted);padding:.55rem .7rem;border-bottom:1.5px solid var(--ink);vertical-align:bottom}
td{padding:.7rem .7rem;border-bottom:1px solid var(--rule);vertical-align:top}
tbody tr:last-child td{border-bottom:1.5px solid var(--ink)}
td p{margin:0}
#a4-principles td:first-child{white-space:nowrap}
#a4-principles td:first-child{font-family:var(--sans);font-weight:700;color:var(--accent);font-size:.85rem}
#a4-principles td strong{display:block;font-size:1.04rem;margin-bottom:.2rem}
#a4-principles td em{color:var(--muted)}
tr:target td,.part:target>h2.sec,:target+h3,:target+h4{background:var(--target)}

/* figures */
figure.diagram{margin:2rem 0 2.25rem;padding:1.25rem 1rem .75rem;border-top:1px solid var(--rule);
               border-bottom:1px solid var(--rule)}
figure.diagram svg{display:block;width:100%;height:auto;color:var(--ink)}
figcaption{font-family:var(--sans);font-size:.8rem;color:var(--muted);margin-top:.75rem;text-align:center}
.figno{font-weight:700;color:var(--accent);margin-right:.35rem}
.stub{font-family:var(--sans);font-size:.85rem;color:var(--muted);border:1px dashed var(--rule);
      border-radius:4px;padding:.7rem 1rem;margin:0 0 1rem}
.anchor{display:block;position:relative;top:-1rem}
.colophon{margin-top:5rem;padding-top:1rem;border-top:1px solid var(--rule);font-family:var(--sans);
          font-size:.75rem;color:var(--muted)}

@media (max-width:560px){
  body{font-size:1rem}
  h2.sec{flex-direction:column;gap:.15rem;font-size:1.4rem}
  .toc li li a{grid-template-columns:3.75rem 1fr}
  .toc .pending{display:none}
}

/* print: A4, light only, each layer on a new page, running footer */
@page{size:A4;margin:20mm 18mm 22mm 18mm;
  @bottom-left{content:"__FOOTER__";font-family:-apple-system,"Helvetica Neue",Arial,sans-serif;
               font-size:7.5pt;letter-spacing:.04em;color:#6b665c}
  @bottom-right{content:counter(page);font-family:-apple-system,"Helvetica Neue",Arial,sans-serif;
                font-size:7.5pt;color:#6b665c}}
@media print{
  :root{--bg:#fff;--ink:#111;--muted:#5a554c;--rule:#cfc9bd;--soft:#f4f1ea;--accent:#7a4c14;
        --link:#111;--code-bg:#f3f0e9;--target:transparent}
  html,body{background:#fff}
  body{font-size:10.5pt;line-height:1.5;font-variant-numeric:lining-nums}
  main{max-width:none;padding:0}
  .titleblock{padding-top:8mm;padding-bottom:1.5rem;margin-bottom:1.5rem}
  .toc{margin-bottom:0;font-size:9.5pt}
  .toc>details>ol>li{margin:.6rem 0 0}
  .toc li li a{padding:.05rem 0;font-size:10pt}
  .layer{break-before:page;margin-top:0}
  .layer-head{padding-top:0;border-top:0}
  .part{margin-top:2rem}
  h1,h2,h3,h4,h5,h6,.layer-head{break-after:avoid}
  figure,tr,pre,blockquote,.stub{break-inside:avoid}
  thead{display:table-header-group}
  a{text-decoration:none;color:inherit}
  .toc summary{list-style:none}
  .toc summary::-webkit-details-marker{display:none}
  .toc .pending{display:none}
  .colophon{display:none}
}
"""

JS = """
addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true})});
"""


def build_toc(layers) -> str:
    out = ['<nav class="toc" aria-label="Contents"><details open><summary>Contents</summary><ol>']
    for label, lid, name, parts, empty in layers:
        head = f'<span>{html.escape(label)}</span>{html.escape(name)}' if label else html.escape(name)
        out.append(f'<li><a class="toc-layer" href="#{lid}">{head}</a>')
        if parts:
            out.append("<ol>")
            for p in parts:
                pend = '<span class="pending">pending</span>' if p.stub else "<span></span>"
                out.append(f'<li><a href="#{p.id}"><span class="no">{html.escape(p.secno)}</span>'
                           f'<span class="t">{html.escape(p.title)}</span>{pend}</a></li>')
            out.append("</ol>")
        elif empty:
            out.append(f'<p class="empty">{html.escape(empty)}</p>')
        out.append("</li>")
    out.append("</ol></details></nav>")
    return "\n".join(out)


def build_document(convert: Converter, version: str, date: str):
    layer_a = load_layer("constitution", "A*.md", r"A\d+")
    layer_b = load_layer("doctrine", "B*.md", r"B\d+")
    layer_c = load_layer("playbooks", "KP-C-*.md", r"KP-C-\d+")
    cl_path = ROOT / "CHANGELOG.md"
    changelog = load_part(cl_path, "", "changelog") if cl_path.exists() else None
    if changelog:
        changelog.title = "Changelog"

    all_parts = layer_a + layer_b + layer_c + ([changelog] if changelog else [])
    marked = {n for p in all_parts for n in MARKER_RE.findall(p.body)}
    defaults: dict[str, dict[str, str]] = {}
    for name, (_, _, prefix, where) in DIAGRAMS.items():
        if name in marked:
            continue
        target = next((p for p in layer_b if p.path.stem.startswith(prefix)), None)
        if target is None:
            log(f"WARNING: no {prefix}* file for default diagram '{name}'; appending to Layer B intro")
            target = layer_b[0] if layer_b else None
        if target is not None:
            defaults.setdefault(target.id, {})[name] = where

    placed: set[str] = set()
    layers = [
        ("Layer A", "layer-a", "The Constitution", layer_a, "No constitution files found."),
        ("Layer B", "layer-b", "The Doctrine", layer_b, "No doctrine files found."),
        ("Layer C", "layer-c", "Playbooks", layer_c, "No playbooks have been adopted yet."),
        ("", "changelog-layer", "Changelog", [], ""),
    ]
    body = []
    for label, lid, name, parts, empty in layers:
        cls = "layer layer-" + (label[-1].lower() if label else "log")
        head_label = (f'<span class="label">{html.escape(label)}<span class="sep"> — </span></span>'
                      if label else "")
        title = f"{label} — {name}" if label else name
        body.append(f'<section class="{cls}" id="{lid}" aria-label="{html.escape(title)}">')
        body.append(f'<header class="layer-head"><h1><a href="#{lid}">{head_label}{html.escape(name)}</a></h1></header>')
        if lid == "changelog-layer":
            if changelog:
                h = convert(normalize_markdown(changelog.body), "changelog") if not changelog.stub else \
                    '<p class="stub">No changes recorded yet.</p>'
                body.append(f'<div class="part" id="changelog">{postprocess(changelog, h, placed)}</div>')
            else:
                body.append('<p class="stub">CHANGELOG.md not found.</p>')
        elif parts:
            for p in parts:
                body.append(render_part(p, convert, placed, defaults.get(p.id, {})))
        else:
            body.append(f'<p class="stub">{html.escape(empty)}</p>')
        body.append("</section>")

    toc_layers = [(l, i, n, p, e) for (l, i, n, p, e) in layers if i != "changelog-layer"]
    toc_layers.append(("", "changelog-layer", "Changelog", [], ""))
    footer = f"{TITLE} · {version.split(' (')[0]}".replace('"', '\\"')
    css = CSS.replace("__FOOTER__", footer)
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="{html.escape(SUBTITLE)}">
<title>{TITLE} · {html.escape(version)}</title>
<style>{css}</style>
</head>
<body>
<main>
<header class="titleblock">
<p class="kicker">Kaamchor · Framework document</p>
<h1 class="doc-title">{TITLE}</h1>
<p class="subtitle">{html.escape(SUBTITLE)}</p>
<dl class="meta">
<div><dt>Version</dt><dd>{html.escape(version)}</dd></div>
<div><dt>Last amended</dt><dd>{html.escape(date)}</dd></div>
</dl>
</header>
{build_toc(toc_layers)}
{chr(10).join(body)}
<p class="colophon">Built {html.escape(fmt_date(dt.date.today()))} from the Markdown sources by build/build.py.</p>
</main>
<script>{JS}</script>
</body>
</html>
"""
    missing = [n for n in DIAGRAMS if n not in placed]
    if missing:
        log(f"WARNING: diagrams not placed: {', '.join(missing)}")
    stubs = [p.path.relative_to(ROOT).as_posix() for p in all_parts if p.stub and p.path]
    return doc, stubs


# ---------------------------------------------------------------------------
# Poster
# ---------------------------------------------------------------------------

def body_of(rel: str) -> str | None:
    p = ROOT / rel
    if not p.exists():
        return None
    _, body = split_title(read(p))
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return None if is_stub(body) else body


def body_of_glob(pattern: str) -> str | None:
    hits = sorted((ROOT / "constitution").glob(pattern), key=natural_key)
    return body_of(hits[0].relative_to(ROOT).as_posix()) if hits else None


def parse_thesis(body: str | None) -> str | None:
    if not body:
        return None
    for block in re.split(r"\n\s*\n", body):
        b = block.strip()
        if not b or re.match(r"^(#|[-*+] |\d+[.)] |\||>|```|~~~|<|---|\*\*\*)", b):
            continue
        text = strip_md(b)
        m = re.match(r"^(.+?[.!?])(?=[\"”’)]*\s+[A-Z“\"‘(]|[\"”’)]*\s*$)", text)
        return (m.group(1) if m else text).strip()
    return None


def parse_values(body: str | None) -> list[tuple[str, str]]:
    if not body:
        return []
    ital = re.findall(r"^\*([^*\n]+?)\s+over\s+([^*\n]+?)\.?\*\s*$", body, flags=re.I | re.M)
    if ital:
        return [(a.strip(), b.strip().rstrip(".;,")) for a, b in ital]
    pairs = re.findall(r"\*\*([^*\n]+?)\*\*\s+over\s+\*\*([^*\n]+?)\*\*", body, flags=re.I)
    if pairs:
        return [(strip_md(a), strip_md(b).rstrip(".;,")) for a, b in pairs]
    out = []
    for line in body.split("\n"):
        m = LIST_RE.match(line)
        if m and len(m.group(1)) < 4:
            lead = re.match(r"\*\*(.+?)\*\*", m.group(3))
            out.append(strip_md(lead.group(1) if lead else m.group(3)))
    if not out:
        for line in body.split("\n"):
            if re.search(r"\bover\b", line) and not line.lstrip().startswith(("#", "|")):
                out += [strip_md(s) for s in re.split(r"\s*[·;]\s*", line) if re.search(r"\bover\b", s)]
    res = []
    for item in out:
        m = re.match(r"^(.+?)\s+over\s+(.+?)[.;,]?$", item, flags=re.I)
        res.append((m.group(1), m.group(2).rstrip(".;,")) if m and len(item) < 90 else (item, ""))
    return res


def parse_principles(body: str | None) -> list[tuple[str, str]]:
    if not body:
        return []
    lines = body.split("\n")

    def norm(pid, i):
        pid = (pid or "").strip("* .")
        if re.fullmatch(r"\d+", pid):
            return f"P{pid}"
        return pid.upper() if re.fullmatch(r"(?i)p\d+", pid) else f"P{i}"
    # 1. table rows with a bold headline
    found = []
    for line in lines:
        if not line.lstrip().startswith("|") or _TABLE_SEP.match(line):
            continue
        cells = _cells(line)
        bold = next((re.search(r"\*\*(.+?)\*\*", c) for c in cells if "**" in c), None)
        if not bold:
            continue
        idc = next((c for c in cells if re.fullmatch(r"\**\s*(?i:p)?\d+\.?\s*\**", c)), None)
        found.append((norm(idc, len(found) + 1), strip_md(bold.group(1))))
    if found:
        return found
    # 2. headings like "### P1. Integrate, don't replace" / "## Principle 1 — ..."
    for line in lines:
        m = re.match(r"^#{2,6}\s+(?:\*\*)?(?:Principle\s+)?(P?\d+)\b[\s.:)·|—–-]*(.+)$", line, flags=re.I)
        if m:
            found.append((norm(m.group(1), len(found) + 1), strip_md(m.group(2))))
    if found:
        return found
    # 3. "1. **Headline.** body" or "**P1. Headline.**" paragraphs
    for line in lines:
        m = re.match(r"^\s{0,3}(\d+)[.)]\s+\*\*(.+?)\*\*", line) or \
            re.match(r"^\s{0,3}\*\*(P\d+)\b[.:]?\s*(.+?)\*\*", line)
        if m:
            found.append((norm(m.group(1), len(found) + 1), strip_md(m.group(2))))
    return found


def build_poster(version: str, date: str) -> tuple[str, list[str]]:
    tpl_path = BUILD / "poster.html"
    tpl = read(tpl_path)
    notes = []
    thesis = parse_thesis(body_of_glob("A0*.md"))
    values = parse_values(body_of_glob("A4*.md"))
    principles = parse_principles(body_of_glob("A4*.md"))
    if not thesis:
        notes.append("thesis (A0)")
    if not values:
        notes.append("values (A4)")
    if not principles:
        notes.append("principles (A4)")

    if values:
        lis = []
        for a, b in values:
            lis.append(f"<li><strong>{html.escape(a)}</strong><span class=\"over\">over</span>{html.escape(b)}</li>"
                       if b else f"<li>{html.escape(a)}</li>")
        values_html = '<ol class="values">' + "".join(lis) + "</ol>"
    else:
        values_html = '<p class="placeholder">Values pending: constitution/A4 has not been drafted yet.</p>'
    if principles:
        principles_html = '<ol class="principles">' + "".join(
            f'<li><span class="pid">{html.escape(pid)}</span><span>{html.escape(t)}</span></li>'
            for pid, t in principles) + "</ol>"
    else:
        principles_html = '<p class="placeholder">Principles pending: constitution/A5 has not been drafted yet.</p>'

    tpl = re.sub(r"<!--\s*Template for the one-page poster.*?-->\n?", "", tpl, flags=re.S)
    repl = {
        "{{VERSION}}": html.escape(version),
        "{{DATE}}": html.escape(date),
        "{{THESIS}}": html.escape(thesis) if thesis else
        "Thesis pending: the first sentence of constitution/A0 will appear here.",
        "{{THESIS_CLASS}}": "" if thesis else " placeholder",
        "{{STACK_SVG}}": load_svg("stack"),
        "{{VALUES}}": values_html,
        "{{PRINCIPLES}}": principles_html,
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    return tpl, notes


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def find_chrome() -> str | None:
    env = os.environ.get("KP_CHROME")
    if env and Path(env).exists():
        return env
    if CHROME_MAC.exists():
        return str(CHROME_MAC)
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    return None


def print_pdf(html_path: Path, pdf_path: Path) -> bool:
    chrome = find_chrome()
    if not chrome:
        log("WARNING: Google Chrome not found; skipping PDF " + pdf_path.name)
        return False
    if pdf_path.exists():
        pdf_path.unlink()
    with tempfile.TemporaryDirectory(prefix="kp-chrome-") as profile:
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
               "--no-first-run", "--no-default-browser-check", f"--user-data-dir={profile}",
               f"--print-to-pdf={pdf_path}", html_path.as_uri()]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired) as exc:
            log(f"WARNING: Chrome failed ({exc}); skipping {pdf_path.name}")
            return False
    if r.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
        log(f"WARNING: Chrome did not produce {pdf_path.name} (exit {r.returncode}): {r.stderr.strip()[-300:]}")
        return False
    return True


# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Build The Kaamchor Protocol")
    ap.add_argument("--no-pdf", action="store_true", help="skip PDF generation")
    args = ap.parse_args()

    md = load_markdown()
    convert = Converter(md)
    log("markdown engine: " + (f"python-markdown {md.__version__}" if md else "built-in fallback"))
    DIST.mkdir(exist_ok=True)

    version, date = changelog_meta()
    log(f"version {version}, last amended {date}")

    doc, stubs = build_document(convert, version, date)
    out_html = DIST / "kaamchor-protocol.html"
    out_html.write_text(doc, encoding="utf-8")
    log(f"wrote {out_html.relative_to(ROOT)} ({out_html.stat().st_size // 1024} KB)")

    poster, notes = build_poster(version, date)
    out_poster = DIST / "kaamchor-protocol-poster.html"
    out_poster.write_text(poster, encoding="utf-8")
    log(f"wrote {out_poster.relative_to(ROOT)}" + (f" (placeholders: {', '.join(notes)})" if notes else ""))

    if not args.no_pdf:
        for h, p in ((out_html, DIST / "kaamchor-protocol.pdf"),
                     (out_poster, DIST / "kaamchor-protocol-poster.pdf")):
            if print_pdf(h, p):
                log(f"wrote {p.relative_to(ROOT)} ({p.stat().st_size // 1024} KB)")

    if stubs:
        log(f"{len(stubs)} source file(s) still stubs: " + ", ".join(stubs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
