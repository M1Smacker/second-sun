r"""Save a paper's FULL text as plain text, so it can be read from start to end (Ahmed's rule, 30 Nov 2026).
Only arXiv HTML pages (or ar5iv, if arXiv has none). It never opens a PDF and never uses the browser. It prints the size, the section
headings and the number of reference-list entries, so a cut-off text is visible. Usage: python research\tools\fetch_paper.py <arXiv id> <out folder>"""
import html, pathlib, re, sys, urllib.request

aid, out = sys.argv[1], pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}
page = used = None
for u in (f"https://arxiv.org/html/{aid}", f"https://arxiv.org/html/{aid}v1", f"https://ar5iv.labs.arxiv.org/html/{aid}"):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r:
            t = r.read().decode("utf-8", "ignore")
        if "ltx_page_main" in t or "ltx_document" in t:
            page, used = t, u
            break
        print("no full text at", u)
    except Exception as e:
        print("failed", u, type(e).__name__, e)
if page is None:
    sys.exit("NO FULL TEXT FOUND: label every claim from this paper UNCERTAIN")
m = re.search(r"<article.*</article>", page, re.S)
body = m.group(0) if m else page
body = re.sub(r"(?s)<(script|style).*?</\1>", "", body)
body = re.sub(r"(?s)<annotation-xml.*?</annotation-xml>", "", body)
# keep one readable form of each formula: the TeX annotation
body = re.sub(r"(?s)<math[^>]*>.*?<annotation[^>]*>(.*?)</annotation>.*?</math>", r" \1 ", body)
heads = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip() for h in re.findall(r"(?s)<h[1-6][^>]*>(.*?)</h[1-6]>", body)]
refs = len(re.findall(r'class="ltx_bibitem', body))
body = re.sub(r"(?s)<h([1-6])[^>]*>", "\n\n## ", body)
body = re.sub(r"</(p|div|tr|li|figcaption|h[1-6])>", "\n", body)
body = re.sub(r"</t[dh]>", " | ", body)
t = html.unescape(re.sub(r"<[^>]+>", " ", body))
t = re.sub(r"[ \t]+", " ", t)
t = re.sub(r"\n\s*\n+", "\n", t)
k = max(t.rfind("## References"), t.rfind("## Bibliography"), t.rfind("## REFERENCES"))
(out / f"{aid}.txt").write_text(t, encoding="utf-8")
print("source", used, "| characters", len(t), "| lines", t.count("\n"), "| references start at character", k, "| reference entries", refs)
print("headings:", " || ".join(heads))
