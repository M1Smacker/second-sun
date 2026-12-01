"""Second Sun book: build-time progress, claim chips and offline cache (an MkDocs hook).

No backend. Ahmed's progress lives in progress/*.yml, claims in data/claims.csv;
a commit that edits them is the save. At build time this hook:
  1. validates the data (a bad file fails `mkdocs build --strict`),
  2. swaps placeholders in pages for plain HTML:
       <!-- ss:progress-line -->  <!-- ss:levels -->  <!-- ss:milestones -->
       <!-- ss:quests -->  <!-- ss:candidates -->  <!-- ss:claims -->  {{claim:B9}}
  3. writes sw.js: the shell precache list, a version hash, and an image-cache
     version; fails the build if the precache is over budget (25 MB).
It never starts a build itself and only writes inside site_dir, so it can't
re-trigger `mkdocs serve` (tested; see report).
Design rule: quiet progress, no XP or badges (Ahmed, 2026-10-19).
Later step (SITE-BLUEPRINT.md §5): move this logic to tools/build_book.py.
Run `python hooks.py` for the self-check.
"""
import csv
import datetime
import hashlib
import json
import logging
import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

import yaml
from mkdocs.exceptions import PluginError

ROOT = Path(__file__).parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
import mission   # the 0-100 readiness score (book/mission.py)
import diagrams  # one small diagram per chapter (book/diagrams.py)
import shape     # Parts, chapters, reading orders, home sky map (book/shape.py, data/path.yml)

DATA = {}
LOG = logging.getLogger("mkdocs.hooks.second_sun")
LABELS = {"VERIFIED", "LIKELY", "UNVERIFIED"}
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg")
PRECACHE_BUDGET = 25 * 1024 * 1024


def load(root=ROOT):
    d = {n: yaml.safe_load((root / "progress" / f"{n}.yml").read_text(encoding="utf-8"))
         for n in ("levels", "milestones", "quests", "candidates", "mission")}
    with open(root / "data" / "claims.csv", encoding="utf-8", newline="") as f:
        d["claims"] = list(csv.DictReader(f))
    return d


def validate(d):
    for row in d["levels"] + d["milestones"]:
        if row["done"] is not None and not isinstance(row["done"], datetime.date):
            raise ValueError(f"progress: 'done' must be a date (YYYY-MM-DD) or null: {row}")
    ids = [c["id"] for c in d["candidates"]]
    for cid in ids:
        if not re.fullmatch(r"SS-\d{4}", cid):
            raise ValueError(f"progress/candidates.yml: bad id {cid!r} (want SS-0001 style)")
    if len(ids) != len(set(ids)):
        raise ValueError("progress/candidates.yml: duplicate candidate id")
    claim_ids = [c["id"] for c in d["claims"]]
    if len(claim_ids) != len(set(claim_ids)):
        raise ValueError("data/claims.csv: duplicate claim id")
    for c in d["claims"]:
        if c["label"] not in LABELS:
            raise ValueError(f"data/claims.csv: {c['id']} has label {c['label']!r}; use one of {sorted(LABELS)}")
    real = [c for c in d["candidates"] if not c.get("example")]
    d["score"] = mission.score(d["mission"], REPO, set(claim_ids), len(real))
    for st in d["mission"].get("status", []):
        if not all(isinstance(st.get(k), str) and st[k].strip() for k in ("label", "value", "note")):
            raise ValueError(f"progress/mission.yml: status cell needs label, value and note: {st}")
    if len(d["mission"].get("status", [])) != 6:
        raise ValueError("progress/mission.yml: the status panel needs exactly 6 cells")
    d["health"] = health(d)
    d["n_candidates"] = len(real)


STALE = re.compile(r"coming soon|still being written|not yet written|\bTODO\b|\bTBD\b|\(coming\)", re.I)
DASH = re.compile("[\u2013\u2014]")   # book rule (Ahmed): no en or em dashes in book text


def health(d, docs=ROOT / "docs"):
    """Cheap, honest book checks from the sources. A dash fails the build; stale phrases are counted and shown."""
    pages = sorted(docs.rglob("*.md"))
    texts = {p: p.read_text(encoding="utf-8") for p in pages}
    dashes = [p.relative_to(docs).as_posix() for p, t in texts.items() if DASH.search(t)]
    if dashes:
        raise ValueError(f"en or em dash in book text (rule: none) in: {dashes[:6]}")
    n = Counter(c["label"] for c in d["claims"])
    return dict(pages=len(pages), chapters=len(list((docs / "book").glob("[0-9]*.md"))), labs=len(list((docs / "labs").glob("lab*.md"))),
                claims=len(d["claims"]), verified=n["VERIFIED"], likely=n["LIKELY"], unverified=n["UNVERIFIED"],
                stale=sum(len(STALE.findall(t)) for t in texts.values()))


def status_panel(d):
    cells = "".join(f'<div><dt>{escape(c["label"])}</dt><dd>{escape(c["value"])}<small>{escape(c["note"])}</small></dd></div>' for c in d["mission"]["status"])
    return (f'<section class="ss-status-panel" aria-label="Mission status"><header><span>Mission status</span>'
            f'<span>Updated <b>{d["score"]["updated"]}</b></span></header><dl>{cells}</dl>'
            f'<p>Nothing here is a discovery yet. Every number links back to a test in <a href="book/08-our-detector/">Chapter 8</a>.</p></section>')


def mission_bar(d):
    """Home page only (its links are relative to the site root)."""
    s, h = d["score"], d["health"]; pct = round(s["total"])
    segs = "".join(f'<span class="ss-seg" style="flex:{st["weight"]} 1 0" title="{escape(st["name"])}: {st["points"]:.1f} of {st["weight"]}">'
                   f'<i style="width:{100 * st["points"] / st["weight"]:.1f}%"></i></span>' for st in s["stages"])
    legend = "".join(f'<li><span>{escape(st["name"])}</span><b>{st["points"]:.0f} / {st["weight"]}</b></li>' for st in s["stages"])
    return (f'<section class="ss-mission" aria-label="Mission readiness"><header><span>Mission readiness</span><span>Updated <b>{s["updated"]}</b></span></header>'
            f'<p class="ss-mission-num"><b>{pct}</b><small>/ 100</small></p>'
            f'<div class="ss-mission-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{pct}" '
            f'aria-label="Mission readiness, {pct} out of 100">{segs}</div><ul class="ss-mission-legend">{legend}</ul>'
            f'<p class="ss-mission-note">How complete and how well built <em>our plan</em> is. It is <b>not</b> the chance of finding a planet. '
            f'Candidates found: <b>{d["n_candidates"]}</b>.</p>'
            f'<p class="ss-mission-note"><a href="progress/#mission-readiness">What is counted, and why</a> · Book: {h["pages"]} pages, {h["labs"]} labs, '
            f'{h["claims"]} facts ({h["verified"]} verified, {h["likely"]} likely, {h["unverified"]} unverified), {h["stale"]} stale phrases</p></section>')


def _ev(e):
    kind, _, ref = e.partition(":")
    if kind == "claim":
        return f'<a href="../claims/#claim-{escape(ref.lower())}">{escape(ref)}</a>'
    if kind == "file":
        return f'<a href="https://github.com/M1Smacker/second-sun/blob/main/{escape(ref)}"><code>{escape(ref)}</code></a>'
    return f'<a href="{escape(ref)}">link</a>'


def mission_detail(d):
    s, h = d["score"], d["health"]
    parts = [f'<p><b>{s["total"]:.1f} / 100.</b> Typed by us with proof: {s["typed"]:.1f}. Counted by the program from files: {s["auto"]:.1f}.</p>']
    for st in s["stages"]:
        rows = ""
        for i in st["items"]:
            note = "<br><small>" + escape(i["note"]) + "</small>" if i["note"] else ""
            credit = "auto" if i["auto"] else format(i["credit"], ".2f")
            proof = " ".join(_ev(e) for e in i["evidence"]) or ("counted by the program" if i["auto"] else "")
            rows += f'<tr><td>{escape(i["what"])}{note}</td><td>{i["weight"]}</td><td>{credit}</td><td>{i["points"]:.2f}</td><td>{proof}</td></tr>'
        parts.append(f'<section class="ss-card"><h3>{escape(st["name"])} · {st["points"]:.1f} / {st["weight"]}</h3><p>{escape(st["blurb"])}</p>'
                     f'<table><thead><tr><th>What</th><th>Weight</th><th>Credit</th><th>Points</th><th>Proof</th></tr></thead><tbody>{rows}</tbody></table></section>')
    chg = "".join(f'<li><b>{c["date"]}</b> {c["delta"]:+.2f} points: {escape(str(c["why"]))}</li>' for c in s["changes"])
    parts.append(f'<h3>Changes to the number</h3><ul>{chg}</ul>')
    parts.append(f'<h3>Book health</h3><ul><li>{h["pages"]} pages, {h["chapters"]} chapters, {h["labs"]} labs</li>'
                 f'<li>{h["claims"]} facts: {h["verified"]} verified, {h["likely"]} likely, {h["unverified"]} unverified</li>'
                 f'<li>Stale phrases ("coming soon" and similar): {h["stale"]}</li><li>En or em dashes in book text: 0 (a dash fails the build)</li></ul>')
    return "".join(parts)


def progress_line(d):
    counted = [lv for lv in d["levels"] if lv["level"] != "L0"]   # L0 is a warm-up, not counted
    done = sum(1 for lv in counted if lv["done"])
    nxt = next((lv for lv in d["levels"] if not lv["done"]), None)
    after = f' · Next: <b>{escape(nxt["level"])} {escape(nxt["title"])}</b>' if nxt else " · Track complete"
    pct = round(100 * done / len(counted))
    return (f'<p class="ss-progress">Level {done} of {len(counted)}{after}'
            f'<span class="ss-bar" role="progressbar" aria-valuemin="0" aria-valuemax="{len(counted)}" '
            f'aria-valuenow="{done}" aria-label="Learning track progress"><span style="width:{pct}%"></span></span></p>')


def checklist(rows, label):
    items = "".join(
        f'<li class="{"done" if r["done"] else ""}"><span class="ss-check" aria-hidden="true">{"✓" if r["done"] else ""}</span>'
        f'{escape(label(r))}<small>{escape(str(r["done"])) if r["done"] else ""}</small></li>' for r in rows)
    return f'<ul class="ss-list">{items}</ul>'


def levels(d):
    return checklist(d["levels"], lambda r: f'{r["level"]} {r["title"]}')


def milestones(d):
    return checklist(d["milestones"], lambda r: r["what"])


def quests(d):
    out = []
    for q in d["quests"]:
        steps = "".join(f'<li class="{"done" if s.get("done") else ""}">{escape(s["step"])}</li>' for s in q["steps"])
        out.append(f'<section class="ss-card"><p class="ss-meta">{escape(q["kind"])} quest · {escape(q["status"])}</p>'
                   f'<h3>{escape(q["title"])}</h3><p>{escape(q["why"])}</p><ol>{steps}</ol></section>')
    return "".join(out)


def candidates(d):
    if not d["candidates"]:
        return '<p class="ss-empty">No candidates yet. The first one will be SS-0001.</p>'
    out = []
    for c in d["candidates"]:
        demo = '<p class="ss-meta">Layout example, not a real candidate</p>' if c.get("example") else ""
        facts = "".join(f"<dt>{escape(k)}</dt><dd>{escape(str(v))}</dd>" for k, v in c["facts"].items())
        keys = " · ".join(f"{escape(k)}: {escape(v)}" for k, v in c["keys"].items())
        nick = f' "{escape(c["nickname"])}"' if c.get("nickname") else ""
        out.append(f'<section class="ss-card">{demo}<h2 class="ss-card-h"><code>{escape(c["id"])}</code>{nick}</h2>'
                   f'<p class="ss-meta"><span class="ss-status">{escape(c["status"])}</span> · Keys: {keys}</p>'
                   f'<dl class="ss-facts">{facts}</dl><p>{escape(c["note"])}</p></section>')
    return "".join(out)


def chip(c, to_root, note=True):
    """The claim chip. On chapter pages it also carries the claim sentence, so the PC margin (book.js) can show it beside the text."""
    title = f'{c["label"]} · {c["source"]} · checked {c["checked"]}'
    data = f' data-cid="{escape(c["id"])}" data-claim="{escape(c["claim"])}" data-src="{escape(c["source"])}" data-checked="{escape(c["checked"])}"' if note else ""
    return (f'<a class="ss-chip ss-chip--{c["label"].lower()}" href="{to_root}claims/#claim-{c["id"].lower()}" '
            f'title="{escape(title)}"{data}>{escape(c["label"])}</a>')


def claims_table(d):
    rows = "".join(
        f'<tr id="claim-{escape(c["id"].lower())}"><td><code>{escape(c["id"])}</code></td><td>{escape(c["claim"])}</td>'
        f'<td>{chip(c, "../", note=False)}</td><td><a href="{escape(c["url"])}">{escape(c["source"])}</a></td>'
        f'<td>{escape(c["checked"])}</td></tr>' for c in d["claims"])
    return (f'<table><thead><tr><th>ID</th><th>Claim</th><th>Confidence</th><th>Source</th><th>Checked</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>')


# placeholders that need the page's path back to the site root
RENDER_AT = {"home-map": lambda d, r: shape.home(d["path"], d, r), "journey": lambda d, r: shape.journey(d["path"], r),
             "contents": lambda d, r: shape.contents(d["path"], r), "track": lambda d, r: shape.track_page(d["path"], r),
             "continue": lambda d, r: shape.continue_block(d["path"], r)}
RENDER = {"status-panel": status_panel, "mission-bar": mission_bar, "mission-detail": mission_detail, "progress-line": progress_line, "levels": levels, "milestones": milestones,
          "quests": quests, "candidates": candidates, "claims": claims_table}


def expand(markdown, page_url, d):
    """Replace placeholders. page_url like 'learn/l1-dip-depth/' (directory URLs)."""
    to_root = "../" * page_url.count("/")
    by_id = {c["id"]: c for c in d["claims"]}

    def claim(m):
        if m.group(1) not in by_id:
            raise PluginError(f"unknown claim id {m.group(1)!r} on page {page_url or 'index'} (add it to data/claims.csv)")
        return chip(by_id[m.group(1)], to_root)

    def block(m):
        if m.group(1) in RENDER_AT:
            return RENDER_AT[m.group(1)](d, to_root)
        if m.group(1) not in RENDER:
            raise PluginError(f"unknown placeholder ss:{m.group(1)} on page {page_url or 'index'}")
        return RENDER[m.group(1)](d)

    markdown = re.sub(r"<!-- ss:([a-z-]+) -->", block, markdown)      # blocks first, so generated HTML can carry claim chips too
    return re.sub(r"\{\{claim:([A-Za-z0-9-]+)\}\}", claim, markdown)


def on_config(config):
    DATA.clear()
    DATA.update(load())
    try:                                          # Book 3.0: the Tree's data is rebuilt from TREE.md and drops/ on every build; a refusal stops it
        sys.path.insert(0, str(ROOT.parent / "research" / "tree"))
        import brain_build
        brain_build.build()
    except brain_build.BuildRefused as e:
        raise PluginError("Tree builder refused: " + str(e)) from e
    learn_build()
    try:
        DATA["path"] = None                       # Book 3.0 (15 Nov 2026): Book 2's chapter scaffolding retired; data/path-book2.yml kept as record
        if (ROOT / "data" / "path.yml").exists():
            DATA["path"] = shape.load()
            shape.validate(DATA["path"])
            shape.check_nav(config["nav"], DATA["path"])
        validate(DATA)
    except ValueError as e:
        raise PluginError(str(e)) from e
    return config


ALIAS = {"full-frame-image-ffi": [r"full-frame images?", r"FFIs?"], "pdcsap-and-sap": [r"PDCSAP", r"SAP"], "ra-and-dec": [], "radius": []}
KEEP = re.compile(r"(\[[^\]]*\]\([^)]*\)|`[^`]*`|<[^>]+>|\{\{[^}]*\}\}|\\\(.+?\\\))")   # spans we never link inside (links, code, tags, claim chips, inline maths)


def learn_build():
    """Twinlight, the learning app (Book 3.0): units and lessons from data/learn-units.yml -> docs/assets/data/learn.json.
    A lesson with a file is live and must exist; one without is shown as coming. Lesson ids are 'unit.lesson'."""
    u = yaml.safe_load((ROOT / "data" / "learn-units.yml").read_text(encoding="utf-8"))
    units, flat = [], []
    for unit in u["units"]:
        ls = []
        for i, l in enumerate(unit["lessons"], 1):
            e = {"id": f"{unit['n']}.{i}", "title": l["title"]}
            if l.get("file"):
                if not (ROOT / "docs" / "learn" / l["file"]).exists():
                    raise PluginError(f"learn-units.yml names learn/{l['file']}, which does not exist")
                e.update(src="learn/" + l["file"], url="learn/" + l["file"][:-3] + "/", minutes=l.get("minutes"))
                flat.append(e)
            ls.append(e)
        units.append({"n": unit["n"], "title": unit["title"], "lessons": ls})
    out = ROOT / "docs" / "assets" / "data" / "learn.json"
    new = json.dumps({"units": units}, ensure_ascii=False, separators=(",", ":"))
    if not out.exists() or out.read_text(encoding="utf-8") != new:      # write only on change, so mkdocs serve does not loop
        out.write_text(new, encoding="utf-8")
    DATA["learn"] = {"units": units, "flat": flat, "by_src": {e["src"]: (i, e) for i, e in enumerate(flat)}}


def lesson_wrap(md, page):
    """A Twinlight lesson: glossary words linked, a quiet kicker above the title, plain previous/next links at the end (they work without JavaScript)."""
    L = DATA["learn"]
    i, e = L["by_src"][page.file.src_uri]
    up = "../" * page.file.src_uri.count("/")
    head, sep, tail = md.partition("\n## Sources")
    md = autolink(head, up) + sep + tail                      # glossary links in the lesson, never inside the source list
    unit = next(u for u in L["units"] if u["n"] == int(e["id"].split(".")[0]))
    kicker = f'<p class="tw-kicker" data-lesson="{e["id"]}">Unit {unit["n"]} · {escape(unit["title"])} · Lesson {e["id"]}' + (f' · {e["minutes"]} min' if e.get("minutes") else "") + "</p>\n\n"
    md = re.sub(r"^(# .+)$", lambda m: kicker + m.group(1), md, count=1, flags=re.M)
    rel = lambda s: "../" + s[len("learn/"):]                  # lessons live in learn/uN/, so ../uM/x.md reaches any other lesson
    nav = ['<nav class="tw-pn" aria-label="Lessons" markdown>']
    if i > 0:
        p = L["flat"][i - 1]; nav.append(f'[<small>Previous</small> {p["id"]} {escape(p["title"])}]({rel(p["src"])}){{ .tw-prev rel="prev" }}')
    if i < len(L["flat"]) - 1:
        n = L["flat"][i + 1]; nav.append(f'[<small>Next</small> {n["id"]} {escape(n["title"])}]({rel(n["src"])}){{ .tw-next rel="next" }}')
    else:
        nav.append('[<small>Back to</small> Twinlight home](../index.md){ .tw-next }')
    nav.append("</nav>")
    return md.rstrip("\n") + "\n\n" + "\n\n".join(nav) + "\n"


def gloss_patterns():
    """(slug, regex) for each glossary term: the first plain-text mention on a page becomes a link that opens a popup."""
    from markdown.extensions.toc import slugify
    if "gloss" not in DATA:
        text = (ROOT / "docs" / "glossary.md").read_text(encoding="utf-8")
        pats = []
        for term in re.findall(r"^#{2,3} ([^\n]+)", text, re.M):   # FIX 99 M-29: glossary terms are h2 now (no h1 to h3 skip)
            slug = slugify(term.strip(), "-")
            if slug in ALIAS:
                alts = ALIAS[slug]
            elif term.isupper() or term == "ppm":
                alts = [re.escape(term)]
            else:
                alts = [re.escape(term.lower()).replace("\\ ", r"\s+") + r"(?:e?s)?"]
            for a in alts:
                flags = 0 if (a.isupper() or term == "ppm" or term.isupper()) else re.I
                pats.append((slug, re.compile(r"(?<![\w-])(" + a + r")(?![\w-])", flags)))
        DATA["gloss"] = pats
    return DATA["gloss"]


def autolink(md, up):
    """Link the first mention of each glossary term on a page (skipping code, headings, tables, equations, titles and existing links)."""
    done, out, fence, eq = set(), [], False, False
    for line in md.split("\n"):
        s = line.strip()
        if s.startswith("```"):
            fence = not fence
        if s.startswith('<div class="ss-eq"'):
            eq = True
        if eq and s == "</div>":
            eq = False
            out.append(line)
            continue
        if fence or eq or not s or s[0] in "#<|" or s.startswith(("!!!", "???", "---", "$$", "[^", "\\[", "\\]")):
            out.append(line)
            continue
        for slug, rx in gloss_patterns():
            if slug in done:
                continue
            parts = KEEP.split(line)
            for i in range(0, len(parts), 2):          # even parts are plain text
                m = rx.search(parts[i])
                if m:
                    parts[i] = parts[i][:m.start()] + f"[{m.group(1)}]({up}glossary.md#{slug})" + parts[i][m.end():]
                    done.add(slug)
                    break
            line = "".join(parts)
        out.append(line)
    return "\n".join(out)


def tree_static():
    """The Tree as a plain list, for readers without JavaScript (the script hides it and draws the real Tree)."""
    t = json.loads((ROOT / "docs" / "assets" / "data" / "tree.json").read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in t["nodes"]}
    out = ['<div class="sst-static">', f'<p><strong>{escape(t["goal"]["title"])}.</strong> {escape(t["goal"]["plain"])}</p>']
    if t.get("now"):
        out.append(f'<p><strong>Now:</strong> {escape(t["now"])}</p>')
    for b in [n for n in t["nodes"] if n["parent"] == "goal"]:
        out.append(f'<h2>{escape(b["title"])}</h2><p>{escape(b["plain"])}</p><ul>')
        for c in b["children"]:
            n = nodes[c]
            out.append(f'<li><strong>{escape(n["title"])}</strong> <small>({escape(n["id"])}, {escape(n["status"].lower())})</small>: {escape(n["plain"])}</li>')
        out.append("</ul>")
    out.append("</div>")
    return chr(10).join(out)


def chapter_wrap(md, c, to_root):
    """Chapter template: map strip above the title, 1-minute summary (and story) before the plain-words box,
    mark-as-read and Next/Previous (with a reason) before Sources. The pages keep only their own content."""
    P = DATA["path"]
    box = "\n!!! plain"
    top = shape.listen() + "\n\n" + diagrams.figure(c["n"]) + "\n\n" + shape.summary(c)     # the picture first, then the 1-minute summary and the story
    md = md.replace(box, "\n" + top + box, 1) if box in md else md.replace("\n", "\n\n" + top, 1)
    end = "\n" + shape.chapter_end(P, c, to_root) + "\n\n"
    head, sep, tail = md.partition("\n## Sources")
    return shape.rail(P, c, to_root) + "\n\n" + shape.strip(P, c, to_root) + "\n\n" + head.rstrip("\n") + "\n" + end + (sep + tail if sep else "")


def on_page_markdown(markdown, page, config, files):
    P, to_root = DATA["path"], "../" * page.url.count("/")
    if page.file.src_uri == "index.md" and "<!-- ss:tree-static -->" in markdown:
        markdown = markdown.replace("<!-- ss:tree-static -->", tree_static())
    if page.file.src_uri in DATA["learn"]["by_src"]:
        markdown = lesson_wrap(markdown, page)
    if page.file.src_uri == "learn/index.md" and "<!-- tw:units -->" in markdown:     # the plain unit list (no JavaScript); the app draws its own home over it
        rows = []
        for u in DATA["learn"]["units"]:
            rows.append(f"**Unit {u['n']}. {escape(u['title'])}**\n")
            rows += [f"- [{l['id']} {escape(l['title'])}]({l['src'][len('learn/'):]})" if l.get("src") else f"- {l['id']} {escape(l['title'])} (coming)" for l in u["lessons"]]
            rows.append("")
        markdown = markdown.replace("<!-- tw:units -->", '<div class="tw-static" markdown>\n\n' + "\n".join(rows) + "\n</div>")
    if P is None:                                 # Book 3.0: no Book 2 chapter templates; claim chips and blocks still expand
        return expand(markdown, page.url, DATA)
    c = shape.chapter_for(P, page.file.src_uri)
    if c or page.file.src_uri == "start/story-so-far.md":
        markdown = autolink(markdown, "../" * page.file.src_uri.count("/"))      # before the template adds its own text, so the first mention is the reader's first sight of the word
    if c:
        markdown = chapter_wrap(markdown, c, to_root)
    m = re.fullmatch(r"parts/part(\d)/cheat\.md", page.file.src_uri)
    if m:
        markdown = cheat_page(P["part_by_n"][int(m.group(1))], to_root)
    part = shape.part_for(P, page.file.src_uri)
    if part:
        markdown = f"# Part {part['n']} · {part['name']}\n\n" + shape.part_page(P, part, to_root)
    m = re.fullmatch(r"field-notes/(\d{4}-\d\d-\d\d)\.md", page.file.src_uri)
    if m:
        markdown += shape.note_chapters(P, m.group(1), to_root)                 # the chapters this note taught, from the journey data
    return expand(markdown, page.url, DATA)


def glossary_terms():
    """slug -> [term, plain definition] from docs/glossary.md (used by the popup data and the cheat sheets)."""
    from markdown.extensions.toc import slugify
    text = (ROOT / "docs" / "glossary.md").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^#{2,3} ([^\n]+)\n+(.+?)(?=\n#{2,3} |\Z)", text, re.S | re.M):
        body = re.sub(r"\{\{claim:[^}]+\}\}", "", re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", m.group(2)))
        out[slugify(m.group(1).strip(), "-")] = [m.group(1).strip(), " ".join(body.split()).replace("*", "").replace("`", "")]
    return out


def cheat_page(part, to_root):
    """One printable page per Part, built from the chapters: three lines each, the words used, and the numbers to remember."""
    P, terms, by_id = DATA["path"], glossary_terms(), {c["id"]: c for c in DATA["claims"]}
    chs = [c for c in P["chapters"] if c["part"] == part["n"]]
    words, ids = [], []
    for c in chs:
        md = (ROOT / "docs" / "book" / f"{c['slug']}.md").read_text(encoding="utf-8")
        for slug in re.findall(r"glossary\.md#([a-z0-9-]+)", autolink(md, "")):
            if slug in terms and slug not in words:
                words.append(slug)
        for cid in re.findall(r"\{\{claim:([A-Za-z0-9-]+)\}\}", md + " " + " ".join(c["summary"]) + " " + c.get("story", "")):
            if cid not in ids:
                ids.append(cid)
    nums = [i for i in ids if i in by_id and len(by_id[i]["claim"]) <= 230][:8]
    out = [f"# Cheat sheet: Part {part['n']}, {part['name']}", "", '<p class="ss-meta">One page · print or save as PDF</p>', "",
           '<button type="button" class="ss-demo__btn" data-print>Print or save as PDF</button>', "", "## The chapters in three lines", ""]
    for c in chs:
        out += [f"**{c['n']}. {c['title']}**", ""] + [f"- {line}" for line in c["summary"]] + [""]
    if words:
        out += ["## Words to know", ""] + [f"- **{terms[w][0]}:** {terms[w][1].split('. ')[0].rstrip('.')}." for w in words[:12]] + [""]
    if nums:
        out += ["## Numbers to remember", ""] + [f"- {by_id[i]['claim']} {{{{claim:{i}}}}}" for i in nums] + [""]
    out += [f"[Check yourself](review.md) · [Back to Part {part['n']}](index.md)"]
    return "\n".join(out)


def glossary_json(site):
    """Term -> [name, plain definition], so a tap on a glossary link can show a small popup."""
    out = glossary_terms()
    if len(out) < 20:
        raise PluginError(f"glossary.json has only {len(out)} terms; the glossary format changed?")
    (site / "assets" / "glossary.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def precache_list(site_dir):
    """Shell files: every page and asset, plus 'dir/' for each dir/index.html (pretty URLs).
    Left out: source maps, .gz, lunr language packs (English search never loads them), and
    content images (runtime image cache). Theme images under assets/ stay in the shell."""
    site = Path(site_dir)
    files = []
    for p in sorted(site.rglob("*")):
        rel = p.relative_to(site).as_posix()
        if p.is_dir() or rel == "sw.js" or rel.endswith((".map", ".gz")) or rel.startswith("assets/javascripts/lunr/"):
            continue
        if rel.lower().endswith(IMAGE_EXT) and not rel.startswith("assets/"):
            continue
        if rel.endswith("practice-answers.json"):                  # T174: loaded only after every practice answer is locked
            continue
        files.append(rel)
        if p.name == "index.html":
            files.append(rel[: -len("index.html")] or "./")
    return files


def content_images(site_dir):
    site = Path(site_dir)
    return sorted(p for p in site.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXT
                  and not p.relative_to(site).as_posix().startswith("assets/"))


def on_post_build(config):
    site = Path(config["site_dir"])
    glossary_json(site)
    files = precache_list(site)
    real = [f for f in files if not f.endswith("/")]
    size = sum((site / f).stat().st_size for f in real)
    if size > PRECACHE_BUDGET:
        raise PluginError(f"offline precache is {size / 2**20:.1f} MB, over the {PRECACHE_BUDGET / 2**20:.0f} MB budget")
    digest, img_digest = hashlib.sha256(), hashlib.sha256()
    for f in real:
        digest.update(f.encode() + (site / f).read_bytes())
    for p in content_images(site):
        img_digest.update(p.relative_to(site).as_posix().encode() + p.read_bytes())
    sw = (ROOT / "sw-template.js").read_text(encoding="utf-8")
    sw = (sw.replace("__VERSION__", digest.hexdigest()[:12])
            .replace("__IMG_VERSION__", img_digest.hexdigest()[:12])
            .replace("__SHELL__", json.dumps(files)))
    (site / "sw.js").write_text(sw, encoding="utf-8")
    LOG.info("offline precache: %d entries, %.0f KB; version %s", len(files), size / 1024, digest.hexdigest()[:12])


if __name__ == "__main__":
    d = load()
    validate(d)
    assert "Level 0 of 6" in progress_line(d)
    two = {**d, "levels": [{**lv, "done": datetime.date(2026, 10, 20)} if i < 2 else lv
                             for i, lv in enumerate(d["levels"])]}
    assert "Level 1 of 6" in progress_line(two) and "Next: <b>L2" in progress_line(two)  # L0 + L1 done, L0 not counted
    bad = load()
    bad["candidates"].append(dict(bad["candidates"][0]))
    try:
        validate(bad)
        raise AssertionError("duplicate id not caught")
    except ValueError:
        pass
    assert "<script" not in candidates({"candidates": [{**d["candidates"][0], "note": "<script>x</script>"}]})
    # claim chips: relative link depth, unknown id fails, bad label fails
    first = d["claims"][0]["id"]
    assert f'href="../../claims/#claim-{first.lower()}"' in expand("{{claim:" + first + "}}", "learn/x/", d)
    assert 'href="claims/#claim-' in expand("{{claim:" + first + "}}", "", d)
    for broken in ("{{claim:NOPE}}", "<!-- ss:nope -->"):
        try:
            expand(broken, "", d)
            raise AssertionError(f"{broken} not caught")
        except PluginError:
            pass
    badlabel = load()
    badlabel["claims"][0] = {**badlabel["claims"][0], "label": "SURE"}
    try:
        validate(badlabel)
        raise AssertionError("bad label not caught")
    except ValueError:
        pass
    assert d["score"]["total"] > 0 and 'role="progressbar"' in mission_bar(d) and status_panel(d).count("<dt>") == 6
    assert "ss-card" in mission_detail(d) and f'aria-valuenow="{round(d["score"]["total"])}"' in mission_bar(d)
    print("self-check ok")
