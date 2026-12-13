"""İBB 3B İstanbul (I3S IntegratedMesh) indirmesinden bina bazlı ölçüm çıkarır.

Ön koşul: omerfarukaydin61/3bistanbul indiricisiyle Beşiktaş blokları indirilmiş olmalı
(Türkiye içi bağlantı gerekir):  python downloader/download_3d.py --blocks 60 57 Yama_55_56_60

Her bina için çıktı (data/inventory/ibb_measure.csv):
  ground_z, roof_z (p98), eave_z (p85), height_m, floors_est (sadece tahmin, verify değil),
  facade_hex (gövde cephe rengi, medyan), groundfloor_hex (zemin kat bandı), roof_hex, n_samples

Kullanım:
  python3 07_ibb_mesh_measure.py --data /yol/3bistanbul/data --layers server-Blok_60 server-Blok_57 \
      [--flip-v] [--limit-nodes 20 --debug]
İlk çalıştırmada --limit-nodes 20 --debug ile koordinat dönüşümünü ve doku yönünü kontrol edin:
  betik, düğüm sınırlarının bina tabanlarıyla örtüşüp örtüşmediğini yazar ve örnek dokudan
  çatı/cephe yamaları kaydeder (debug_samples/). Renkler tersse --flip-v ekleyin.
Not: Bu betik gerçek veriyle henüz denenmedi (veri Türkiye dışından indirilemiyor).
"""
import argparse, csv, glob, io, json, os, sys
from collections import defaultdict
import numpy as np
import DracoPy
from PIL import Image
from pyproj import Transformer
import shapely
from shapely import STRtree
from shapely.geometry import shape

BASE = os.path.join(os.path.dirname(__file__), "..")
ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True, help="indiricinin DATA_DIR klasörü")
ap.add_argument("--layers", nargs="+", default=["server-Blok_60", "server-Blok_57", "server-Yama_55_56_60"])
ap.add_argument("--buildings", default=os.path.join(BASE, "data/inventory/buildings.geojson"))
ap.add_argument("--out", default=os.path.join(BASE, "data/inventory/ibb_measure.csv"))
ap.add_argument("--flip-v", action="store_true", help="doku V eksenini ters çevir")
ap.add_argument("--limit-nodes", type=int, default=0)
ap.add_argument("--debug", action="store_true")
ap.add_argument("--floor-h", type=float, default=3.0, help="kat yüksekliği varsayımı (floors_est için)")
A = ap.parse_args()

to_m = Transformer.from_crs(4326, 32635, always_xy=True)

# --- Binalar (UTM metre) ------------------------------------------------------
feats = json.load(open(A.buildings))["features"]
bids = [f["properties"]["bid"] for f in feats]
foot = [shapely.transform(shape(f["geometry"]), lambda c: np.column_stack(to_m.transform(c[:, 0], c[:, 1])))
        for f in feats]
foot_in = [g.buffer(-0.6) if g.area > 20 else g for g in foot]        # çatı örneklemesi: içe 0,6 m
band = [g.buffer(1.2).difference(g.buffer(-1.2)) for g in foot]       # cephe bandı: kenar ±1,2 m
ring = [g.buffer(5).difference(g.buffer(1.5)) for g in foot]          # zemin: binanın 1,5–5 m dışı
T_in, T_band, T_ring = STRtree(foot_in), STRtree(band), STRtree(ring)
allb = shapely.union_all([g.buffer(1.5) for g in foot])

# Örnek havuzları (bellek için üst sınırlı)
CAP = 4000
roof_z = defaultdict(list); ground_z = defaultdict(list)
fac = defaultdict(list)   # (z, r, g, b)
roof_rgb = defaultdict(list)


def push(d, k, v):
    if len(d[k]) < CAP:
        d[k].append(v)
    else:  # rezervuar örnekleme
        j = np.random.randint(0, CAP * 4)
        if j < CAP:
            d[k][j] = v


def sample_tex(img, uv):
    w, h = img.size
    u = np.clip(uv[:, 0] % 1.0, 0, 0.9999)
    v = np.clip(uv[:, 1] % 1.0, 0, 0.9999)
    if A.flip_v:
        v = 1 - v
    arr = np.asarray(img)
    return arr[(v * h).astype(int), (u * w).astype(int), :3]


def node_vertices(layer_info, node, gpath):
    m = DracoPy.decode(open(gpath, "rb").read())
    pts = np.asarray(m.points, dtype=np.float64)
    c = node["obb"]["center"]
    wkid = (layer_info.get("spatialReference") or {}).get("wkid") or 4326
    if wkid in (4326, 4490) or (layer_info.get("spatialReference") or {}).get("latestWkid") == 4326:
        lon = c[0] + pts[:, 0]; lat = c[1] + pts[:, 1]; z = c[2] + pts[:, 2]
        x, y = to_m.transform(lon, lat)
    else:  # projeksiyonlu: metre ofset
        tr = Transformer.from_crs(wkid, 32635, always_xy=True)
        x, y = tr.transform(c[0] + pts[:, 0], c[1] + pts[:, 1]); z = c[2] + pts[:, 2]
    return np.column_stack([x, y, z]), np.asarray(m.faces), (np.asarray(m.tex_coord) if m.tex_coord is not None else None)


n_done = 0
for layer in A.layers:
    L = os.path.join(A.data, layer)
    info = json.load(open(os.path.join(L, "layers", "0.json")))
    print(layer, "CRS:", info.get("spatialReference"), flush=True)
    nodes = []
    for p in sorted(glob.glob(os.path.join(L, "layers", "0", "nodepages", "*.json")),
                    key=lambda s: int(os.path.basename(s).split(".")[0])):
        nodes += json.load(open(p))["nodes"]
    leaves = [n for n in nodes if not n.get("children") and n.get("mesh")]
    print(f"  {len(nodes)} düğüm, {len(leaves)} yaprak", flush=True)
    for node in leaves:
        res = node["mesh"]["geometry"]["resource"]
        gpath = os.path.join(L, "layers", "0", "nodes", str(res), "geometries", "1")
        tpath = os.path.join(L, "layers", "0", "nodes", str(node["mesh"].get("material", {}).get("resource", res)),
                             "textures", "0")
        if not os.path.exists(gpath):
            continue
        V, F, UV = node_vertices(info, node, gpath)
        # bu düğüm binalarımızla örtüşüyor mu?
        hull = shapely.multipoints(V[::50, :2]).envelope
        if not hull.intersects(allb):
            continue
        img = Image.open(tpath).convert("RGB") if (UV is not None and os.path.exists(tpath)) else None
        P = shapely.points(V[:, 0], V[:, 1])
        # çatı yüksekliği: içteki tüm köşeler
        pi, bi = T_in.query(P, predicate="within")
        for p_, b_ in zip(pi[::3], bi[::3]):
            push(roof_z, b_, V[p_, 2])
        # zemin: dış halka
        pi, bi = T_ring.query(P, predicate="within")
        for p_, b_ in zip(pi[::3], bi[::3]):
            push(ground_z, b_, V[p_, 2])
        if img is not None:
            tri = V[F]; e1 = tri[:, 1] - tri[:, 0]; e2 = tri[:, 2] - tri[:, 0]
            nrm = np.cross(e1, e2); nn = np.linalg.norm(nrm, axis=1) + 1e-9; nz = np.abs(nrm[:, 2]) / nn
            cen = tri.mean(axis=1); uvc = UV[F].mean(axis=1)
            Cp = shapely.points(cen[:, 0], cen[:, 1])
            vert = np.where(nz < 0.35)[0]                      # dik yüzler → cephe
            if len(vert):
                pi, bi = T_band.query(Cp[vert], predicate="within")
                if len(pi):
                    rgb = sample_tex(img, uvc[vert[pi]])
                    for k in range(len(pi)):
                        push(fac, bi[k], (cen[vert[pi[k]], 2], *rgb[k]))
            flat = np.where(nz > 0.75)[0]                      # yatay yüzler → çatı
            if len(flat):
                pi, bi = T_in.query(Cp[flat], predicate="within")
                if len(pi):
                    rgb = sample_tex(img, uvc[flat[pi]])
                    for k in range(len(pi)):
                        push(roof_rgb, bi[k], tuple(rgb[k]))
        n_done += 1
        if A.debug and n_done <= 3:
            print(f"  [debug] düğüm {res}: {len(V)} köşe, x {V[:,0].min():.0f}-{V[:,0].max():.0f}, "
                  f"z {V[:,2].min():.1f}-{V[:,2].max():.1f}, doku {img.size if img else None}", flush=True)
        if n_done % 25 == 0:
            print(f"  {n_done} yaprak işlendi; çatı örnekli bina: {len(roof_z)}", flush=True)
        if A.limit_nodes and n_done >= A.limit_nodes:
            break


def hexc(a):
    return "#%02x%02x%02x" % tuple(int(round(x)) for x in a)


rows = []
for i, bid in enumerate(bids):
    if i not in roof_z:
        continue
    rz = np.array(roof_z[i]); gz = np.array(ground_z.get(i, []))
    ground = float(np.percentile(gz, 10)) if len(gz) >= 10 else None
    roof = float(np.percentile(rz, 98)); eave = float(np.percentile(rz, 85))
    h = round(eave - ground, 1) if ground is not None else None
    row = {"bid": bid, "ground_z": ground and round(ground, 2), "roof_z": round(roof, 2), "eave_z": round(eave, 2),
           "height_m": h, "floors_est": (max(1, int(round(h / A.floor_h))) if h and h > 1.5 else None),
           "n_roof": len(rz), "n_ground": len(gz)}
    fa = np.array(fac.get(i, []), dtype=float)
    if len(fa) >= 20 and ground is not None:
        body = fa[(fa[:, 0] > ground + 4.5) & (fa[:, 0] < eave - 0.5)]
        gf = fa[(fa[:, 0] > ground + 0.3) & (fa[:, 0] < ground + 4.0)]
        row["facade_hex"] = hexc(np.median(body[:, 1:], axis=0)) if len(body) >= 10 else None
        row["groundfloor_hex"] = hexc(np.median(gf[:, 1:], axis=0)) if len(gf) >= 10 else None
        row["n_facade"] = len(fa)
    rr = np.array(roof_rgb.get(i, []), dtype=float)
    row["roof_hex"] = hexc(np.median(rr, axis=0)) if len(rr) >= 10 else None
    rows.append(row)

keys = ["bid", "ground_z", "roof_z", "eave_z", "height_m", "floors_est", "facade_hex", "groundfloor_hex",
        "roof_hex", "n_roof", "n_ground", "n_facade"]
with open(A.out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k) for k in keys})
print(f"bitti: {len(rows)} bina ölçüldü → {A.out}")
