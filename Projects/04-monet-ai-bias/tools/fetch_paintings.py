"""Fetch public-domain Monet paintings from Wikimedia Commons (1000 px thumbs) + licence info."""
import json, os, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
UA = {"User-Agent": "reel-builder/1.0 (video production script)"}
QUERIES = [
    ("impression_sunrise", "Claude Monet Impression soleil levant"),
    ("woman_parasol", "Claude Monet Woman with a Parasol Madame Monet and Her Son"),
    ("japanese_bridge", "Claude Monet The Water Lily Pond Japanese bridge 1899"),
    ("parliament_sunset", "Claude Monet Houses of Parliament Sunset"),
    ("poppy_field", "Claude Monet Poppy Field Argenteuil"),
    ("haystacks", "Claude Monet Haystacks end of summer"),
]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


out = []
for key, q in QUERIES:
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 6,
        "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1000})
    try:
        d = json.loads(get(api))
    except Exception as e:
        print(key, "search failed", e); continue
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    pick = None
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = (meta.get("LicenseShortName", {}) or {}).get("value", "")
        if ii.get("mime") in ("image/jpeg", "image/png") and ("Public domain" in lic or "PD" in lic or "CC0" in lic) and ii.get("width", 0) >= 800:
            pick = (p["title"], ii, lic, meta); break
    if not pick:
        print(key, "no PD jpeg found"); continue
    title, ii, lic, meta = pick
    data = get(ii["thumburl"])
    fn = f"assets/img/m_{key}.jpg"
    open(fn, "wb").write(data)
    out.append({"key": key, "file": fn, "title": title, "license": lic, "w": ii.get("thumbwidth"), "h": ii.get("thumbheight"),
                "source": ii.get("descriptionurl")})
    print(key, "->", title, lic, ii.get("thumbwidth"), ii.get("thumbheight"), len(data) // 1024, "KB", flush=True)
json.dump(out, open("data/paintings.json", "w", encoding="utf-8"), indent=1)
print("done", len(out))
