# Beşiktaş — veri kaynakları, erişim durumu ve plan

Tarih: 13 Aralık 2026. Hedef: Beşiktaş'taki her binanın kat sayısı, yüksekliği, cephe rengi, çatısı ve
zemin kat kullanımı **birebir** doğru olsun.

## 1. Durum özeti

| Kaynak | Ne veriyor | Durum | Elimizde |
|---|---|---|---|
| **Overture Maps** 2026-11-18 | Bina tabanları (OSM + Microsoft), mekânlar (Meta/Microsoft), yollar, arazi kullanımı, su, mahalle sınırları | ✅ Çekildi | 13.256 bina, 12.798 mekân, 23 mahalle |
| **Wikidata** | Simge yapılar: tür, kat, yükseklik, yapım yılı, mimar, tescil, fotoğraf | ✅ Çekildi | 1.737 öğe, 669'u fotoğraflı |
| **KartaView** | Sokak seviyesi fotoğraf (konum, yön, tarih) | ✅ Meta veri çekildi | Sadece 158 fotoğraf (çoğu 2017). Zayıf kaynak |
| **Wikimedia Commons** | Konum etiketli fotoğraflar (binlerce) | ⏳ Yavaş ilerliyor | Sunucu bu bulut IP'sine hız sınırı uyguluyor (her istekte ~50 sn bekletiyor) |
| **OpenStreetMap (Overpass)** | Bina etiketleri, ağaç, bank, durak, merdiven, yaya yolu, mağaza etiketleri | ✅ Çekildi (Haziran 2026 kopyası) | 63.086 öğe (`data/osm/besiktas_osm.json.gz`): 664 ağaç, 765 durak, 765 merdiven, 192 bank, 438 restoran, 416 kafe |
| **İBB 3B İstanbul** (3bistanbul.ibb.gov.tr) | Uçaktan fotogrametrik, **dokulu** 3B mesh (I3S IntegratedMesh, JPEG doku), tüm şehir. Gerçek yükseklik + gerçek cephe rengi | ❌ Bu makineden erişilemiyor | Sunucu yurt dışı bağlantıyı kesiyor (büyük ihtimalle Türkiye dışı IP engeli) |
| **İBB LOD2 CityGML** | ~1,4 milyon bina, çatı biçimiyle 3B model | ❌ Ücretli ürün / başvuru | İBB Harita Müdürlüğü fiyat listesinde |
| **İBB Açık Veri** (data.ibb.gov.tr) | Mahalle bazlı bina sayıları, kat grupları (2017) | ❌ Bağlantı kesiliyor | Aynı engel |
| **Mapillary** | En büyük açık sokak fotoğrafı arşivi | ❌ Anahtar gerekiyor | Ücretsiz geliştirici anahtarı + görsel sunucusuna izin gerekli |
| Google Street View / 3D Tiles | Sokak görüntüsü, 3B şehir | ⛔ Kullanılmayacak | Kullanım koşulları veri çıkarmayı ve oyunda kullanmayı yasaklıyor |
| Yandex Panorama | İstanbul sokak panoramaları | ⛔ Sadece göz referansı | Kullanım koşulları toplu indirmeye izin vermiyor |

## 2. Kritik bulgu: açık veride kat ve renk neredeyse yok

Beşiktaş'taki 13.256 binanın:
- yalnızca **%1,4**'ünde kat sayısı, **%0,3**'ünde yükseklik var,
- cephe rengi sadece **3** binada var.
- OSM'nin kendisinde de durum aynı: kutu içindeki 38.918 OSM binasının %2,6'sında kat, %0,1'inde renk var.

Bu yüzden "her bina birebir" hedefi için kat ve renk bilgisini **görsel kaynaktan** çıkarmak zorundayız.
En verimli iki kaynak:

1. **İBB 3B İstanbul mesh:** Her binanın gerçek yüksekliği (mesh'ten ölçülür → kat sayısı) ve cephe
   rengi (dokudan örneklenir) tek seferde, tüm ilçe için çıkar. Bunu bina tabanlarıyla otomatik
   eşleştirebiliriz. **Lisans:** Model İBB'ye ait; ticari oyunda doğrudan mesh'i kullanmak yerine
   **ölçü ve renk referansı** olarak kullanacağız. Oyundaki modeller kendi ürettiğimiz modeller olacak.
2. **Sokak fotoğrafları (Mapillary + Commons):** Zemin kat dükkânları, tabela türü, tente, kepenk, balkon,
   pencere tipi gibi göz hizası detaylar için.

## 3. İBB 3B İstanbul teknik notları

Açık kaynak indirici: `github.com/omerfarukaydin61/3bistanbul` (`downloader/download_3d.py`).
- Anahtar: `GET https://3bistanbul-api.ibb.gov.tr/api/Sceneserver/layers` → `cbs3bKey.value` (süreli token)
- Katmanlar: `https://cbsapi.ibb.gov.tr/GW/<katman>/SceneServer/layers/0/...` (`Authorization: Bearer <token>`)
- Geometri Draco sıkıştırmalı (`geometries/1`), doku JPEG (`textures/0`)
- Şehir 107 bloğa bölünmüş, blok başına ~30 GB, tümü ~3,3 TB.
- **Beşiktaş blokları** (repodaki `viewer/block_extents.json` ile bina noktaları kesiştirildi):

  | Blok | İçine düşen Beşiktaş binası | Not |
  |---|---|---|
  | `Blok_60` | 12.638 / 13.256 (%95) | Asıl blok, ilçenin %97'si |
  | `Blok_57` | 658 | Batı kenarı (x < 29.000): Dolmabahçe, Vişnezade |
  | `Yama_55_56_60` | 652 | Batı kenarı yaması (Blok_57 ile örtüşüyor) |

  Komut: `python downloader/download_3d.py --blocks 60 57 Yama_55_56_60` (~90 GB).
- Aynı anda tek indirme (her çalıştırma yeni token alıp öncekini geçersiz kılıyor).

**Nasıl açılır:** Türkiye'deki bir bağlantıdan çalıştırmak gerekiyor:
- (a) Senin PC'n: indiriciyi Beşiktaş blokları için çalıştırır, sonra ölçüm betiğimiz (yükseklik + renk
  çıkarımı) orada çalışır ve sadece sonuç tablosu (birkaç MB) repoya gelir.
- (b) Türkiye'de konumlu bir bulut sunucu (ör. aylık kiralık VPS) aynı işi yapar.

## 4. Mapillary için gerekenler

1. mapillary.com'da hesap → Dashboard → Developers → uygulama oluştur → **Client Token** (`MLY|...`).
2. Token'ı oturum ortamına ağ sırrı olarak eklemek (sohbete yapıştırılmaz).
3. Görseller `scontent-*.fbcdn.net` adreslerinden geliyor. Bu joker karakterli bir adres; ortam
   ayarlarından (Settings → ortam → ağ) eklenmesi gerekir.

## 5. Doğrulama protokolü (her bina için)

| Alan | Birincil kaynak | İkincil kaynak |
|---|---|---|
| `verify_height_m` | İBB mesh: taban poligonu içindeki en yüksek ve zemin noktası farkı | Wikidata / sokak fotoğrafı |
| `verify_floors` | Sokak fotoğrafında pencere sırası sayımı | Yükseklik ÷ ~3,0 m (konut), ÷ ~3,8 m (ofis) |
| `verify_facade_hex` | İBB mesh dokusundan cephe ortalama rengi (gölge düzeltmeli) | Sokak fotoğrafı |
| `verify_ground_floor` | Mekân verisi (Overture) + sokak fotoğrafı | OSM `shop`/`amenity` |
| `verify_roof` | İBB mesh (üstten) | Uydu |

Her doldurulan alan için `verify_sources` içine kanıt (fotoğraf URL'si / mesh blok adı) ve
`verify_date` yazılır. Kanıt yoksa alan boş kalır. **Tahmin, doğrulanmış veri gibi yazılmaz.**

## 6. Öncelik sırası (pilot → ilçe)

1. **Pilot:** Beşiktaş Çarşı (Sinanpaşa + Cihannüma + Türkali, ~940 bina, ~1.700 işletme). Oyun
   başlangıç bölgesi için ideal: iskele, balık pazarı, Kartal heykeli, dar sokaklar, kedi yoğunluğu.
2. Sahil hattı: Dolmabahçe → Çırağan → Ortaköy → Kuruçeşme → Arnavutköy → Bebek (yalılar, simge yapılar).
3. Yamaç konut dokusu: Yıldız, Vişnezade, Abbasağa, Mecidiye.
4. Plaza bölgesi: Levent, Gayrettepe, Esentepe sınırı, Etiler, Akat, Ulus, Konaklar.

## 7. Oyun üretim hattına bağlantı

`buildings.geojson` doğrudan Blender Python (bpy) üreticisine girer: taban → (doğrulanmış) kat × kat
yüksekliği → cephe rengi → pencere düzeni → zemin kat dükkânı (işletme türüne göre, adı değiştirilmiş
tabelayla) → çatı. Çıktı, motor için LOD'lu ve bölge bölge (karo) GLB/FBX olur.
