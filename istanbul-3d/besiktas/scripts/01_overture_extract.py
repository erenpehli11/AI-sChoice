"""Overture Maps'ten Beşiktaş bölgesini çeker (anonim S3, pyarrow).
Çıktı: data/overture/<type>.parquet  (bbox ile kırpılmış ham Overture satırları)
Kullanım: AWS_CA_BUNDLE=/root/.ccr/ca-bundle.crt python3 01_overture_extract.py [type ...]
"""
import os, sys, time
import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.parquet as pq

RELEASE = "2026-11-18.0"
# Beşiktaş ilçesini çevreleyen kutu (biraz pay bırakıldı; sonra ilçe poligonuyla kırpılır)
W, S, E, N = 28.985, 41.032, 29.062, 41.112
TYPES = {
    "division_area": "divisions", "division": "divisions",
    "building": "buildings", "building_part": "buildings",
    "place": "places", "segment": "transportation",
    "address": "addresses", "land_use": "base", "infrastructure": "base", "land": "base", "water": "base",
}
proxy = os.environ.get("HTTPS_PROXY")
s3 = fs.S3FileSystem(anonymous=True, region="us-west-2", scheme="https",
                     **({"proxy_options": proxy} if proxy else {}))
out = os.path.join(os.path.dirname(__file__), "..", "data", "overture")
os.makedirs(out, exist_ok=True)
for t in (sys.argv[1:] or TYPES):
    t0 = time.time()
    path = f"overturemaps-us-west-2/release/{RELEASE}/theme={TYPES[t]}/type={t}"
    d = ds.dataset(path, filesystem=s3, format="parquet")
    f = ((ds.field("bbox", "xmax") >= W) & (ds.field("bbox", "xmin") <= E) &
         (ds.field("bbox", "ymax") >= S) & (ds.field("bbox", "ymin") <= N))
    tbl = d.to_table(filter=f)
    pq.write_table(tbl, os.path.join(out, f"{t}.parquet"), compression="zstd")
    print(f"{t}: {tbl.num_rows} satır, {time.time()-t0:.0f}s", flush=True)
