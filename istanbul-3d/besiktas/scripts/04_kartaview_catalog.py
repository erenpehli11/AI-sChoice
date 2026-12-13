"""KartaView (eski OpenStreetCam) sokak fotoğrafı kataloğu — Beşiktaş ilçe poligonu içi.
Izgara (~250 m) noktalarında radius sorgusu, sayfalı; foto id ile tekilleştirilir.
Çıktı: data/kartaview/kartaview_besiktas.jsonl  (koordinat, yön, çekim tarihi, sekans, görüntü URL'leri)
Not: Görüntü dosyaları storage*.openstreetcam.org / cdn.kartaview.org üzerinde; burada sadece meta veri.
"""
import json, math, os, time, requests
import pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import Point
from shapely.prepared import prep

BASE = os.path.join(os.path.dirname(__file__), "..")
da = pq.read_table(os.path.join(BASE, "data/overture/division_area.parquet")).to_pylist()
poly = wkb.loads([r for r in da if r["subtype"] == "county" and r["names"]["primary"] == "Beşiktaş"][0]["geometry"])
P = prep(poly.buffer(0.003))
minx, miny, maxx, maxy = poly.bounds
step_lat = 0.0040; step_lon = step_lat / math.cos(math.radians(41.07))
pts = []
y = miny
while y <= maxy:
    x = minx
    while x <= maxx:
        if P.contains(Point(x, y)): pts.append((y, x))
        x += step_lon
    y += step_lat
print(len(pts), "ızgara noktası", flush=True)
s = requests.Session(); s.headers["User-Agent"] = "Besiktas3DReferenceCatalog/0.1"
out = open(os.path.join(BASE, "data/kartaview/kartaview_besiktas.jsonl"), "w")
seen = set(); KEEP = ["id", "lat", "lng", "heading", "shotDate", "dateAdded", "sequenceId", "sequenceIndex",
                      "width", "height", "projection", "fieldOfView", "wayId", "fileurlProc", "fileurlLTh", "imageProcUrl", "qualityLevel"]
for i, (lat, lng) in enumerate(pts):
    page = 1
    while True:
        for a in range(5):
            try:
                r = s.get("https://api.kartaview.org/2.0/photo/", params={"lat": lat, "lng": lng, "radius": 320,
                          "itemsPerPage": 150, "page": page}, timeout=60)
                j = r.json(); break
            except Exception:
                time.sleep(3 * (a + 1))
        else:
            break
        data = (j.get("result") or {}).get("data") or []
        for d in data:
            if d["id"] in seen: continue
            seen.add(d["id"])
            out.write(json.dumps({k: d.get(k) for k in KEEP}) + "\n")
        if not (j.get("result") or {}).get("hasMoreData"): break
        page += 1
        time.sleep(0.2)
    if i % 20 == 0: print(i, len(seen), flush=True); out.flush()
    time.sleep(0.2)
out.close(); print("toplam", len(seen))
