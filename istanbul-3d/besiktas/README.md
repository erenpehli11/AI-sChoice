# Beşiktaş 3B referans veri seti

Amaç: Beşiktaş ilçesini (23 mahalle) açık dünya oyunu için **birebir** modellemek. Her binanın
konumu, tabanı, kat sayısı, yüksekliği, cephe rengi, çatısı ve zemin kattaki işletmesi bilinecek.
İşletme adları oyunda değiştirilecek, türleri aynı kalacak.

## Klasörler

| Yol | İçerik |
|---|---|
| `scripts/01_overture_extract.py` | Overture Maps (2026-11-18) ham verisini Beşiktaş kutusu için çeker |
| `scripts/02_commons_catalog.py` | Wikimedia Commons'taki konum etiketli tüm fotoğrafları kataloglar (konum, yön, tarih, lisans) |
| `scripts/03_osm_overpass.py` | OSM: bina, işletme, yol, ağaç, sokak donatısı (Overpass) |
| `scripts/04_kartaview_catalog.py` | KartaView sokak fotoğrafı meta verisi |
| `scripts/05_wikidata_landmarks.py` | Wikidata simge yapılar (kat, yükseklik, yapım yılı, mimar, fotoğraf) |
| `scripts/06_build_inventory.py` | Hepsini bina bazında birleştirir |
| `data/overture/` | Ham Overture parquet dosyaları (bina, mekân, yol, arazi kullanımı, su, sınırlar) |
| `data/inventory/buildings.geojson` | **Ana ürün:** 13.256 bina, her biri tüm bağlı bilgilerle |
| `data/inventory/buildings.csv` | Aynısı, geometrisiz tablo |
| `data/inventory/places.csv` | İlçedeki 12.798 işletme/mekân ve bağlı olduğu bina |
| `data/inventory/summary_mahalle.csv` | Mahalle özetleri |
| `data/wikidata/`, `data/kartaview/`, `data/commons/`, `data/osm/besiktas_osm.json.gz` | Kaynak katalogları |
| `scripts/07_ibb_mesh_measure.py` | İBB 3B mesh indirildiğinde her bina için yükseklik, kat tahmini, cephe/zemin kat/çatı rengi ölçer |
| `docs/KAYNAKLAR.md` | Tüm kaynaklar, erişim durumu, lisanslar, sonraki adımlar |

## Bina kaydı alanları (`buildings.geojson` → properties)

- `bid`: Overture bina kimliği (kalıcı GERS id). `source` / `source_id`: OpenStreetMap way id ya da Microsoft ML
- `mahalle`, `lat`/`lon` (bina içi nokta), `footprint_m2`, `perimeter_m`
- `name`, `class`, `subtype`: varsa bina adı ve türü
- `height_m`, `floors`, `facade_color`, `roof_*`: açık veriden gelen değerler (çoğu boş)
- `street_nearest`: en yakın adlı cadde/sokak. `address_guess`: içindeki işletmelerin adresinden tahmin
- `places[]`: binadaki ya da cephesindeki işletmeler (ad, kategori, güven, adres)
- `wikidata[]`: binada yer alan Wikidata öğeleri (simge yapılar)
- `verify_*`: **doğrulama alanları.** Fotoğraf ve İBB 3B modeline bakılarak doldurulur: kat, yükseklik,
  cephe rengi (hex + tarif), çatı, zemin kat kullanımı, kanıt kaynakları, tarih. `status`: unverified/verified.

## Yeniden üretme

```bash
pip install pyarrow shapely pyproj requests
AWS_CA_BUNDLE=/root/.ccr/ca-bundle.crt python3 scripts/01_overture_extract.py
python3 scripts/05_wikidata_landmarks.py
python3 scripts/06_build_inventory.py
python3 scripts/02_commons_catalog.py   # yavaş (hız sınırı)
```

Lisanslar: Overture binaları ODbL (OSM içerir), mekânlar CDLA-Permissive-2.0; Wikidata CC0;
Commons fotoğrafları her dosyada ayrı (katalogda `license` alanı); KartaView CC BY-SA 4.0.
