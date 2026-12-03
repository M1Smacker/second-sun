/* T174 training (3 Dec 2026). Research: research/stage3/t174/TEACHING-NOTES-2026-12-03.md. Deck: research/stage3/t174/train_draw.py.
   Built on what transferred in the studies read: kinds mixed card after card (interleaving), the truth and the one held reason shown at once
   after each answer, the dip always shown with its surroundings, rounds meant to be repeated. Separate from the frozen blind review:
   it reuses Rehearsal's panels and Blind review's close-up (read only) and keeps its own answers on this device only. Browser: window.SSTrain. */
(function (root, factory) {
  const api = factory(root);
  if (typeof module === "object" && module.exports) module.exports = api; else { root.SSTrain = api; api.boot(); }
})(typeof self !== "undefined" ? self : this, function (root) {
  "use strict";
  const KEY = "ss-train-v1";
  const NAME = { planet: "Planet", fake: "Fake" };

  // pure: one finished round's numbers
  function tally(answers) {
    const p = answers.filter((a) => a.truth === "planet"), f = answers.filter((a) => a.truth === "fake");
    return { right: answers.filter((a) => a.ans === a.truth).length, n: answers.length, kept: p.filter((a) => a.ans === "planet").length, planets: p.length, caught: f.filter((a) => a.ans === "fake").length, fakes: f.length };
  }
  const roundsOf = (deck) => deck.items.length / deck.size;
  // pure: the cards of round r, in a fresh order on every try (the kinds stay mixed)
  function cardsOf(deck, r, rand) {
    const v = deck.items.slice(r * deck.size, (r + 1) * deck.size);
    for (let i = v.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [v[i], v[j]] = [v[j], v[i]]; }
    return v;
  }
  function checkDeck(d) {
    return !!d && d.v === 1 && d.kind === "train" && Array.isArray(d.items) && d.items.length > 0 && Number.isInteger(d.size) && d.items.length % d.size === 0
      && d.items.every((x) => NAME[x.truth] && typeof x.why === "string" && Array.isArray(x.p1));
  }
  function load(storage) { try { const s = JSON.parse(storage.getItem(KEY)); if (s && Array.isArray(s.tries)) return s; } catch (e) { /* fresh */ } return { tries: [] }; }
  function save(storage, s) { try { storage.setItem(KEY, JSON.stringify(s)); return true; } catch (e) { return false; } }

  // ---------- the page ----------
  function mk(tag, attrs, ...kids) {
    const e = root.document.createElement(tag);
    for (const k of Object.keys(attrs || {})) { if (k === "class") e.className = attrs[k]; else if (k === "html") e.innerHTML = attrs[k]; else e.setAttribute(k, attrs[k]); }
    for (const c of kids) e.append(c);
    return e;
  }
  function mount(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const R = root.SSRehearsal, B = root.SSBlind, box = mk("div", { class: "ss-rh ss-train" }); el.replaceChildren(box);
    const say = (msg) => box.replaceChildren(mk("p", {}, msg));
    if (!R || !B) { say("The pictures could not be drawn on this page. Please tell Claude."); return; }
    let storage; try { storage = root.localStorage; } catch (e) { storage = { getItem() { return null; }, setItem() { throw new Error("no storage"); } }; }
    fetch(el.dataset.deck).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((deck) => {
      if (!checkDeck(deck)) { say("The training cards did not load correctly. Please tell Claude."); return; }
      start(deck);
    }).catch(() => say("The cards could not be loaded. Reload the page while you are online."));

    function start(deck) {
      const flow = root.SSEyesFlow ? root.SSEyesFlow(box) : { reveal() {}, move() {} };
      function home() {
        const s = load(storage), n = roundsOf(deck), rows = mk("div", { class: "ss-train__rounds" });
        for (let r = 0; r < n; r++) {
          const tries = s.tries.filter((t) => t.round === r && t.done), last = tries[tries.length - 1];
          const btn = mk("button", { type: "button", class: "ss-rh__go" }, last ? `Round ${r + 1} again` : `Round ${r + 1}`);
          btn.addEventListener("click", () => play(r));
          rows.append(mk("div", { class: "ss-train__row" }, btn, mk("span", { class: "ss-train__best" }, last ? `last: ${last.right} of ${last.n}` + (tries.length > 1 ? ` · ${tries.length} tries` : "") : `${deck.size} cards`)));
        }
        box.replaceChildren(rows);
        flow.reveal();
      }
      function play(r) {
        const cards = cardsOf(deck, r, Math.random), answers = [];
        const show = (i) => {
          const it = cards[i], t0 = Date.now(), out = mk("div", { class: "ss-train__out", "aria-live": "polite" });
          const grid = mk("div", { class: "ss-rh__ans ss-train__ans", role: "group", "aria-label": "Your answer" });
          for (const c of ["planet", "fake"]) {
            const b = mk("button", { type: "button", class: "ss-rh__a" }, NAME[c]);
            b.addEventListener("click", () => {
              if (grid.dataset.done) return; grid.dataset.done = "1";
              const ok = c === it.truth;
              answers.push({ truth: it.truth, ans: c, ms: Date.now() - t0 });
              grid.querySelectorAll("button").forEach((x) => { x.disabled = true; });
              b.setAttribute("aria-pressed", "true");
              const last = i + 1 === cards.length, next = mk("button", { type: "button", class: "ss-rh__lock" }, last ? "See the round" : "Next card");
              next.addEventListener("click", () => (last ? end(r, answers) : show(i + 1)));
              out.replaceChildren(
                mk("p", { class: "ss-train__verdict " + (ok ? "is-right" : "is-wrong") }, (ok ? "Right. " : "No. ") + (it.truth === "planet" ? "A planted planet." : "A fake.")),
                mk("p", { class: "ss-train__why" }, "Why Petrova held it: " + it.why + "."), next);
              flow.move(out);
            });
            grid.append(b);
          }
          box.replaceChildren(
            mk("p", { class: "ss-rh__prog" }, `Round ${r + 1} · card ${i + 1} of ${cards.length}`),
            mk("div", { class: "ss-rh__panel", html: R.svgP1(it) }), mk("p", { class: "ss-rh__cap" }, "The whole sector. The highlighted column is the dip."),
            mk("div", { class: "ss-rh__panel", html: B.closeUp(R, it) }), mk("p", { class: "ss-rh__cap" }, "The dip up close. The bracket marks it."),
            mk("div", { class: "ss-rh__panel", html: R.svgP3(it) }), mk("p", { class: "ss-rh__cap" }, "Where it falls in the pair's orbit."),
            grid, out);
          flow.reveal(); flow.move(box.firstElementChild);
        };
        show(0);
      }
      function end(r, answers) {
        const t = tally(answers), s = load(storage);
        s.tries.push(Object.assign({ round: r, done: true, at: Date.now(), a: answers }, t));
        const kept = save(storage, s);
        const again = mk("button", { type: "button", class: "ss-rh__go" }, "Again"), back = mk("button", { type: "button", class: "ss-rh__lock" }, "All rounds");
        again.addEventListener("click", () => play(r)); back.addEventListener("click", home);
        box.replaceChildren(mk("h3", {}, `${t.right} of ${t.n}`),
          mk("p", {}, `Planets kept: ${t.kept} of ${t.planets}. Fakes caught: ${t.caught} of ${t.fakes}.`),
          kept ? "" : mk("p", { class: "ss-rh__warn" }, "This round could not be saved on this device."), again, back);
        flow.reveal(); flow.move(box.firstElementChild);
      }
      home();
    }
  }
  function boot() {
    const run = () => root.document.querySelectorAll(".ss-train-deck").forEach(mount);
    if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", run); else run();
  }
  return { KEY, tally, cardsOf, checkDeck, roundsOf, boot, mount };
});
