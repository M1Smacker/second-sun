// Tests for the blind review (book/docs/assets/blind-review.js; T174; 1 Dec 2026). Made-up items only. Usage: node book/tools/test_blind_review.mjs
// What must never go wrong: an answer changed, lost or given twice, a half-done sitting dropped or started again, a deck that carries any truth,
// an answer called saved when it was not, or a round the cloud rules would refuse.
import { createRequire } from "node:module";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url)), req = createRequire(import.meta.url);
const file = path.join(here, "..", "docs", "assets", "blind-review.js");
const B = req(file), R = req(path.join(here, "..", "docs", "assets", "rehearsal.js")), core = req(path.join(here, "..", "docs", "assets", "eyes-core.js"));
let n = 0;
const ok = (c, msg) => { n++; assert.ok(c, msg); console.log("pass:", msg); };
class Storage { constructor() { this.m = new Map(); this.full = false; } getItem(k) { return this.m.has(k) ? this.m.get(k) : null; } setItem(k, v) { if (this.full) { const e = new Error("full"); e.name = "QuotaExceededError"; throw e; } this.m.set(k, String(v)); } }
const item = (i) => ({ id: i.toString(16).padStart(16, "0"), p1: Array(672).fill(0), p2: Array(480).fill(0), ecl: [[3, 3.4]], tc: 10, box_h: 8, t_lo: 9, t_hi: 11, sigma: 100, phase: 0.3, wp: 0.04, ws: 0.04 });
const mkDeck = (extra = {}) => ({ v: 1, id: "made-up-1", kind: "madeup", size: 3, items: Array.from({ length: 6 }, (_, i) => item(i + 1)), ...extra });
let t = 1e12; const opts = { now: () => (t += 1000), rid: () => "abc123" };

// ---- 1. decks with any truth or odd field are refused ----
const deck = mkDeck();
ok(B.checkDeck(deck).length === 0, "a clean made-up deck is accepted");
for (const [k, v] of [["cls", "planet"], ["tier", "clear"], ["meta", {}], ["star", 1], ["sector", 5], ["snr", 9], ["why", "step"], ["kind", "flip"]]) ok(B.checkDeck(mkDeck({ items: [{ ...item(1), [k]: v }, ...deck.items.slice(1)] })).includes("item fields"), `an item with "${k}" is refused`);
ok(B.checkDeck(mkDeck({ key: [1] })).length > 0 && B.checkDeck(mkDeck({ kind: "real" })).length > 0, "an extra deck field or an unknown kind is refused");
ok(B.checkDeck(mkDeck({ size: 4 })).length > 0 && B.checkDeck(mkDeck({ items: [item(1), item(1), item(2)] })).length > 0, "uneven sittings and repeated ids are refused");
ok(B.checkDeck(mkDeck({ items: deck.items.map((x, i) => (i ? x : (({ phase, ...y }) => y)(x))) })).length > 0 && B.checkDeck(null).length > 0, "a missing picture field or no deck is refused");

// ---- 2. locking answers ----
const st = new Storage(), s = B.createStore(st, opts);
ok(s.place(deck).total === 2 && !s.place(deck).open && !s.place(deck).finished, "a new review starts at sitting 1 of 2");
const r1 = s.begin(deck);
ok(r1.mode === "practice" && r1.source === "blind-review-v1:made-up-1" && r1.session === 0 && s.begin(deck).id === r1.id, "starting again continues the open sitting and never makes a second one");
ok(s.lock(deck, r1.id, item(2).id, "planet", null, 5) === null, "skipping ahead is refused");
ok(s.lock(deck, r1.id, item(1).id, "eclipse", null, 5) === null, "an answer that is not on the page is refused");
ok(s.lock(deck, r1.id, item(1).id, "planet", "high", 5).ans === "planet" && s.lock(deck, r1.id, item(1).id, "not", "low", 5) === null && s.round(r1.id).a[0].ans === "planet", "a locked answer never changes");
ok(s.unsynced().length === 0, "a half-done sitting is never sent to the cloud");
ok(s.lock(mkDeck({ id: "other-deck" }), r1.id, item(2).id, "planet", null, 5) === null, "an answer for another deck is refused");

// ---- 3. a reload, another day or another tab continues it ----
const s2 = B.createStore(st, opts);
ok(s2.place(deck).open.id === r1.id && s2.place(deck).open.a.length === 1 && s2.begin(deck).id === r1.id, "after a reload, the sitting continues at item 2");
ok(s2.lock(deck, r1.id, item(2).id, "unclear", "odd", 5).conf === null, "an unknown confidence is saved as none");
ok(s.lock(deck, r1.id, item(2).id, "planet", null, 5) === null && s.round(r1.id).a[1].ans === "unclear", "an older tab sees the newer answer and cannot replace it");

// ---- 4. nothing counts as saved unless it was ----
st.full = true;
ok(s2.lock(deck, r1.id, item(3).id, "not", null, 5) === null && s2.lastError === "QuotaExceededError" && s2.round(r1.id).a.length === 2 && s2.round(r1.id).status === "open", "a failed save reports the error, and the item stays unanswered");
st.full = false;
ok(s2.lock(deck, r1.id, item(3).id, "not", null, 5).i === 2 && s2.round(r1.id).status === "done" && s2.lastError === null, "pressing Lock again saves it, and the last answer finishes the sitting");
const junk = new Storage(); junk.setItem(B.KEY, "{broken");
const sj = B.createStore(junk, opts);
ok(sj.unreadable && sj.begin(deck) === null && junk.getItem(B.KEY) === "{broken", "answers that cannot be read are never replaced, and the review does not start again");

// ---- 5. finishing, and the cloud ----
const doc = core.roundDoc(s2.round(r1.id), s2.device);
ok(Object.keys(doc).every((k) => core.CLOUD_KEYS.includes(k)) && ["practice", "test"].includes(doc.mode) && doc.n === 3 && doc.a.length === 3 && doc.a.length <= 200, "a finished sitting has only the keys and modes the cloud rules allow");
const body = core.toFirestoreBody(s2.round(r1.id), s2.device);
ok(body.fields.a.arrayValue.values.length === 3 && body.fields.s.mapValue.fields.planet.integerValue === "1" && body.fields.source.stringValue === "blind-review-v1:made-up-1", "it can be sent with its answers, counts and source");
ok(s2.unsynced().length === 1 && s2.markSynced(r1.id) && s2.unsynced().length === 0, "a finished sitting is sent once");
const r2 = s2.begin(deck);
ok(r2.session === 1 && s2.itemsOf(deck, r2)[0].id === item(4).id, "sitting 2 starts at item 4");
for (const k of [4, 5, 6]) s2.lock(deck, r2.id, item(k).id, "not", "low", 5);
ok(s2.place(deck).finished && s2.place(deck).answered === 6 && s2.begin(deck) === null, "after the last sitting, it is finished and cannot start again");
const ids = s2.rounds().flatMap((r) => r.a.map((e) => e.id));
ok(ids.length === 6 && new Set(ids).size === 6, "every item has exactly one answer");
ok(!s2.place(mkDeck({ id: "practice-1", kind: "practice" })).finished && B.MODES.scored === "test", "a different deck is kept apart, and scored sittings use the test mode");

// ---- 6. the page knows no truth ----
const src = fs.readFileSync(file, "utf8");
ok(!/\breveal\(item|\.cls\b|\.meta\b|\.tier\b|passLine|dprime/.test(src), "the code never reads a truth field or scores an answer");
ok(Object.keys(B.summaryOf([{ ans: "planet" }])).join() === "n,planet,not,unclear", "its summary only counts answers");
const it = item(1);
ok(/^<svg/.test(R.svgP1(it)) && /^<svg/.test(R.svgP2(it)) && /^<svg/.test(R.svgP3(it)), "Rehearsal's three panels draw a blind item");
// mutations: a check or store with each mistake must behave differently from the real one
const lax = (d) => d.items.some((x) => B.ITEM_KEYS.some((k) => !(k in x)));                  // only looks for missing fields
ok(!lax(mkDeck({ items: [{ ...item(1), cls: "planet" }, ...deck.items.slice(1)] })), "mutation: a check that only looks for missing fields would let a truth field through; the real check does not");
const overwrite = new Storage(); overwrite.setItem(B.KEY, "{broken"); R.createStore({ getItem: () => "{broken", setItem: (k, v) => overwrite.setItem(B.KEY, v) }, opts).startRound({ n: 1, session: 0 });
ok(overwrite.getItem(B.KEY) !== "{broken", "mutation: Rehearsal's store starts again over answers it cannot read (it keeps a copy); the blind store refuses to start");
console.log(`\nall ${n} blind review checks passed`);
