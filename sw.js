// Second Sun offline cache (SITE-BLUEPRINT.md §6). hooks.py fills in VERSION, IMG_VERSION and SHELL.
// 1. Shell: every HTML page + CSS/JS/icons/search index, fetched in small batches at install.
//    A file that fails is skipped (and fetched at runtime later), so one bad file never kills offline mode.
// 2. Images: cached the first time they are viewed, capped at IMAGE_CAP entries, oldest out first.
// 3. Fresh first (bug 62, 2 Nov 2026): every page, style, script and data file asks the network first
//    (revalidating, so GitHub's 10 minute browser copy never wins) and waits at most FRESH_MS; offline or
//    slow, the saved copy answers exactly as before. So a refresh always brings the newest book while online.
//    Fonts stay cache-first (they never change in place); images keep their own cache.
// 4. Updates: a new worker WAITS. The page shows "Updated. Reload"; the worker takes over only when
//    the reader taps it (message SKIP_WAITING). No forced reloads mid-read. A worker that installs deletes the
//    shell caches of workers that were replaced before they ever ran (only the active worker's cache and its own stay).
const VERSION = "6773ddcd97a0";
const IMG_VERSION = "e3b0c44298fc";
const SHELL = ["404.html", "assets/blind-review.js", "assets/book.js", "assets/book3.css", "assets/book3.js", "assets/data/learn.json", "assets/data/lessons/u1-eclipse.json", "assets/data/lessons/u1-planet-a.json", "assets/data/lessons/u1-planet-b.json", "assets/data/lessons/u1-quiet-day-30.json", "assets/data/lessons/u1-quiet-day.json", "assets/data/lessons/u1-sector.json", "assets/data/lessons/u2-four-sectors.json", "assets/data/lessons/u3-51peg-rv.json", "assets/data/lessons/u3-a0-spectrum.json", "assets/data/lessons/u3-glow-reddwarf.json", "assets/data/lessons/u3-glow-sun.json", "assets/data/lessons/u3-tess-response.json", "assets/data/lessons/u4-eb-folded.json", "assets/data/lessons/u4-eclipse-primary.json", "assets/data/lessons/u4-eclipse-secondary.json", "assets/data/lessons/u4-separation.json", "assets/data/lessons/u4-stability.json", "assets/data/lessons/u5-background.json", "assets/data/lessons/u5-one-sector.json", "assets/data/lessons/u5-raw-sector.json", "assets/data/lessons/u5-scatter.json", "assets/data/lessons/u6-smoothed.json", "assets/data/lessons/u7-dump.json", "assets/data/lessons/u7-gap-edge.json", "assets/data/lessons/u7-p01.json", "assets/data/lessons/u7-p02.json", "assets/data/lessons/u7-p03.json", "assets/data/lessons/u7-p04.json", "assets/data/lessons/u7-p05.json", "assets/data/lessons/u7-p06.json", "assets/data/lessons/u7-p07.json", "assets/data/lessons/u7-p08.json", "assets/data/lessons/u7-p09.json", "assets/data/lessons/u7-p10.json", "assets/data/lessons/u7-p11.json", "assets/data/lessons/u7-p12.json", "assets/data/lessons/u7-p13.json", "assets/data/lessons/u7-p14.json", "assets/data/lessons/u7-p15.json", "assets/data/lessons/u7-p16.json", "assets/data/lessons/u7-p17.json", "assets/data/lessons/u7-p18.json", "assets/data/lessons/u7-p19.json", "assets/data/lessons/u7-p20.json", "assets/data/lessons/u7-p21.json", "assets/data/lessons/u7-p22.json", "assets/data/lessons/u7-p23.json", "assets/data/lessons/u7-p24.json", "assets/data/lessons/u7-p25.json", "assets/data/lessons/u7-p26.json", "assets/data/lessons/u7-p27.json", "assets/data/lessons/u7-p28.json", "assets/data/lessons/u7-p29.json", "assets/data/lessons/u7-p30.json", "assets/data/lessons/u7-quadrature.json", "assets/data/lessons/u7-repeat.json", "assets/data/lessons/u7-shared-c.json", "assets/data/lessons/u7-shared-stack.json", "assets/data/lessons/u7-too-deep.json", "assets/data/lessons/u7-wrong-clock.json", "assets/data/toi1338-s98.json", "assets/data/tree.json", "assets/data/watch-g2-sealed.json", "assets/data/watch-g3.json", "assets/data/watch-r1.json", "assets/data/watch.json", "assets/demos.js", "assets/extra.css", "assets/eyes-cloud.js", "assets/eyes-core.js", "assets/eyes-feedback.js", "assets/eyes-flow.js", "assets/eyes-hard.js", "assets/eyes-strength.js", "assets/favicon-64.png", "assets/fonts/atkinson-hyperlegible-next-latin-wght-italic.woff2", "assets/fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2", "assets/fonts/ibm-plex-mono-latin-400-normal.woff2", "assets/fonts/ibm-plex-mono-latin-500-normal.woff2", "assets/fonts/ibm-plex-sans-latin-400-normal.woff2", "assets/fonts/ibm-plex-sans-latin-600-normal.woff2", "assets/fonts/literata-latin-wght-italic.woff2", "assets/fonts/literata-latin-wght-normal.woff2", "assets/fonts/OFL-atkinson-hyperlegible-next.txt", "assets/fonts/OFL-ibm-plex-sans.txt", "assets/fonts/OFL-ibm-plex.txt", "assets/fonts/OFL-literata.txt", "assets/fonts/OFL-noto-sans-math.txt", "assets/fonts/OFL-noto-sans-symbols-2.txt", "assets/fonts/ss-cross.woff2", "assets/fonts/ss-symbols.woff2", "assets/glossary.json", "assets/icon-180.png", "assets/icon-512.png", "assets/images/favicon.png", "assets/img/nasa/ACD20-0045-002.jpg", "assets/img/nasa/PIA14724.jpg", "assets/img/nasa/PIA14725.jpg", "assets/javascripts/bundle.d7400e89.min.js", "assets/javascripts/workers/search.2c215733.min.js", "assets/katex/auto-render.min.js", "assets/katex/fonts/KaTeX_AMS-Regular.woff2", "assets/katex/fonts/KaTeX_Caligraphic-Bold.woff2", "assets/katex/fonts/KaTeX_Caligraphic-Regular.woff2", "assets/katex/fonts/KaTeX_Fraktur-Bold.woff2", "assets/katex/fonts/KaTeX_Fraktur-Regular.woff2", "assets/katex/fonts/KaTeX_Main-Bold.woff2", "assets/katex/fonts/KaTeX_Main-BoldItalic.woff2", "assets/katex/fonts/KaTeX_Main-Italic.woff2", "assets/katex/fonts/KaTeX_Main-Regular.woff2", "assets/katex/fonts/KaTeX_Math-BoldItalic.woff2", "assets/katex/fonts/KaTeX_Math-Italic.woff2", "assets/katex/fonts/KaTeX_SansSerif-Bold.woff2", "assets/katex/fonts/KaTeX_SansSerif-Italic.woff2", "assets/katex/fonts/KaTeX_SansSerif-Regular.woff2", "assets/katex/fonts/KaTeX_Script-Regular.woff2", "assets/katex/fonts/KaTeX_Size1-Regular.woff2", "assets/katex/fonts/KaTeX_Size2-Regular.woff2", "assets/katex/fonts/KaTeX_Size3-Regular.woff2", "assets/katex/fonts/KaTeX_Size4-Regular.woff2", "assets/katex/fonts/KaTeX_Typewriter-Regular.woff2", "assets/katex/katex.min.css", "assets/katex/katex.min.js", "assets/katex/LICENSE", "assets/learn.css", "assets/learn.js", "assets/logo.svg", "assets/observatory.css", "assets/rehearsal-deck.json", "assets/rehearsal.js", "assets/shape.css", "assets/stylesheets/main.ec1eaa64.min.css", "assets/stylesheets/palette.ab4e12ef.min.css", "assets/t174/practice-deck.json", "assets/t174/scored-deck.json", "assets/tour.js", "assets/train/train-deck.json", "assets/train.js", "assets/tree.css", "assets/tree.js", "assets/watch.js", "blind-review/index.html", "blind-review/", "blind-review/practice/index.html", "blind-review/practice/", "blind-review/train/index.html", "blind-review/train/", "book/01-stars-names-missions/index.html", "book/01-stars-names-missions/", "book/02-light-curves/index.html", "book/02-light-curves/", "book/03-our-data/index.html", "book/03-our-data/", "book/04-two-suns/index.html", "book/04-two-suns/", "book/05-wandering-transits/index.html", "book/05-wandering-transits/", "book/06-orbits-three-body/index.html", "book/06-orbits-three-body/", "book/07-noise-and-statistics/index.html", "book/07-noise-and-statistics/", "book/08-our-detector/index.html", "book/08-our-detector/", "book/09-fake-planets/index.html", "book/09-fake-planets/", "book/10-vetting/index.html", "book/10-vetting/", "book/11-pixels-and-neighbours/index.html", "book/11-pixels-and-neighbours/", "book/12-stanley/index.html", "book/12-stanley/", "book/13-your-workshop/index.html", "book/13-your-workshop/", "book/14-credit-and-publishing/index.html", "book/14-credit-and-publishing/", "book/15-mistakes-as-lessons/index.html", "book/15-mistakes-as-lessons/", "candidates/index.html", "candidates/", "claims/index.html", "claims/", "eyes/index.html", "eyes/", "field-notes/2026-10-19/index.html", "field-notes/2026-10-19/", "field-notes/2026-10-20/index.html", "field-notes/2026-10-20/", "field-notes/2026-10-21/index.html", "field-notes/2026-10-21/", "field-notes/2026-10-23/index.html", "field-notes/2026-10-23/", "field-notes/2026-10-24/index.html", "field-notes/2026-10-24/", "field-notes/2026-10-27/index.html", "field-notes/2026-10-27/", "field-notes/2026-10-28/index.html", "field-notes/2026-10-28/", "field-notes/2026-10-29/index.html", "field-notes/2026-10-29/", "field-notes/2026-10-30/index.html", "field-notes/2026-10-30/", "field-notes/2026-10-31/index.html", "field-notes/2026-10-31/", "field-notes/2026-11-02/index.html", "field-notes/2026-11-02/", "field-notes/2026-11-03/index.html", "field-notes/2026-11-03/", "field-notes/2026-11-04/index.html", "field-notes/2026-11-04/", "field-notes/2026-11-10/index.html", "field-notes/2026-11-10/", "field-notes/2026-11-11/index.html", "field-notes/2026-11-11/", "field-notes/2026-11-14/index.html", "field-notes/2026-11-14/", "field-notes/2026-11-18/index.html", "field-notes/2026-11-18/", "field-notes/2026-11-22/index.html", "field-notes/2026-11-22/", "field-notes/2026-11-23/index.html", "field-notes/2026-11-23/", "field-notes/2026-11-24/index.html", "field-notes/2026-11-24/", "field-notes/2026-11-30/index.html", "field-notes/2026-11-30/", "field-notes/2026-12-01/index.html", "field-notes/2026-12-01/", "field-notes/2026-12-02/index.html", "field-notes/2026-12-02/", "field-notes/2026-12-14/index.html", "field-notes/2026-12-14/", "field-notes/index.html", "field-notes/", "glossary/index.html", "glossary/", "index.html", "./", "labs/lab0-workbench/index.html", "labs/lab0-workbench/", "labs/lab1-name-to-number/index.html", "labs/lab1-name-to-number/", "labs/lab2-get-the-data/index.html", "labs/lab2-get-the-data/", "labs/lab3-plot-and-read/index.html", "labs/lab3-plot-and-read/", "labs/lab4-find-a-dip/index.html", "labs/lab4-find-a-dip/", "labs/lab5-two-suns/index.html", "labs/lab5-two-suns/", "labs/lab6-fake-planets/index.html", "labs/lab6-fake-planets/", "labs/lab7-pixels/index.html", "labs/lab7-pixels/", "labs/lab8-read-stanley/index.html", "labs/lab8-read-stanley/", "labs/lab9-your-star/index.html", "labs/lab9-your-star/", "learn/index.html", "learn/", "learn/l1-dip-depth/index.html", "learn/l1-dip-depth/", "learn/u1/l1-a-light-curve/index.html", "learn/u1/l1-a-light-curve/", "learn/u1/l2-percent-and-ppm/index.html", "learn/u1/l2-percent-and-ppm/", "learn/u1/l3-noise/index.html", "learn/u1/l3-noise/", "learn/u1/l4-what-a-dip-looks-like/index.html", "learn/u1/l4-what-a-dip-looks-like/", "learn/u2/l1-orbits-and-periods/index.html", "learn/u2/l1-orbits-and-periods/", "learn/u2/l2-how-long-a-dip-lasts/index.html", "learn/u2/l2-how-long-a-dip-lasts/", "learn/u2/l3-why-stars-differ/index.html", "learn/u2/l3-why-stars-differ/", "learn/u2/l4-light-from-two-stars/index.html", "learn/u2/l4-light-from-two-stars/", "learn/u2/l5-gravity-from-scratch/index.html", "learn/u2/l5-gravity-from-scratch/", "learn/u3/l1-what-light-is/index.html", "learn/u3/l1-what-light-is/", "learn/u3/l2-hot-things-glow/index.html", "learn/u3/l2-hot-things-glow/", "learn/u3/l3-fingerprints/index.html", "learn/u3/l3-fingerprints/", "learn/u3/l4-doppler/index.html", "learn/u3/l4-doppler/", "learn/u4/l1-eclipsing-binaries/index.html", "learn/u4/l1-eclipsing-binaries/", "learn/u4/l2-how-two-stars-orbit/index.html", "learn/u4/l2-how-two-stars-orbit/", "learn/u4/l3-measuring-stars/index.html", "learn/u4/l3-measuring-stars/", "learn/u4/l4-planets-around-two-suns/index.html", "learn/u4/l4-planets-around-two-suns/", "learn/u4/l5-stability-and-rarity/index.html", "learn/u4/l5-stability-and-rarity/", "learn/u5/l1-telescopes-collecting-light/index.html", "learn/u5/l1-telescopes-collecting-light/", "learn/u5/l2-how-tess-watches/index.html", "learn/u5/l2-how-tess-watches/", "learn/u5/l3-pixels-to-light-curves/index.html", "learn/u5/l3-pixels-to-light-curves/", "learn/u5/l4-what-goes-wrong/index.html", "learn/u5/l4-what-goes-wrong/", "learn/u6/l1-smoothing-slow-changes/index.html", "learn/u6/l1-smoothing-slow-changes/", "learn/u7/l1-dips-the-spacecraft-makes/index.html", "learn/u7/l1-dips-the-spacecraft-makes/", "learn/u7/l2-dips-the-binary-makes/index.html", "learn/u7/l2-dips-the-binary-makes/", "learn/u7/l3-too-deep-and-too-early/index.html", "learn/u7/l3-too-deep-and-too-early/", "learn/u7/l4-practice-judge-30-dips/index.html", "learn/u7/l4-practice-judge-30-dips/", "manifest.webmanifest", "parts/part1/cheat/index.html", "parts/part1/cheat/", "parts/part1/index.html", "parts/part1/", "parts/part1/labs/index.html", "parts/part1/labs/", "parts/part1/review/index.html", "parts/part1/review/", "parts/part2/cheat/index.html", "parts/part2/cheat/", "parts/part2/index.html", "parts/part2/", "parts/part2/labs/index.html", "parts/part2/labs/", "parts/part2/review/index.html", "parts/part2/review/", "parts/part3/cheat/index.html", "parts/part3/cheat/", "parts/part3/index.html", "parts/part3/", "parts/part3/labs/index.html", "parts/part3/labs/", "parts/part3/review/index.html", "parts/part3/review/", "parts/part4/cheat/index.html", "parts/part4/cheat/", "parts/part4/index.html", "parts/part4/", "parts/part4/labs/index.html", "parts/part4/labs/", "parts/part4/review/index.html", "parts/part4/review/", "parts/part5/cheat/index.html", "parts/part5/cheat/", "parts/part5/index.html", "parts/part5/", "parts/part5/labs/index.html", "parts/part5/labs/", "parts/part5/review/index.html", "parts/part5/review/", "parts/part6/cheat/index.html", "parts/part6/cheat/", "parts/part6/index.html", "parts/part6/", "parts/part6/labs/index.html", "parts/part6/labs/", "parts/part6/review/index.html", "parts/part6/review/", "progress/index.html", "progress/", "quests/index.html", "quests/", "reference/for-astronomers/index.html", "reference/for-astronomers/", "reference/prior-work/index.html", "reference/prior-work/", "reference/reading-list/index.html", "reference/reading-list/", "rehearsal/index.html", "rehearsal/", "search/search_index.json", "shelf/index.html", "shelf/", "sitemap.xml", "start/first-search/index.html", "start/first-search/", "start/how-to-read/index.html", "start/how-to-read/", "start/index.html", "start/", "start/journey/index.html", "start/journey/", "start/story-so-far/index.html", "start/story-so-far/", "training/index.html", "training/", "versions/index.html", "versions/", "watch/index.html", "watch/"];
// FIX 100 CX2-01 (Codex 021): Book 3 caches start "b3-". The frozen Book 2 worker at /v2/ deletes every "ss-" cache but its own
// when it activates, and cache names are shared by the whole site, so Book 3 must never use "ss-"; and Book 3 deletes only "b3-" caches.
const P = "b3-";
const SHELL_CACHE = P + "shell-" + VERSION;
const IMAGE_CACHE = P + "images-" + IMG_VERSION;
const META_CACHE = P + "meta";                       // one entry: the shell cache of the worker that is running
const IMAGE_CAP = 150;
const BATCH = 8;
const FRESH_MS = 3000;

const abs = (p) => new URL(p, self.registration.scope).href;
const SHELL_SET = new Set(SHELL.map(abs));
const isImage = (url) => /\.(png|jpe?g|gif|webp|avif|svg)$/i.test(url.pathname);
const isFont = (url) => /\.(woff2?|ttf|otf)$/i.test(url.pathname);

async function precache() {
  const cache = await caches.open(SHELL_CACHE);
  for (let i = 0; i < SHELL.length; i += BATCH) {
    await Promise.allSettled(SHELL.slice(i, i + BATCH).map(async (p) => {
      const res = await fetch(new Request(abs(p), { cache: "no-cache" }));   // revalidate: never precache a stale HTTP-cached copy
      if (!res.ok || res.redirected) throw new Error(`${res.status} ${p}`);
      await cache.put(abs(p), res);
    }));
  }
}

// Delete the shell caches of workers that were replaced while waiting. Needs the note the running worker left
// at activation; with no note (first install, or the worker before this change) nothing is deleted.
async function pruneReplaced() {
  const note = await (await caches.open(META_CACHE)).match("active");
  if (!note) return;
  const running = await note.text();
  const keys = await caches.keys();
  await Promise.all(keys.filter((k) => k.startsWith(P + "shell-") && k !== SHELL_CACHE && k !== running).map((k) => caches.delete(k)));
}

self.addEventListener("install", (e) => e.waitUntil(precache().then(pruneReplaced)));

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys
        .filter((k) => k.startsWith(P) && k !== SHELL_CACHE && k !== IMAGE_CACHE && k !== META_CACHE)
        .map((k) => caches.delete(k))))
      .then(() => caches.open(META_CACHE))
      .then((meta) => meta.put("active", new Response(SHELL_CACHE)))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (e) => {
  if (e.data && e.data.type === "SKIP_WAITING") self.skipWaiting();
});

async function fromShell(req) {
  const cache = await caches.open(SHELL_CACHE);
  const hit = await cache.match(req, { ignoreSearch: true });
  if (hit) return hit;
  // "/learn" -> "/learn/" (the cached pretty URL): one redirect, and the target ends in "/" so it can't loop
  const url = new URL(req.url);
  if (req.mode === "navigate" && !url.pathname.endsWith("/") && !/\.[a-z0-9]+$/i.test(url.pathname)) {
    const slashed = url.origin + url.pathname + "/" + url.search;
    if (await cache.match(slashed, { ignoreSearch: true })) return Response.redirect(slashed, 301);
  }
  try {
    const res = await fetch(req);
    // fill in anything the install skipped; never store redirects or other origins
    if (res.ok && res.type === "basic" && !res.redirected) await cache.put(req, res.clone());
    return res;
  } catch (err) {
    if (req.mode === "navigate") {
      const notFound = await cache.match(abs("404.html"));
      if (notFound) return notFound;
    }
    return Response.error();
  }
}

// Network first, with the saved copy as the fallback (offline, a server error, or slower than FRESH_MS).
// A late network answer still refreshes the saved copy. Redirects (/learn -> /learn/) pass straight through.
async function freshFirst(e, req) {
  let saved = Promise.resolve();
  const net = fetch(req, { cache: "no-cache" }).then((res) => {
    if (res.status >= 500) throw new Error(String(res.status));
    if (res.ok && res.type === "basic" && !res.redirected) {
      const copy = res.clone();
      saved = caches.open(SHELL_CACHE).then((c) => c.put(req, copy)).catch(() => {});
    }
    return res;
  });
  e.waitUntil(net.then(() => saved, () => {}));
  const first = await Promise.race([net.then((r) => r, () => null), new Promise((done) => setTimeout(done, FRESH_MS, null))]);
  return first || fromShell(req);                   // null = offline, a server error, or too slow
}

async function trimImages(cache) {
  const keys = await cache.keys();                  // insertion order = oldest first
  for (let i = 0; i < keys.length - IMAGE_CAP; i++) await cache.delete(keys[i]);
}

async function fromImages(req) {
  const cache = await caches.open(IMAGE_CACHE);
  const hit = await cache.match(req, { ignoreSearch: true });
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res.ok && res.type === "basic") {
      await cache.put(req, res.clone());
      await trimImages(cache);
    }
    return res;
  } catch (err) {
    if (req.mode === "navigate") {                // opening an unvisited image offline: show the 404 page
      const notFound = await (await caches.open(SHELL_CACHE)).match(abs("404.html"));
      if (notFound) return notFound;
    }
    return Response.error();
  }
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin || url.pathname.endsWith("/sw.js")) return;
  e.respondWith(isImage(url) && !SHELL_SET.has(url.href) ? fromImages(req) : isFont(url) ? fromShell(req) : freshFirst(e, req));
});
