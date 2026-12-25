# Ada Harekâtı

    npm install
    npm run dev      # geliştirme
    npm run build    # dist/ klasörüne çıktı

| Dosya | İş |
| --- | --- |
| `src/main.js` | Oyun döngüsü, oyuncu hareketi, dalga akışı |
| `src/game.js` | Bölümler, ateş etme, hasar, menü |
| `src/gun.js`, `src/recoil.js` | Silah modeli, duruşlar, şarjör, geri tepme ve saçılma |
| `src/enemies.js` | Düşman türleri, hareket, ateş, isabet tepkisi, ölüm |
| `src/tactics.js` | Düşman taktiği: siper seçme, saklanma, seri atış, yer değiştirme, bombadan kaçma (ada ve hikâye ortak) |
| `src/bvh.js` | Hızlı görüş ışını |
| `src/grenade.js` | El bombası: atış, sekme, fitil (`G` tuşu, dokunmatikte BOMBA) |
| `src/tubes.js` | Patlayan gaz tüpleri: yerleşim, hasar, zincirleme |
| `src/character.js` | İskeletli asker: hareket klipleri, silah tutuşu, yaralar, miğfer, fizikle düşüş |
| `src/assets.js` | Model, doku ve hareketlerin yüklenmesi |
| `src/effects.js`, `src/audio.js`, `src/hud.js` | Parçacık ve izler, sesler, göstergeler |
| `src/scene.js` | Çizici, ışık, gökyüzü, bulut gölgesi, otomatik kalite |
| `src/post.js` | Ortam gölgesi, güneş huzmesi, bloom, AgX renk eğrisi |
| `src/island.js`, `src/foliage.js`, `src/sea.js` | Arazi ve nesneler, bitkiler ve rüzgâr, deniz |
| `src/story.js` | Hikâye bölümü: mekân seçimi, yükleme, yağış, ilerleme, bitiş |
| `src/squad.js` | Hikâye düşmanları: sayı, gruplar, doğma, yol bulma, kalınan yer |
| `src/places.js`, `src/yer/*.js` | On mekân: ışık, bölgeler ve yerleşim (mekân başına bir dosya) |
| `src/world.js`, `src/path.js` | Çizgisel mekân motoru: yol eğrisi, koridor, arazi, engeller, lambalar |
| `src/kit.js`, `src/yan.js` | Yapı parçaları ve siperler (`K.siperler`, `K.torba`, `K.bina`…); yolun yan kesitleri |
| `src/lod.js` | Uzaktaki nesnelerin sade kopyaları |
| `src/input.js` | Klavye-fare, dokunmatik ve iPad klavye + trackpad (kilitsiz imleçle bakış) |
| `src/state.js`, `src/utils.js` | Ortak durum ve yardımcılar |

Modeller `*.gltf.json` uzantılı: standart glTF, ikili kısmı JSON içinde. Böylece `.glb` sunmayan yerlerde de açılıyor.

Zorluk ayarı: `src/state.js` içindeki `EASE` (`aim`: düşman isabeti, `damage`: oyuncunun aldığı hasar; 1 = en zor).

Düşman davranışı: `src/tactics.js` içindeki `ROLE` (`lo`-`hi`: korumak istediği uzaklık, `burst`: bir seride atış, `hide`: saklanma süresi, `peeks`: aynı siperden kaç kez çıktığı, `flank`: yandan sarkma isteği).

Bomba sayısı: `src/state.js` içindeki `NADES` (`start`: bölüm başı, `wave`: dalga ödülü, `max`: en çok).

Menü: yapı `index.html`, görünüm `src/style.css`, içerik `src/game.js` (`showMenu`, `menuInfo`, kontrol listeleri). Kapak görselleri `public/assets/ui/kapak0-2.webp`, küçük ekran için `-k` ekli olanlar.

## İçine girilen binalar

Her mekânın iki bina türü var (toplam 20 model), hepsi Blender ile kuruldu: `blender/yapi.py` (duvar, kapı, pencere, çatı, eşya araçları) ve `blender/binalar.py` (binalar). Yeniden üretmek için `pip install bpy`, sonra `python blender/binalar.py [mekân no]`; çıktı `public/assets/story/bn<no>.gltf.json`. `--blend` seçeneği Blender dosyasını da yazar.

Yerleşim, mekân dosyasındaki `bina: [['ad', s, yan, seçenek]]` listesidir. `World.room()` zemini düzler, kapı önünü boş tutar ve içini yürünür yapar; düşmanların yol ağı da binaları kapsar. Üst katlar yalnızca görünüştür.

## Blender ile yapılan modeller

Betikler `blender/` klasöründe, hepsi `pip install bpy` ister:

- `parcalar.py`: çit, tel, konteyner, sandık, pencere, kapı, direk, makine gibi 40 parça → `story/parca.gltf.json`. `src/kit.js` içindeki `parca()` bunları kullanır; çarpışma kutuları eskisi gibi kodda kalır, `ad_u` adlı parça uzaktan görünen sade hâldir.
- `palmiye.py`: dört palmiye → `models/palmiye.gltf.json`.
- `cam.py`: çam ve ladin → `story/cam1`, `story/cam2`.
- `gelistir.py`: hazır CC0 modelleri yüksek ayrıntılı kaynağından yeniden çıkarır, gölge, kir ve aşınmayı dokuya işler. `KAYNAK` (indirilen kaynaklar) ve `CIKTI` ortam değişkenlerini ister.
- `yuzeyler.py`: asker, tüfek, kol ve el bombası dokuları. `egrelti.py`: eğrelti. İkisi de `ASIL` (işlenmemiş dosyalar) ve `CIKTI` ister; oyundaki dosyalar zaten işlenmiştir, üstlerine yeniden çalıştırılmaz.

## Hikâye mekânları

Her mekân 1650 metrelik kıvrımlı bir koridor: yürüyerek (5,5 m/sn) yaklaşık 5 dakika. Konumlar `s` (başlangıçtan uzaklık) ve `l` (orta çizgiden sağa uzaklık) ile verilir. `W.path.at(s, l)` dünya konumunu, `W.floor(x, z)` basılan yüksekliği, `G.colliders` siperleri verir.

Düşman sayısı mekân başına sabittir (`total`: 56'dan 110'a). `plan()` bu sayıyı yol boyunca gruplara dağıtır; her grup oyuncu 46 metre yaklaşınca, yalnızca yürürken ve en az 8 metre yol aldıktan sonra gelir. Aynı anda en çok 10 (telefonda 6) düşman bulunur. Yaralanınca çevrede düşman yokken geçilen son noktaya dönülür: ölenler sayılmış kalır, kalanlar sıraya döner. Çıkış için hepsi temizlenmelidir.

Yeni mekân: `src/yer/` içine bir dosya ekle (`zones`: bölgeler, `build`: her bölgenin yerleşimi), `src/places.js` listesine yaz, `public/assets/ui/` içine `yer<sıra>.webp`, `-k.webp` (1200 px) ve `-m.webp` (480 px) koy.

Biten mekânlar tarayıcıda saklanır (`localStorage`, `adaHikaye`). Çömelme: `X`, dokunmatikte ÇÖMEL.
