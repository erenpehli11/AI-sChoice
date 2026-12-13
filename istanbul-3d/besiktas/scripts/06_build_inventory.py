"""Beşiktaş bina envanteri: her binaya mahalle, cadde, adres, işletmeler, simge bilgisi bağlar.

Girdi : data/overture/*.parquet, data/wikidata/besiktas_wikidata.json
Çıktı : data/inventory/buildings.geojson   (WGS84, tüm alanlar)
        data/inventory/buildings.csv       (geometrisiz tablo)
        data/inventory/places.csv          (ilçedeki tüm mekânlar, bağlı oldukları bina ile)
        data/inventory/summary_mahalle.csv
Doğrulama alanları (verify_*) boş bırakılır; fotoğraf/İBB 3B analiziyle doldurulacak.
"""
import csv, json, os, re
from collections import Counter, defaultdict
import pyarrow.parquet as pq
from pyproj import Transformer
from shapely import wkb, STRtree
from shapely.geometry import Point, mapping
from shapely.ops import transform
from shapely.prepared import prep

BASE = os.path.join(os.path.dirname(__file__), "..")
OV = os.path.join(BASE, "data/overture")
OUT = os.path.join(BASE, "data/inventory")
os.makedirs(OUT, exist_ok=True)
to_m = Transformer.from_crs(4326, 32635, always_xy=True).transform  # UTM 35N (metre)


def read(t):
    return pq.read_table(os.path.join(OV, f"{t}.parquet")).to_pylist()


# --- İlçe ve mahalleler -------------------------------------------------------
da = read("division_area")
ilce = wkb.loads([r for r in da if r["subtype"] == "county" and r["names"]["primary"] == "Beşiktaş"][0]["geometry"])
ilceP = prep(ilce)
mah = []
for r in da:
    if r["subtype"] in ("neighborhood", "macrohood") and r["class"] == "land":
        g = wkb.loads(r["geometry"])
        if ilce.intersection(g).area > 0.6 * g.area:
            mah.append((r["names"]["primary"].replace(" Mahallesi", ""), prep(g), g))
print("mahalle:", len(mah), sorted(m[0] for m in mah))


def mahalle_of(pt):
    for name, pg, _ in mah:
        if pg.contains(pt):
            return name
    return None


# --- Binalar ------------------------------------------------------------------
B = []
for r in read("building"):
    g = wkb.loads(r["geometry"])
    rp = g.representative_point()
    if not ilceP.contains(rp) or r.get("is_underground"):
        continue
    src = (r["sources"] or [{}])[0]
    B.append({"r": r, "g": g, "gm": transform(to_m, g), "rp": rp, "src": src})
print("bina:", len(B))

# bina parçaları (building_part) — kule/çatı katı gibi alt kütleler
parts = defaultdict(list)
part_geoms = [(p, wkb.loads(p["geometry"])) for p in read("building_part")]

# --- Caddeler -----------------------------------------------------------------
segs = [(s["names"]["primary"], s["class"], transform(to_m, wkb.loads(s["geometry"])))
        for s in read("segment") if s["subtype"] == "road" and s["names"] and s["names"]["primary"]]
seg_tree = STRtree([s[2] for s in segs])

# --- Mekânlar -----------------------------------------------------------------
PL = []
for p in read("place"):
    g = wkb.loads(p["geometry"])
    if not ilceP.contains(g) or (p.get("confidence") or 0) < 0.4 or p.get("operating_status") == "permanently_closed":
        continue
    addr = (p.get("addresses") or [{}])[0] or {}
    PL.append({"id": p["id"], "name": p["names"]["primary"] if p["names"] else None,
               "basic": p.get("basic_category"), "cat": (p.get("taxonomy") or {}).get("primary"),
               "conf": round(p.get("confidence") or 0, 2), "addr": addr.get("freeform"),
               "web": (p.get("websites") or [None])[0], "lat": g.y, "lon": g.x, "gm": transform(to_m, g),
               "src": ",".join(sorted({s["dataset"] for s in p["sources"] or [] if s["dataset"] != "Overture"}))})
print("mekân:", len(PL))
b_tree = STRtree([b["gm"] for b in B])
for p in PL:
    idx = b_tree.query(p["gm"], predicate="intersects")
    if len(idx):
        p["bidx"], p["dist"] = int(idx[0]), 0.0
    else:
        near = b_tree.query_nearest(p["gm"], max_distance=12, return_distance=True)
        if len(near[0]):
            p["bidx"], p["dist"] = int(near[0][0]), round(float(near[1][0]), 1)
        else:
            p["bidx"], p["dist"] = None, None
by_b = defaultdict(list)
for p in PL:
    if p["bidx"] is not None:
        by_b[p["bidx"]].append(p)

# --- Wikidata -----------------------------------------------------------------
wd = json.load(open(os.path.join(BASE, "data/wikidata/besiktas_wikidata.json")))
wd_by_b = defaultdict(list)
for it in wd:
    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", it["coord"] or "")
    if not m:
        continue
    gm = transform(to_m, Point(float(m.group(1)), float(m.group(2))))
    idx = b_tree.query(gm, predicate="intersects")
    if len(idx):
        wd_by_b[int(idx[0])].append(it)

# --- Bina kayıtları -----------------------------------------------------------
NUM_RE = re.compile(r"^(.*?)(?:\s+No[:.]?)?\s*(\d+[A-Za-z]?(?:/\d+)?)\s*$")
feats, rows = [], []
for i, b in enumerate(B):
    r, g, gm = b["r"], b["g"], b["gm"]
    near = seg_tree.query_nearest(gm, max_distance=40, return_distance=True)
    street, sdist = (segs[int(near[0][0])][0], round(float(near[1][0]), 1)) if len(near[0]) else (None, None)
    pls = sorted(by_b.get(i, []), key=lambda p: -p["conf"])
    addrs = Counter(p["addr"] for p in pls if p["addr"])
    wds = wd_by_b.get(i, [])
    rec = {
        "bid": r["id"],
        "source": b["src"].get("dataset"),
        "source_id": b["src"].get("record_id"),
        "mahalle": mahalle_of(b["rp"]),
        "lat": round(b["rp"].y, 7), "lon": round(b["rp"].x, 7),
        "footprint_m2": round(gm.area, 1), "perimeter_m": round(gm.length, 1),
        "name": (r["names"] or {}).get("primary") if r["names"] else None,
        "class": r.get("class"), "subtype": r.get("subtype"),
        "height_m": r.get("height"), "floors": r.get("num_floors"),
        "floors_underground": r.get("num_floors_underground"),
        "facade_color": r.get("facade_color"), "facade_material": r.get("facade_material"),
        "roof_shape": r.get("roof_shape"), "roof_color": r.get("roof_color"), "roof_material": r.get("roof_material"),
        "has_parts": r.get("has_parts"),
        "street_nearest": street, "street_dist_m": sdist,
        "address_guess": addrs.most_common(1)[0][0] if addrs else None,
        "n_places": len(pls),
        "places": [{"name": p["name"], "cat": p["cat"], "basic": p["basic"], "conf": p["conf"],
                    "addr": p["addr"], "dist_m": p["dist"]} for p in pls[:40]],
        "wikidata": [{"qid": w["qid"], "label": w["label"], "types": w["types"][:4], "floors": w["floors"],
                      "height_m": w["height_m"], "inception": w["inception"], "image": (w["images"] or [None])[0]}
                     for w in wds],
        # doğrulama alanları (fotoğraf / İBB 3B ile doldurulacak)
        "verify_floors": None, "verify_height_m": None, "verify_facade_hex": None, "verify_facade_desc": None,
        "verify_roof": None, "verify_ground_floor": None, "verify_sources": [], "verify_date": None,
        "status": "unverified",
    }
    feats.append({"type": "Feature", "geometry": mapping(g), "properties": rec})
    flat = {k: v for k, v in rec.items() if k not in ("places", "wikidata", "verify_sources")}
    flat["place_names"] = " | ".join(f'{p["name"]} [{p["cat"]}]' for p in rec["places"][:12])
    flat["wikidata"] = " | ".join(f'{w["label"]} ({w["qid"]})' for w in rec["wikidata"])
    rows.append(flat)

json.dump({"type": "FeatureCollection", "name": "besiktas_buildings", "features": feats},
          open(os.path.join(OUT, "buildings.geojson"), "w"), ensure_ascii=False)
with open(os.path.join(OUT, "buildings.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
with open(os.path.join(OUT, "places.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["place_id", "name", "category", "basic_category", "confidence", "address", "website", "lat", "lon",
                "building_bid", "dist_to_building_m", "sources"])
    for p in PL:
        w.writerow([p["id"], p["name"], p["cat"], p["basic"], p["conf"], p["addr"], p["web"], round(p["lat"], 7),
                    round(p["lon"], 7), B[p["bidx"]]["r"]["id"] if p["bidx"] is not None else "", p["dist"], p["src"]])

# mahalle özeti
S = defaultdict(lambda: Counter())
for r in rows:
    s = S[r["mahalle"] or "?"]
    s["bina"] += 1; s["kat_bilgili"] += r["floors"] is not None; s["isletmeli_bina"] += r["n_places"] > 0
    s["isletme"] += r["n_places"]; s["taban_m2"] += r["footprint_m2"]
with open(os.path.join(OUT, "summary_mahalle.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["mahalle", "bina", "kat_bilgili", "isletmeli_bina", "isletme", "toplam_taban_m2"])
    for k in sorted(S):
        s = S[k]; w.writerow([k, s["bina"], s["kat_bilgili"], s["isletmeli_bina"], s["isletme"], round(s["taban_m2"])])
print("bitti:", len(rows), "bina;", sum(r["n_places"] > 0 for r in rows), "işletmeli bina")
