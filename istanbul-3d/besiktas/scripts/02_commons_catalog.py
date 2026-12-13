"""Wikimedia Commons: Beşiktaş kutusundaki tüm konum etiketli dosyaları kataloglar.

1) gsbbox geosearch, 500 sınırına takılan kutular 4'e bölünerek (quadtree) taranır.
2) Her dosya için imageinfo (url, boyut, tarih, yazar, lisans) + wikitext'ten
   kamera yönü ({{Location|...|heading:NNN}}) ve kategoriler alınır.
Çıktı: data/commons/commons_besiktas.jsonl
"""
import json, os, re, sys, time
import requests

API = "https://commons.wikimedia.org/w/api.php"
UA = "Besiktas3DReferenceCatalog/0.1 (non-commercial research; low-rate)"
W, S, E, N = 28.985, 41.032, 29.062, 41.112
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "commons")
os.makedirs(OUT, exist_ok=True)
sess = requests.Session()
sess.headers["User-Agent"] = UA


def call(params):
    params = {**params, "format": "json", "formatversion": "2", "maxlag": "5"}
    for attempt in range(12):
        r = sess.get(API, params=params, timeout=60)
        if r.status_code == 429 or r.status_code >= 500:
            wait = int(r.headers.get("Retry-After", "0") or 0) or 30 * (attempt + 1)
            print(f"  {r.status_code}, {wait}s bekleniyor", flush=True)
            time.sleep(min(300, wait))
            continue
        j = r.json()
        if "error" in j and j["error"].get("code") == "maxlag":
            time.sleep(5)
            continue
        time.sleep(1.2)
        return j
    raise RuntimeError(f"API başarısız: {params}")


def geosearch(w, s, e, n, depth=0):
    j = call({"action": "query", "list": "geosearch", "gsbbox": f"{n}|{w}|{s}|{e}",
              "gsnamespace": "6", "gslimit": "500", "gsprimary": "all"})
    res = j.get("query", {}).get("geosearch", [])
    if len(res) >= 500 and depth < 12:
        mx, my = (w + e) / 2, (s + n) / 2
        out = []
        for box in ((w, s, mx, my), (mx, s, e, my), (w, my, mx, n), (mx, my, e, n)):
            out += geosearch(*box, depth + 1)
        return out
    return res


HEAD_RE = re.compile(r"heading:\s*(-?[\d.]+)", re.I)
LOC_RE = re.compile(r"\{\{\s*(Location|Camera location|Object location)(?: dec)?\s*\|([^}]*)\}\}", re.I)


def main():
    hits = geosearch(W, S, E, N)
    by_id = {}
    for h in hits:
        by_id.setdefault(h["pageid"], h)
    print(f"geosearch: {len(hits)} isabet, {len(by_id)} benzersiz dosya", flush=True)
    ids = list(by_id)
    path = os.path.join(OUT, "commons_besiktas.jsonl")
    done = set()
    if os.path.exists(path):
        done = {json.loads(l)["pageid"] for l in open(path)}
    f = open(path, "a")
    todo = [i for i in ids if i not in done]
    for k in range(0, len(todo), 50):
        chunk = todo[k:k + 50]
        j = call({"action": "query", "pageids": "|".join(map(str, chunk)),
                  "prop": "imageinfo|revisions|coordinates|categories",
                  "iiprop": "url|size|mime|timestamp|extmetadata",
                  "iiurlwidth": "1600", "iiextmetadatafilter":
                  "DateTimeOriginal|Artist|LicenseShortName|ImageDescription|GPSLatitude|GPSLongitude",
                  "rvprop": "content", "rvslots": "main", "coprimary": "all", "coprop": "type|name|dim",
                  "colimit": "max", "cllimit": "max", "clshow": "!hidden"})
        for p in j.get("query", {}).get("pages", []):
            ii = (p.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            txt = ""
            if p.get("revisions"):
                txt = p["revisions"][0].get("slots", {}).get("main", {}).get("content", "")
            heading = None
            for m in LOC_RE.finditer(txt):
                hm = HEAD_RE.search(m.group(2))
                if hm:
                    heading = float(hm.group(1)); break
            g = by_id[p["pageid"]]
            rec = {
                "pageid": p["pageid"], "title": p.get("title"),
                "lat": g["lat"], "lon": g["lon"], "primary": "primary" in g,
                "coords": p.get("coordinates", []), "heading": heading,
                "mime": ii.get("mime"), "w": ii.get("width"), "h": ii.get("height"),
                "url": ii.get("url"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                "uploaded": ii.get("timestamp"),
                "taken": (em.get("DateTimeOriginal") or {}).get("value"),
                "author": re.sub("<[^>]+>", "", (em.get("Artist") or {}).get("value", ""))[:200],
                "license": (em.get("LicenseShortName") or {}).get("value"),
                "description": re.sub("<[^>]+>", "", (em.get("ImageDescription") or {}).get("value", ""))[:500],
                "categories": [c["title"][9:] for c in p.get("categories", [])],
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()
        print(f"  {min(k + 50, len(todo))}/{len(todo)}", flush=True)
    f.close()


if __name__ == "__main__":
    main()
