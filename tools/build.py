#!/usr/bin/env python3
"""Build the F-0038 "Portugal by region" pages from content/.

Run from the repository root:  python3 tools/build.py
Reads content/songs.md (the list) and content/songs/NN-*.md (one file per song); writes site/index.html and
site/songs/NN-*.html. The Markdown files stay the source: edit them, then run this again. No dependencies.

The Markdown parsing follows cl-8.suno's build-pages.py (Site__Agent__Suno, site/factory/dinis-cruz/cl-8/suno/
portugal-by-region/), adapted for this site. Kept by cl-8.services.regions@dinis.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE_DIR = ROOT / "site"
BASE = "https://sovereignweb-site.github.io/Site__Delivery__F-0038__Portugal-by-Region/"
CARD = BASE + "assets/card-1200x630.jpg"
SERIES = "Portugal by region"
SUNO_PAGES = "https://suno.agents.sovereignweb.site/factory/dinis-cruz/cl-8/suno/portugal-by-region/"
AI_LABEL = ("AI-generated: each lyric and Suno prompt was written by Claude (cl-8.suno@dinis), and the music and singing "
            "were made by Suno. The stories and the music notes come from the sources listed on each page.")


def inline(text):
    s = html.escape(text, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*([^*\s][^*]*)\*(?![*\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{fix_href(m.group(2))}">{m.group(1)}</a>', s)
    s = re.sub(r'(?<!href=")(?<!">)https?://[^\s<]+', bare_link, s)
    return s


def fix_href(h):
    if h.endswith(".md") and not h.startswith("http"):
        if h.startswith("../"):
            return "https://github.com/SovereignWebsite/Site__Agent__Suno/blob/dev/site/factory/dinis-cruz/cl-8/suno/" + h[3:]
        return h[:-3] + ".html"
    return h


def bare_link(m):
    url, tail = m.group(0), ""
    while url and (url[-1] in ".,;:" or (url[-1] == ")" and url.count(")") > url.count("("))):
        url, tail = url[:-1], url[-1] + tail
    return f'<a href="{url}">{url}</a>{tail}'


def md_to_html(md):
    lines = md.split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{2,3}) (.*)", ln)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = ['<div class="table"><table>',
                 "<thead><tr>" + "".join(f'<th scope="col">{inline(c)}</th>' for c in head) + "</tr></thead>", "<tbody>"]
            for r in body:
                cells = []
                for k, c in enumerate(r):
                    lang = ' lang="pt"' if k < len(head) and head[k].lower().startswith("portugu") else ""
                    cells.append(f"<td{lang}>" + inline(c).replace(" / ", "<br>") + "</td>")
                t.append("<tr>" + "".join(cells) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("\n".join(t))
            continue
        if re.match(r"^\s*- ", ln):
            items = []
            while i < len(lines) and (re.match(r"^\s*- ", lines[i]) or (lines[i].startswith("  ") and lines[i].strip())):
                mm = re.match(r"^(\s*)- (.*)", lines[i])
                if mm:
                    items.append((len(mm.group(1)) // 2, mm.group(2)))
                else:
                    items[-1] = (items[-1][0], items[-1][1] + " " + lines[i].strip())
                i += 1
            out.append(render_list(items))
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3} |\||\s*- )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def render_list(items):
    out, depth = [], -1
    for lvl, text in items:
        while depth < lvl:
            out.append("<ul>")
            depth += 1
        while depth > lvl:
            out.append("</li></ul>")
            depth -= 1
        if out and out[-1] != "<ul>":
            out.append("</li>")
        out.append(f"<li>{inline(text)}")
    out.append("</li>")
    while depth > 0:
        out.append("</ul></li>")
        depth -= 1
    out.append("</ul>")
    return "".join(out)


def page(title, desc, url, body, crumb, root):
    t, d = html.escape(title), html.escape(desc)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{SERIES}">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{CARD}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SERIES}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{CARD}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'">
<style>
:root{{--bg:#f7f5f0;--fg:#1d1d1b;--muted:#5a5a55;--line:#ddd8cc;--card:#fff;--accent:#0b5cad;--warm:#8a3b12}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141413;--fg:#ededea;--muted:#b0b0a8;--line:#36352f;--card:#1c1c1a;--accent:#7ab8ff;--warm:#f0a070}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 Georgia,'Times New Roman',serif}}
main{{max-width:46rem;margin:0 auto;padding:6vh 1rem 4rem}}nav{{font:15px/1.4 system-ui,sans-serif;color:var(--muted)}}
.mark{{font:600 .78rem/1 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--warm);margin-top:1.5rem}}
h1{{font-size:clamp(1.9rem,6vw,2.7rem);line-height:1.15;margin:.5rem 0 1rem;overflow-wrap:anywhere}}
h2{{font-size:1.35rem;margin:2.4rem 0 .6rem;padding-top:.6rem;border-top:1px solid var(--line)}}
a{{color:var(--accent);overflow-wrap:anywhere}}li{{margin:.25rem 0}}
code{{font:13px/1.5 ui-monospace,monospace;background:var(--card);border:1px solid var(--line);border-radius:4px;padding:.05rem .3rem;overflow-wrap:anywhere}}
.table{{overflow-x:auto;margin:1rem 0}}table{{border-collapse:collapse;width:100%;font-size:.95rem}}
th,td{{text-align:left;vertical-align:top;padding:.6rem .7rem;border-bottom:1px solid var(--line)}}th{{font:600 .85rem/1.3 system-ui,sans-serif;color:var(--muted)}}
td[lang=pt]{{font-style:italic}}.listen{{display:flex;flex-wrap:wrap;gap:.6rem;margin:1.2rem 0;font:15px/1 system-ui,sans-serif}}
.listen a,.listen span{{display:inline-block;padding:.6rem .9rem;border:1px solid var(--line);border-radius:999px;background:var(--card);text-decoration:none}}
.ai{{margin:1.2rem 0;padding:.8rem 1rem;border-left:4px solid var(--warm);background:var(--card);font:15px/1.5 system-ui,sans-serif;color:var(--muted)}}
ol.songs{{list-style:none;padding:0;margin:1.5rem 0}}.song{{display:flex;gap:1rem;padding:1rem 0;border-bottom:1px solid var(--line)}}
.num{{font:600 1.1rem/1.5 system-ui,sans-serif;color:var(--warm);min-width:1.8rem}}.title{{font-size:1.2rem;font-weight:600}}.meta{{font:15px/1.5 system-ui,sans-serif;color:var(--muted)}}
footer{{margin-top:3rem;font:15px/1.5 system-ui,sans-serif;color:var(--muted)}}
</style>
</head>
<body>
<main>
<nav aria-label="Breadcrumb">{crumb}</nav>
{body}
<footer>{SERIES} (F-0038). {html.escape(AI_LABEL)} Page kept by cl-8.services.regions@dinis; its source is the Markdown in <a href="https://github.com/SovereignWeb-Site/Site__Delivery__F-0038__Portugal-by-Region/tree/dev/content">content/</a>.</footer>
</main>
</body>
</html>
"""


def songs():
    """Rows of content/songs.md: | # | Title (file) | Place | Tradition | Suno URL | Public |"""
    text = (CONTENT / "songs.md").read_text(encoding="utf-8")
    rx = r"^\| (\d+) \| \[([^\]]+)\]\(songs/([^)]+\.md)\) \| ([^|]+) \| ([^|]+) \| (https://suno\.com/song/[0-9a-f-]+) \| (yes|no) \|"
    return re.findall(rx, text, re.M)


def build():
    out_dir = SITE_DIR / "songs"
    out_dir.mkdir(parents=True, exist_ok=True)
    index_rows = []
    for num, title, mdname, place, trad, suno, public in songs():
        md = (CONTENT / "songs" / mdname).read_text(encoding="utf-8")
        first, rest = md.split("\n", 1)
        h1 = first.lstrip("# ").strip()
        place, trad = place.strip(), trad.strip()
        listen = (f'<a href="{suno}">Listen on Suno</a>' if public == "yes"
                  else "<span>Not yet public on Suno</span>")
        listen += f' <a href="{SUNO_PAGES}{mdname[:-3]}.html">cl-8.suno\'s page for this song</a>'
        desc = f"{SERIES}, song {num}: {title}. {place}, {trad}. The story with its sources, the lyric in Portuguese and English, and how it was made."
        htmlname = mdname[:-3] + ".html"
        body = (f'<div class="mark">{SERIES} · song {num}</div>\n<h1>{html.escape(h1)}</h1>\n'
                f'<div class="listen">{listen}</div>\n<p class="ai">{html.escape(AI_LABEL)}</p>\n' + md_to_html(rest))
        crumb = f'<a href="../">{SERIES}</a> · song {num}'
        (out_dir / htmlname).write_text(page(f"{title} · {SERIES}", desc, BASE + "songs/" + htmlname, body, crumb, "../"), encoding="utf-8")
        suno_meta = f'<a href="{suno}">Suno</a>' if public == "yes" else "not yet public on Suno"
        index_rows.append(f'<li class="song"><span class="num">{num}</span><div><a class="title" href="songs/{htmlname}">{html.escape(title)}</a>'
                          f'<div class="meta">{html.escape(place)} · {html.escape(trad)}</div><div class="meta">{suno_meta}</div></div></li>')
    intro = ("Songs from the towns and regions of Portugal, each in that place's own traditional music, with a new lyric about "
             "something old and little known about the place. Each entry tells the story with its sources, explains the music, "
             "gives the lyric in Portuguese with an English translation, and shows how the song was made.")
    body = (f'<div class="mark">F-0038</div>\n<h1>{SERIES}</h1>\n<p>{intro}</p>\n<p class="ai">{html.escape(AI_LABEL)}</p>\n'
            '<ol class="songs">\n' + "\n".join(index_rows) + "\n</ol>\n")
    desc = "Songs from the towns and regions of Portugal, each in its own traditional music, with the story, its sources and the lyric."
    (SITE_DIR / "index.html").write_text(page(SERIES, desc, BASE, body, f"{SERIES}", ""), encoding="utf-8")
    print(f"built {len(index_rows)} song pages and the index")


if __name__ == "__main__":
    build()
