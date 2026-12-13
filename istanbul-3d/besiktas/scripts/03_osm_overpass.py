"""OSM (Overpass) ile Beşiktaş ilçesindeki tüm bina, işletme, cadde, ağaç, sokak donatısı verisini çeker.
Çıktı: data/osm/besiktas_osm.json (Overpass JSON, geometri dahil)
"""
import json, os, requests, sys
URL = os.environ.get("OVERPASS", "https://overpass.kumi.systems/api/interpreter")
Q = """
[out:json][timeout:900][maxsize:1073741824];
(
  nwr["building"](41.032,28.985,41.112,29.062);
  nwr["building:part"](41.032,28.985,41.112,29.062);
  nwr["amenity"](41.032,28.985,41.112,29.062);
  nwr["shop"](41.032,28.985,41.112,29.062);
  nwr["tourism"](41.032,28.985,41.112,29.062);
  nwr["leisure"](41.032,28.985,41.112,29.062);
  nwr["historic"](41.032,28.985,41.112,29.062);
  nwr["office"](41.032,28.985,41.112,29.062);
  nwr["craft"](41.032,28.985,41.112,29.062);
  way["highway"](41.032,28.985,41.112,29.062);
  nwr["natural"](41.032,28.985,41.112,29.062);
  nwr["landuse"](41.032,28.985,41.112,29.062);
  nwr["man_made"](41.032,28.985,41.112,29.062);
  nwr["railway"](41.032,28.985,41.112,29.062);
  nwr["public_transport"](41.032,28.985,41.112,29.062);
  node["street_lamp"](41.032,28.985,41.112,29.062);
  node["highway"~"street_lamp|crossing|traffic_signals|bus_stop"](41.032,28.985,41.112,29.062);
  nwr["barrier"](41.032,28.985,41.112,29.062);
);
out body geom meta;
"""
out = os.path.join(os.path.dirname(__file__), "..", "data", "osm")
os.makedirs(out, exist_ok=True)
import time
for attempt in range(15):
    try:
        r = requests.post(URL, data={"data": Q}, timeout=1000,
                          headers={"User-Agent": "Besiktas3DReferenceCatalog/0.1"})
        j = r.json(); break
    except Exception as e:
        print("deneme", attempt, r.status_code if 'r' in dir() else '', str(e)[:80], flush=True)
        time.sleep(20)
else:
    sys.exit("Overpass başarısız")
json.dump(j, open(os.path.join(out, "besiktas_osm.json"), "w"), ensure_ascii=False)
print(len(j["elements"]), "öğe")
