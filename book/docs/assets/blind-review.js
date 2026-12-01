/* Blind review (T174; research/stage3/t174/RULES-DRAFT-2026-12-01.md; 1 Dec 2026). Pure logic first (tested by book/tools/test_blind_review.mjs), then the page.
   The three panels are Rehearsal's own (window.SSRehearsal, unchanged). The rest differs from Rehearsal on purpose:
   - the deck holds no truth. Only a PRACTICE deck can have a separate answers file. It is loaded only after every practice answer is locked and Ahmed asks for it. A scored deck never loads one;
   - a locked answer never changes, and a half-done sitting continues after a reload or on another day (it is never dropped or started again);
   - the order is fixed by the deck. Every item is answered once.
   Finished sittings go to the private cloud like the other Eyes rounds (source "blind-review-v1:<deck>"). Browser: window.SSBlind. */
(function (root, factory) {
  const api = factory(root);
  if (typeof module === "object" && module.exports) module.exports = api; else { root.SSBlind = api; api.boot(); }
})(typeof self !== "undefined" ? self : this, function (root) {
  "use strict";
  const KEY = "ss-blind-review-v1", SOURCE = "blind-review-v1", SCHEMA = 1;
  const LABEL = { planet: "Planet-like", not: "Not planet-like", unclear: "Unclear" };
  const BUTTONS = ["planet", "not", "unclear"], CONF = ["low", "medium", "high"];
  const MODES = { madeup: "practice", practice: "practice", scored: "test" };                     // the cloud rules know practice, test and real
  const ITEM_KEYS = ["id", "p1", "p2", "ecl", "tc", "box_h", "t_lo", "t_hi", "sigma", "phase", "wp", "ws"];

  // a deck with anything beyond the pictures is refused: one extra field could give the answer away
  function checkDeck(deck) {
    const bad = [];
    if (!deck || deck.v !== 1 || !/^[a-z0-9-]{3,40}$/.test(deck.id || "") || !MODES[deck.kind]) bad.push("header");
    else if (Object.keys(deck).some((k) => !["v", "id", "kind", "size", "items"].includes(k))) bad.push("extra header field");
    const items = (deck && deck.items) || [];
    if (!Array.isArray(items) || !items.length) bad.push("no items");
    else {
      if (!Number.isInteger(deck.size) || deck.size < 1 || items.length % deck.size) bad.push("sitting size");
      if (items.some((x) => ITEM_KEYS.some((k) => !(k in x)) || Object.keys(x).some((k) => !ITEM_KEYS.includes(k)))) bad.push("item fields");
      if (items.some((x) => !/^[0-9a-f]{16}$/.test(x.id)) || new Set(items.map((x) => x.id)).size !== items.length) bad.push("item ids");
    }
    return bad;
  }
  // practice only: {v, deck, answers: {item id: planet | fake | unknown}}. Returns one row per item, or null if anything does not match exactly
  const TRUTH = { planet: "Planted planet", fake: "Known fake", unknown: "Not known" };
  const mayReveal = (deck, place) => !!deck && (deck.kind === "practice" || deck.kind === "madeup") && place.finished && place.answered === deck.items.length;
  function practiceRows(deck, place, file, rounds) {
    if (!mayReveal(deck, place) || !file || file.v !== 1 || file.deck !== deck.id || !file.answers) return null;
    if (Object.keys(file).some((k) => !["v", "deck", "answers"].includes(k))) return null;
    const ids = deck.items.map((x) => x.id), keys = Object.keys(file.answers);
    if (keys.length !== ids.length || ids.some((id) => !Object.hasOwn(file.answers, id) || !Object.hasOwn(TRUTH, file.answers[id]))) return null;
    const said = {};
    for (const r of rounds) if (r.source === sourceOf(deck) && r.status === "done") for (const e of r.a) said[e.id] = e;
    if (ids.some((id) => !said[id])) return null;
    return deck.items.map((item, i) => ({ n: i + 1, item, said: LABEL[said[item.id].ans], is: TRUTH[file.answers[item.id]] }));
  }
  const sittings = (deck) => deck.items.length / deck.size;
  const sourceOf = (deck) => `${SOURCE}:${deck.id}`;
  // counts of answers only: there is no truth here to compare them with
  function summaryOf(a) {
    const out = { n: a.length };
    for (const b of BUTTONS) out[b] = a.filter((e) => e.ans === b).length;
    return out;
  }

  function createStore(storage, opts = {}) {
    const now = opts.now || (() => Date.now()), rid = opts.rid || (() => Math.random().toString(36).slice(2, 8)), listeners = [];
    let lastError = null, unreadable = false;
    function mainDevice() {                                      // one device name across the Eyes pages
      try { const m = root.SSEyes && JSON.parse(storage.getItem(root.SSEyes.KEY)); if (m && m.device && m.device.id) return { id: m.device.id, label: m.device.label || "" }; } catch (e) { /* none */ }
      return null;
    }
    const fresh = () => ({ v: SCHEMA, device: mainDevice() || { id: rid(), label: "" }, rounds: [] });
    function load() {
      let raw = null;
      try { raw = storage.getItem(KEY); } catch (e) { unreadable = true; return fresh(); }
      if (raw == null) return fresh();
      try { const s = JSON.parse(raw); if (s && s.v === SCHEMA && Array.isArray(s.rounds) && s.device) return s; } catch (e) { /* fall through */ }
      unreadable = true;                                         // never start the blind test again over answers we cannot read
      return fresh();
    }
    let db = load();
    function commit(next, event, round) {                        // the new state counts only after it is really saved
      if (unreadable) { lastError = "saved answers could not be read"; return false; }
      try { storage.setItem(KEY, JSON.stringify(next)); } catch (e) { lastError = String((e && e.name) || e); return false; }
      db = next; lastError = null;
      listeners.forEach((f) => { try { f(event, round); } catch (e) { /* a listener must never break saving */ } });
      return true;
    }
    const copy = () => JSON.parse(JSON.stringify(db));
    const reload = () => { if (!unreadable) db = load(); };      // another tab may have saved answers since
    const mine = (deck) => db.rounds.filter((r) => r.source === sourceOf(deck)).sort((x, y) => x.session - y.session);
    return {
      get lastError() { return lastError; }, get unreadable() { return unreadable; }, get device() { return db.device; }, onChange(f) { listeners.push(f); },
      // where Ahmed is: the sitting in progress, or the next one, or finished
      place(deck) {
        reload();
        const rs = mine(deck), open = rs.find((r) => r.status === "open"), done = rs.filter((r) => r.status === "done").length;
        return { done, total: sittings(deck), open: open || null, finished: !open && done >= sittings(deck), answered: rs.reduce((k, r) => k + r.a.length, 0) };
      },
      begin(deck) {                                              // continues an unfinished sitting; otherwise starts the next one
        const p = this.place(deck);
        if (p.open) return p.open;
        if (p.finished) return null;
        const next = copy(), t0 = now();
        const r = { id: `${db.device.id}-${t0.toString(36)}-${rid()}`, v: SCHEMA, mode: MODES[deck.kind], source: sourceOf(deck), n: deck.size, t0, t1: null, status: "open", sync: 0, a: [], s: summaryOf([]), session: p.done };
        next.rounds.push(r);
        return commit(next, "start", r) ? r : null;
      },
      itemsOf(deck, r) { return deck.items.slice(r.session * deck.size, (r.session + 1) * deck.size); },
      // locks the answer to the next unanswered item. It never changes one, and the last answer also finishes the sitting
      lock(deck, rid_, itemId, ans, conf, ms) {
        reload();
        const next = copy(), r = next.rounds.find((x) => x.id === rid_);
        if (!r || r.status !== "open" || r.source !== sourceOf(deck) || !LABEL[ans]) return null;
        const it = this.itemsOf(deck, r)[r.a.length];
        if (!it || it.id !== itemId) return null;
        const e = { i: r.a.length, id: itemId, ans, conf: CONF.includes(conf) ? conf : null, ms: Math.round(ms || 0) };
        r.a.push(e); r.s = summaryOf(r.a);
        const last = r.a.length === r.n;
        if (last) { r.status = "done"; r.t1 = now(); }
        return commit(next, last ? "finish" : "answer", r) ? e : null;
      },
      markSynced(id) {
        reload();
        const next = copy(), r = next.rounds.find((x) => x.id === id);
        if (!r || r.status !== "done") return false;
        r.sync = 1; r.syncAt = now();
        return commit(next, "sync", r);
      },
      rounds() { return db.rounds.slice().reverse(); }, round(id) { return db.rounds.find((r) => r.id === id) || null; },
      unsynced() { return db.rounds.filter((r) => r.status === "done" && !r.sync); },
    };
  }

  // Rehearsal's close-up, with room on the left for large numbers (heights reach 6 digits here) and a true description. If Rehearsal's code ever changes, this stops instead of drawing it wrong
  function closeUp(R, item) {
    const svg = R.svgP2(item), box = 'viewBox="0 0 358 220"', same = ", the same scale for every item";
    if (!svg.includes(box) || !svg.includes(same)) throw new Error("the close-up panel changed");
    return svg.replace(box, 'viewBox="-22 0 380 220"').replace(same, ", and the scale changes to fit each item");
  }

  // ---------- the page ----------
  function mk(tag, attrs, ...kids) {
    const e = root.document.createElement(tag);
    for (const k of Object.keys(attrs || {})) { if (k === "class") e.className = attrs[k]; else if (k === "html") e.innerHTML = attrs[k]; else e.setAttribute(k, attrs[k]); }
    for (const c of kids) e.append(c);
    return e;
  }
  function mount(el) {
    if (el.dataset.ready) return; el.dataset.ready = "1";
    const R = root.SSRehearsal, box = mk("div", { class: "ss-rh" }); el.replaceChildren(box);
    const say = (msg) => box.replaceChildren(mk("p", {}, msg));
    let store;
    try { store = createStore(root.localStorage); } catch (e) { store = createStore({ getItem() { throw new Error("no storage"); }, setItem() { throw new Error("no storage"); } }); }
    if (store.unreadable) { say("Your saved answers on this device could not be read, so the review stays closed. Nothing was changed. Please tell Claude."); return; }
    if (root.SSEyesCloud && root.SSEyes) { try { root.SSEyesCloud.attach(store); } catch (e) { /* the page still works without the cloud */ } }
    fetch(el.dataset.deck).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((deck) => {
      if (checkDeck(deck).length) { say("These items did not pass the safety check, so the review stays closed. Please tell Claude."); return; }
      start(deck);
    }).catch(() => say("The items could not be loaded. Reload the page while you are online."));

    function start(deck) {
      const flow = root.SSEyesFlow(box);
      const warn = () => store.lastError ? mk("p", { class: "ss-rh__warn", role: "alert" }, "This answer was NOT saved (" + store.lastError + "). Please don't go on. Free some space, then press Lock again, or tell Claude.") : "";
      function home() {
        const p = store.place(deck), cloud = mk("p", { class: "ss-rh__cloud" }, root.SSEyesCloud ? root.SSEyesCloud.status() : "Cloud backup: not available on this page.");
        if (root.SSEyesCloud) root.SSEyesCloud.onStatus(() => { cloud.textContent = root.SSEyesCloud.status(); });
        if (p.finished) {
          const practice = mayReveal(deck, p) && el.dataset.answers;
          box.replaceChildren(mk("h3", {}, "All done"), mk("p", {}, practice ? `All ${p.answered} practice answers are locked. Practice never counts. You can now see what each item was.`
            : deck.kind === "scored" ? `All ${p.answered} answers are locked. There is no score here, because this page does not know the truth. Claude checks them once, after they reach the cloud.`
              : `All ${p.answered} answers are locked. This practice has no answers to show here.`), practice ? revealButton() : "", cloud);
        } else {
          const label = p.open ? `Continue sitting ${p.open.session + 1} of ${p.total} (${p.open.a.length} of ${deck.size} done)` : `Start sitting ${p.done + 1} of ${p.total} (${deck.size} items)`;
          const btn = mk("button", { type: "button", class: "ss-rh__go" }, label);
          btn.addEventListener("click", () => { const r = store.begin(deck); if (r) play(r.id); else home(); });
          box.replaceChildren(mk("p", { class: "ss-rh__lead" }, "Look at each dip and say what it looks like. You get no answers along the way. You can stop at any time and carry on from the same item later."), mk("p", { class: "ss-rh__lead" }, mk("strong", {}, "Use the same device and the same browser for everything."), " Your half-done answers are kept only there. ", deck.kind === "scored" ? "Answers from two devices can't be scored together." : ""), btn, warn(), cloud);
        }
        flow.reveal();
      }
      function revealButton() {
        const btn = mk("button", { type: "button", class: "ss-rh__go" }, "Show the practice answers"), out = mk("div", { "aria-live": "polite" });
        btn.addEventListener("click", () => {
          if (btn.disabled || !mayReveal(deck, store.place(deck))) return;
          btn.disabled = true;
          fetch(el.dataset.answers).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((file) => {
            const rows = practiceRows(deck, store.place(deck), file, store.rounds());
            if (!rows) { out.replaceChildren(mk("p", {}, "The practice answers do not match these items, so they stay hidden. Please tell Claude.")); return; }
            btn.remove();
            out.replaceChildren(...rows.map((x) => {
              const d = mk("details", { class: "ss-blind__row" }, mk("summary", { style: "min-height:44px;padding-top:12px;padding-bottom:12px;box-sizing:border-box;cursor:pointer" }, `${x.n}. You said: ${x.said}. It was: ${x.is}.`));
              d.addEventListener("toggle", () => { if (d.open && !d.dataset.drawn) { d.dataset.drawn = "1"; for (const f of [R.svgP1, (x) => closeUp(R, x), R.svgP3]) d.append(mk("div", { class: "ss-rh__panel", html: f(x.item) })); } });
              return d;
            }));
            flow.move(out.querySelector("summary"));
          }).catch(() => { btn.disabled = false; out.replaceChildren(mk("p", {}, "The practice answers could not be loaded. Try again while you are online.")); });
        });
        return mk("div", {}, btn, out);
      }
      function play(id) {
        const r = store.round(id), items = r ? store.itemsOf(deck, r) : [];
        if (!r || r.status !== "open") { home(); return; }
        const i = r.a.length, it = items[i], t0 = Date.now();
        let chosen = null, conf = null, busy = false;
        const btns = {}, confs = {};
        const grid = mk("div", { class: "ss-rh__ans ss-blind__ans", role: "group", "aria-label": "Your answer" });
        for (const c of BUTTONS) { const b = mk("button", { type: "button", class: "ss-rh__a", "aria-pressed": "false" }, LABEL[c]); b.addEventListener("click", () => { chosen = c; for (const k in btns) btns[k].setAttribute("aria-pressed", String(k === c)); lock.disabled = false; }); btns[c] = b; grid.append(b); }
        const row = mk("div", { class: "ss-rh__conf", role: "group", "aria-label": "How sure are you (optional)" }, mk("span", {}, "How sure?"));
        for (const c of CONF) { const b = mk("button", { type: "button", class: "ss-rh__c", "aria-pressed": "false" }, c); b.addEventListener("click", () => { conf = c; for (const k in confs) confs[k].setAttribute("aria-pressed", String(k === c)); }); confs[c] = b; row.append(b); }
        const lock = mk("button", { type: "button", class: "ss-rh__lock", disabled: "true" }, "Lock my answer"), out = mk("div", { "aria-live": "polite" });
        lock.addEventListener("click", () => {
          if (busy || !chosen) return; busy = true;
          const e = store.lock(deck, id, it.id, chosen, conf, Date.now() - t0);
          if (e) { const now_ = store.round(id); if (now_ && now_.status === "open") play(id); else home(); return; }
          busy = false;
          if (store.lastError) out.replaceChildren(warn()); else { out.replaceChildren(mk("p", {}, "This item was already answered in another tab. Opening the next one.")); home(); }
        });
        box.replaceChildren(
          mk("p", { class: "ss-rh__prog" }, `Sitting ${r.session + 1} of ${sittings(deck)} · item ${i + 1} of ${items.length}`),
          mk("div", { class: "ss-rh__panel", html: R.svgP1(it) }), mk("p", { class: "ss-rh__cap" }, "Panel 1: the whole sector. The highlighted column marks the dip. Grey bands mark the pair's own eclipses."),
          mk("div", { class: "ss-rh__panel", html: closeUp(R, it) }), mk("p", { class: "ss-rh__cap" }, "Panel 2: the dip up close. The bottom shows hours from its middle, and the side shows parts per million. The height changes to fit each item, so check the numbers on the side. The grey band only shows the scale, not the noise. The bracket marks the dip."),
          mk("div", { class: "ss-rh__panel", html: R.svgP3(it) }), mk("p", { class: "ss-rh__cap" }, "Panel 3: where the dip falls in the pair's orbit. The shaded parts are its eclipse times."),
          grid, row, lock, out);
        flow.reveal(); flow.move(box.firstElementChild);
      }
      home();
    }
  }
  function boot() {
    const run = () => root.document.querySelectorAll(".ss-blind").forEach(mount);
    if (root.document$ && typeof root.document$.subscribe === "function") root.document$.subscribe(run);
    else if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", run); else run();
  }
  return { KEY, SOURCE, LABEL, TRUTH, BUTTONS, MODES, ITEM_KEYS, checkDeck, mayReveal, practiceRows, closeUp, sittings, sourceOf, summaryOf, createStore, boot, mount };
});
