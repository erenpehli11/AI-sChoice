"""Wikidata: Beşiktaş kutusu içindeki koordinatlı tüm öğeler (yapılar, anıtlar, mekânlar).
Çıktı: data/wikidata/besiktas_wikidata.json
"""
import json, os, requests
Q = """
SELECT ?item ?itemLabel ?itemLabelEn ?coord ?typeLabel ?image ?floors ?height ?inception ?architectLabel ?heritage ?commonsCat ?osmWay WHERE {
  SERVICE wikibase:box {
    ?item wdt:P625 ?coord .
    bd:serviceParam wikibase:cornerSouthWest "Point(28.985 41.032)"^^geo:wktLiteral .
    bd:serviceParam wikibase:cornerNorthEast "Point(29.062 41.112)"^^geo:wktLiteral .
  }
  OPTIONAL { ?item wdt:P31 ?type . }
  OPTIONAL { ?item wdt:P18 ?image . }
  OPTIONAL { ?item wdt:P1101 ?floors . }
  OPTIONAL { ?item wdt:P2048 ?height . }
  OPTIONAL { ?item wdt:P571 ?inception . }
  OPTIONAL { ?item wdt:P84 ?architect . }
  OPTIONAL { ?item wdt:P1435 ?heritage . }
  OPTIONAL { ?item wdt:P373 ?commonsCat . }
  OPTIONAL { ?item wdt:P10689 ?osmWay . }
  OPTIONAL { ?item rdfs:label ?itemLabelEn . FILTER(LANG(?itemLabelEn)="en") }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "tr,en". }
}
"""
r = requests.get("https://query.wikidata.org/sparql", params={"query": Q, "format": "json"},
                 headers={"User-Agent": "Besiktas3DReferenceCatalog/0.1 (research script)"}, timeout=300)
r.raise_for_status()
rows = r.json()["results"]["bindings"]
items = {}
for b in rows:
    g = lambda k: b[k]["value"] if k in b else None
    qid = g("item").rsplit("/", 1)[1]
    it = items.setdefault(qid, {"qid": qid, "label": g("itemLabel"), "label_en": g("itemLabelEn"), "coord": g("coord"),
                                "types": set(), "images": set(), "floors": g("floors"), "height_m": g("height"),
                                "inception": g("inception"), "architects": set(), "heritage": bool(g("heritage")),
                                "commons_category": g("commonsCat"), "osm_way": g("osmWay")})
    for k, f in (("typeLabel", "types"), ("image", "images"), ("architectLabel", "architects")):
        if g(k): it[f].add(g(k))
out = []
for it in items.values():
    for f in ("types", "images", "architects"): it[f] = sorted(it[f])
    out.append(it)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "data/wikidata/besiktas_wikidata.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "öğe;", sum(1 for i in out if i["images"]), "fotoğraflı;", sum(1 for i in out if i["floors"]), "kat bilgili;", sum(1 for i in out if i["height_m"]), "yükseklikli")
