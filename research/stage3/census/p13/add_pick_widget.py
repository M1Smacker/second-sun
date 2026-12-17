"""Add the Unit 7 practice choice widget to the book (Claude, 17 Dec 2026). Run once from D:\\second-sun."""
p = 'book/docs/assets/learn.js'; s = open(p, encoding='utf-8').read()
if 'const picks = ' not in s:
    add = '''  /* ---------- Unit 7 practice (17 Dec 2026): pick what made a real dip, then see the answer and why; score kept in this browser only ---------- */
  const picks = (lessonId) => {
    const boxes = $$(".tw-pick"); if (!boxes.length) return;
    const key = `tw-pick-${lessonId}`, st = get(key, {});
    const score = $(".tw-pick-score");
    const show = () => { if (score) { const v = Object.values(get(key, {})); score.textContent = `Your first answers: ${v.filter((x) => x === 1).length} right out of ${v.length} tried (of ${boxes.length}).`; } };
    boxes.forEach((b, k) => {
      const pid = `q${k + 1}`, want = b.dataset.answer, why = b.dataset.why || "";
      const row = document.createElement("div"); row.className = "tw-pick__row";
      const out = document.createElement("p"); out.className = "tw-pick__out"; out.setAttribute("aria-live", "polite");
      (b.dataset.options || "").split("|").forEach((o) => {
        const [code, label] = o.split(":"); const btn = document.createElement("button"); btn.type = "button"; btn.className = "tw-pick__btn"; btn.textContent = label; btn.dataset.code = code;
        btn.addEventListener("click", () => {
          const s2 = get(key, {}); if (!(pid in s2)) { s2[pid] = code === want ? 1 : 0; set(key, s2); }
          row.querySelectorAll("button").forEach((x) => { x.classList.toggle("is-right", x.dataset.code === want); x.classList.toggle("is-wrong", x === btn && code !== want); });
          out.textContent = (code === want ? "Right. " : "Not this time. ") + why; show();
        });
        row.appendChild(btn);
      });
      b.appendChild(row); b.appendChild(out);
      if (pid in st) out.textContent = "You answered this one before; your first answer is what counts in the score.";
    });
    show();
  };
'''
    i = s.find('  const dueKey = "tw-due";'); s = s[:i] + add + s[i:]
    s = s.replace('    problems(id, title);', '    problems(id, title); picks(id);', 1)
    open(p, 'w', encoding='utf-8', newline='\n').write(s)
c = 'book/docs/assets/learn.css'; t = open(c, encoding='utf-8').read()
if '.tw-pick ' not in t:
    t += '''
/* Unit 7 practice choices (17 Dec 2026) */
.tw-pick { margin: 1rem 0 1.6rem; }
.tw-pick__row { display: flex; flex-wrap: wrap; gap: .4rem; margin: .5rem 0; }
.tw-pick__btn { font: 15px var(--ss-head); padding: .45rem .7rem; border-radius: 8px; border: 1px solid var(--ss-line); background: transparent; color: var(--ss-text); cursor: pointer; min-height: 40px; }
.tw-pick__btn.is-right { border-color: #3fa66b; background: rgba(63,166,107,.15); }
.tw-pick__btn.is-wrong { border-color: #d0573f; background: rgba(208,87,63,.15); }
.md-typeset .tw-pick__out { font-size: 15px; color: var(--ss-text); min-height: 1.4em; }
.md-typeset .tw-pick-score { font-family: var(--ss-head); font-weight: 600; }
'''
    open(c, 'w', encoding='utf-8', newline='\n').write(t)
print('ok')
