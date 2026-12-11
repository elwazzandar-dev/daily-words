"""Build the open, no-login version for GitHub Pages into site/

site/ is its own git repository (github.com/elwazzandar-dev/daily-words). This copies the
app, word lists and pre-written cards into it, adds what a home-screen web app needs
(manifest, icons, offline cache) and the source files, so the repo is the full project.
Never copies the dev-only files (dev.html, dev-stub.js, dev-date.js).
"""
import json, shutil, time
from pathlib import Path

ROOT = Path(__file__).parent
SITE = ROOT / "site"
LANGS = ("de", "en", "es", "ar")

HEAD = """<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<meta name="description" content="Daily vocabulary trainer for German, English, Spanish and Arabic at C1: a few new words a day, spaced reviews, and Point-Reason-Example-Point practice.">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Daily words">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#F3F0E6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121715" media="(prefers-color-scheme: dark)">
"""
SW_REG = """<script>if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js'));</script>
"""

MANIFEST = {
    "name": "Daily words", "short_name": "Daily words", "start_url": "./", "scope": "./",
    "display": "standalone", "background_color": "#F3F0E6", "theme_color": "#F3F0E6",
    "description": "Daily C1 vocabulary in German, English, Spanish and Arabic.",
    "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
}

SW = """// Offline cache. Network first, so new cards arrive whenever the phone is online.
const CACHE = 'daily-words-%s';
const CORE = %s;
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const url = new URL(r.url);
  const font = url.host === 'fonts.googleapis.com' || url.host === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !font) return;
  e.respondWith(fetch(r).then(res => {
    if (res.ok || res.type === 'opaque') { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)); }
    return res;
  }).catch(() => caches.match(r, {ignoreSearch: true}).then(m => m || caches.match('index.html'))));
});
"""


def main():
    SITE.mkdir(exist_ok=True)
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    lines = [l for l in html.split("\n") if not l.startswith('<meta name="claude:search"')]
    html = "\n".join(lines)
    assert "<title>Daily words</title>\n" in html and "</body>" in html
    html = html.replace("<title>Daily words</title>\n", "<title>Daily words</title>\n" + HEAD, 1)
    html = html.replace("</body>", SW_REG + "</body>", 1)
    (SITE / "index.html").write_text(html, encoding="utf-8")

    for folder in ("words", "cards"):
        (SITE / folder).mkdir(exist_ok=True)
        for l in LANGS:
            shutil.copy2(ROOT / folder / f"{l}.json", SITE / folder / f"{l}.json")

    core = ["./", "index.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"]
    core += [f"words/{l}.json" for l in LANGS] + [f"cards/{l}.json" for l in LANGS]
    (SITE / "manifest.webmanifest").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")
    (SITE / "sw.js").write_text(SW % (time.strftime("%Y%m%d%H%M%S"), json.dumps(core)), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")

    src = SITE / "source"
    (src / "lists").mkdir(parents=True, exist_ok=True)
    (src / "cards").mkdir(parents=True, exist_ok=True)
    for l in LANGS:
        shutil.copy2(ROOT / "src" / f"{l}.txt", src / "lists" / f"{l}.txt")
    for f in sorted((ROOT / "cards-src").glob("*.txt")):
        shutil.copy2(f, src / "cards" / f.name)
    for f in ("build_lists.py", "build_cards.py", "build_site.py", "RESEARCH.md"):
        shutil.copy2(ROOT / f, src / f)
    for bad in ("dev.html", "dev-stub.js", "dev-date.js"):
        assert not list(SITE.rglob(bad)), bad
    print("site built:", sorted(p.name for p in SITE.iterdir() if p.name != ".git"))


if __name__ == "__main__":
    main()
