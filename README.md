# Ada Harekâtı

    npm install
    npm run dev      # geliştirme
    npm run build    # dist/ klasörüne çıktı

| Dosya | İş |
| --- | --- |
| `src/main.js` | Oyun döngüsü, oyuncu hareketi, dalga akışı |
| `src/game.js` | Bölümler, ateş etme, hasar, menü |
| `src/gun.js`, `src/recoil.js` | Oyuncunun silahları (adalarda AKM ve pompalı; hikâyede Thompson, Sten, PPŞ, M1897, Lee-Enfield, Mosin): duruşlar, şarjör, tarak, sürgü ve fişek doldurma, silah değiştirme (`V`, dokunmatikte SİLAH), geri tepme ve saçılma. Silah değerleri: `src/state.js` içindeki `GUNS` |
| `src/donem.js` | Dönem: hangi mekânda hangi ordular, üniformalar ve silahlar var. Adalarda çağdaş askerler, hikâyede İkinci Dünya Savaşı orduları |
| `src/menufx.js` | Ana menünün hareketli katmanı: korlar, duman, uzak patlamalar |
| `ses/` | Ses kayıtları; `node ses/paketle.mjs` hepsini `public/assets/sfx/sesler.json` içinde toplar |
| `src/enemies.js` | Düşman türleri, hareket, ateş, isabet tepkisi, ölüm |
| `src/tactics.js` | Düşman taktiği: siper seçme, saklanma, seri atış, yer değiştirme, bombadan kaçma (ada ve hikâye ortak) |
| `src/bvh.js` | Hızlı ışın: görüş (`blocked`) ve ilk çarpma (`cast`); ağaçlar yüklemede kurulur (`prime`) |
| `src/gorus.js` | Kadraj ve ufuk sınaması: ekranda görünmeyen örnekler çizilmez |
| `src/golge.js` | Güneş gölgesi: durağan gölgeler saklanır, her karede yalnızca hareketliler eklenir. Oyuncu ilerleyince ya da dönünce saklanan gölge kaydırılır, yalnızca yeni açılan şerit çizilir |
| `src/doku.js` | Dokuları ekran kartında sıkıştırır (renk ASTC 4×4, 4K yüzey rengi ve pürüz 6×6, yaprak saydamlıklı ASTC, kabartma EAC), ana bellekteki kopyayı siler |
| `src/isinma.js`, `src/fps.js` | Yükleme sonunda gizli ısınma çizimi; menüden açılan FPS göstergesi |
| `src/olcum.js` | Menüdeki "Hız ölçümü": beş ağır yeri kendiliğinden gezer, kare sürelerini tabloda gösterir, sonucu paylaşır |
| `src/grenade.js` | El bombası: atış, sekme, fitil (`G` tuşu, dokunmatikte BOMBA) |
| `src/tubes.js` | Patlayan gaz tüpleri: yerleşim, hasar, zincirleme |
| `src/character.js` | İskeletli asker: hareket klipleri, silah tutuşu, yaralar, miğfer, fizikle düşüş |
| `src/assets.js` | Model, doku ve hareketlerin yüklenmesi |
| `src/havuz.js`, `src/isci.js` | Yükleme havuzu: indirme, model açma ve doku çözme yardımcı iş parçacıklarında; kurulamazsa eski yola döner |
| `src/effects.js`, `src/audio.js`, `src/hud.js` | Parçacık ve izler, sesler, göstergeler |
| `src/scene.js` | Çizici, ışık, gökyüzü, bulut gölgesi, Performans kipinde otomatik kalite |
| `src/post.js` | Ortam gölgesi, güneş huzmesi, hacimsel ışık, hareket bulanıklığı, bloom, AgX renk eğrisi |
| `src/yansima.js` | Düzlemsel yansıma: deniz ve su birikintileri için sahnenin aynalanmış resmi |
| `src/ten.js` | Yüzey altı saçılma: deride ve karda ışığın içeri işleyip yayılması |
| `src/island.js`, `src/foliage.js`, `src/sea.js` | Arazi ve nesneler, bitkiler ve rüzgâr, deniz |
| `src/story.js` | Hikâye bölümü: mekân seçimi, yükleme, yağış, ilerleme, bitiş |
| `src/squad.js` | Hikâye düşmanları: sayı, gruplar, doğma, yol bulma, kalınan yer |
| `src/places.js`, `src/yer/*.js` | On mekân: ışık, bölgeler ve yerleşim (mekân başına bir dosya) |
| `src/world.js`, `src/path.js` | Çizgisel mekân motoru: yol eğrisi, koridor, arazi, engeller, lambalar |
| `src/kit.js`, `src/yan.js` | Yapı parçaları ve siperler (`K.siperler`, `K.torba`, `K.bina`…); yolun yan kesitleri |
| `src/lod.js`, `src/sade.js` | Uzaktaki nesnelerin sade hâlleri. Modellerde dosyada hazır gelir ve fark altıda bir pikselin altına inince geçilir; yapraklar önce düzleştirilir, sonra seyrelir (`ahead`: yüklerken önceden hesaplatır) |
| `src/uzakmal.js` | Bitkilerin uzaklık basamakları, uzak yaprakların hafif malzemesi, çizim sırası |
| `src/input.js` | Klavye-fare, dokunmatik ve iPad klavye + trackpad (kilitsiz imleçle bakış) |
| `src/state.js`, `src/utils.js` | Ortak durum ve yardımcılar |

Modeller `*.gltf.json` uzantılı: standart glTF, ikili kısmı JSON içinde. Böylece `.glb` sunmayan yerlerde de açılıyor.

Zorluk ayarı: `src/state.js` içindeki `EASE` (`aim`: düşman isabeti, `damage`: oyuncunun aldığı hasar; 1 = en zor).

Düşman davranışı: `src/tactics.js` içindeki `ROLE` (`lo`-`hi`: korumak istediği uzaklık, `burst`: bir seride atış, `hide`: saklanma süresi, `peeks`: aynı siperden kaç kez çıktığı, `flank`: yandan sarkma isteği).

Bomba sayısı: `src/state.js` içindeki `NADES` (`start`: bölüm başı, `wave`: dalga ödülü, `max`: en çok).

Menü: yapı `index.html`, görünüm `src/style.css`, içerik `src/game.js` (`showMenu`, `menuInfo`, kontrol listeleri). Kapak görselleri `public/assets/ui/kapak0-2.webp`, küçük ekran için `-k` ekli olanlar. Ana menüdeki asker ayrı katmandır (`asker.webp`); ikisi de `blender/kapak/` ile üretilir (ateş benzetimi `gaz.py`, sahne `kapak.py`, birleştirme `birles.py`). Başlık yazı tipi Black Ops One.

## İçine girilen binalar

Her mekânın iki bina türü var (toplam 20 model), hepsi Blender ile kuruldu: `blender/yapi.py` (duvar, kapı, pencere, çatı, eşya araçları) ve `blender/binalar.py` (binalar). Yeniden üretmek için `pip install bpy`, sonra `python blender/isik.py [mekân no]` (binaları kurar ve ışıklarını pişirir; bina başına birkaç dakika), ardından `python blender/sikistir.py`; çıktı `public/assets/story/bn<no>.gltf.json`. `--blend` seçeneği Blender dosyasını da yazar.

Yerleşim, mekân dosyasındaki `bina: [['ad', s, yan, seçenek]]` listesidir. `World.room()` zemini düzler, kapı önünü boş tutar ve içini yürünür yapar; düşmanların yol ağı da binaları kapsar. Üst katlar yalnızca görünüştür.

### Ana binalar

Bölgeleri bağlayan 30 çok katlı bina (mekân başına üç): `blender/anabina.py` (kat, merdiven, kapı, eşya araçları) ve `blender/anayapilar.py` (binalar). Betik, oyundaki yol ağının aynısını kurup girişten çıkışa yürünebildiğini ve hangi katlara varıldığını yazar. `python blender/anapisir.py [mekân_sıra] …` ışığı pişirir (`--ham`: pişirmeden, hızlı), ardından `sikistir.py` ve `paket.py`; çıktı `public/assets/story/an<mekân>_<sıra>.gltf.json`. Oyunda `src/ana.js` kurar, katlı yol ağı `src/nav.js` içindedir; düşmanlar katlar arasında bu ağla dolaşır.

## Blender ile yapılan modeller

Betikler `blender/` klasöründe, hepsi `pip install bpy` ister:

- `parcalar.py`: çit, tel, konteyner, sandık, pencere, kapı, direk, makine gibi 40 parça → `story/parca.gltf.json`. `src/kit.js` içindeki `parca()` bunları kullanır; çarpışma kutuları eskisi gibi kodda kalır, `ad_u` adlı parça uzaktan görünen sade hâldir.
- `palmiye.py`: dört palmiye → `models/palmiye.gltf.json`.
- `cam.py`: çam ve ladin → `story/cam1`, `story/cam2`.
- `gelistir.py`: hazır CC0 modelleri yüksek ayrıntılı kaynağından yeniden çıkarır, gölge, kir ve aşınmayı dokuya işler. `KAYNAK` (indirilen kaynaklar) ve `CIKTI` ortam değişkenlerini ister.
- `asker/`: MakeHuman gövdesi, kumaş benzetimli giysi, teçhizat ve doku boyama. `silah/`: tüfek, pompalı (`pompali.py`, `pompaliboya.py`), eldivenli kollar, el bombası. `silah/ww2silah.py` ve `ww2boya.py`: dönem silahları, `kolww2.py`: dönem kolları. `arac/`: tank, kamyon ve dönem araçları (Sherman, Panzer IV, cip, 88'lik top, buharlı lokomotif, LCVP, Ju 52, Bf 109, Horsa, Campbeltown) ile Burma yapıları ve rıhtım vinci. `bitki/`: ağaç, çalı, çimen, eğrelti, kuru çam, kıyı kayası. Bunlar indirilen kaynakları `CALISMA` klasöründe arar.
- `isik.py`: binaların lamba, gök ve seken ışığı. Geniş yüzeyler `bn<no>.gltf.json` içindeki ışık haritasından, küçük parçalar köşe verisinden okur; gölgelendirici `src/world.js` içindeki `ISIK`.
- `sikistir.py`: model dosyalarını kayıpsız sıkıştırır. Yeni model eklenince çalıştırılır.
- `paket.py`: model dosyalarındaki ağ verisini metin olarak saklar ve silahları ordu başına tek dosyada toplar; indirme küçülür, veri aynı kalır. Açan taraf `src/isci.js`. `sikistir.py` adımından sonra çalıştırılır.
- `basamak.mjs`, `basamak_olc.mjs`, `sirala.mjs`: modellerin uzaktan görünen sade hâllerini kurar, hangi uzaklıkta fark edilmediğini görüntüyle ölçer, sonucu model dosyasına yazar ve üçgenleri ekran kartının sevdiği sıraya dizer. Yeni model eklenince `sikistir.py` ile `paket.py` arasında çalıştırılır; komutlar dosyaların başındadır. Ek olarak `meshoptimizer` paketi gerekir.
- `yuzey4.py`: yakından görülen yüzeylerin 4096'lık renk ve kabartmaları (`*4.webp`). Tonu oyundaki 2K dokudan, ince ayrıntıyı 4K aslından alır. `ayrinti.py`: duvar ve zeminde yakından beliren tane dokusu.
- `yuzeyler.py`, `egrelti.py`: önceki sürümün doku betikleri.

## Hikâye mekânları

| Sıra | Mekân | Tarih | Oyuncu | Düşman |
| --- | --- | --- | --- | --- |
| 1 | Omaha Plajı | 6 Haziran 1944 | ABD | Alman |
| 2 | Anzio Köprübaşı | Şubat 1944 | ABD | Alman |
| 3 | Mandalay | Mart 1945 | İngiliz Hint Ordusu | Japon |
| 4 | Arnhem | 17–26 Eylül 1944 | İngiliz hava indirme | Alman |
| 5 | Saint-Nazaire | 28 Mart 1942 | İngiliz komandoları | Alman |
| 6 | Kızıl Ekim Fabrikası | Ekim–Kasım 1942 | Sovyet | Alman |
| 7 | Kasserine Geçidi | 19–24 Şubat 1943 | ABD | Alman (çöl) |
| 8 | Ardenler | Aralık 1944 | ABD | Alman (kış) |
| 9 | Berlin Metrosu | Nisan–Mayıs 1945 | Sovyet | Alman |
| 10 | Sidi Haneish | 26–27 Temmuz 1942 | SAS | Alman (çöl) |

Mekânlar olaylardan esinlenir, haritaları birebir kopyalamaz. Orduyu mekân dosyasındaki `ordu` ve `dusman` seçer (`src/donem.js`). Levhalar `K.yan` (yol kenarı), `K.yonler` (yön okları) ve `K.tabela` ile yazılır.

Her mekân altı bölgeden oluşur: üç dış alan (yaklaşık 240'ar metre) ve her birinin sonunda bir ana bina. Oyuncu binaya girer, merdivenle kat değiştirir, başka bir kapıdan, damdan ya da tünelden sonraki dış alana çıkar. Bölge listesi mekân dosyasındaki `bolge`: dış alanın aralığı, bina adı, kısa görev yazıları, düşman sayıları ve `cokme` (çıkış arkada çöker).

### Olaylar ve görevler

On mekânın hepsinde bölge, düşmanı bitirmekle değil görev zinciriyle açılır (`src/gorev.js`: `git`, `isle`, `bekle`, `savun`, `kac` adımları ve kayıt noktaları). Etkileşim tuşu E, dokunmatikte ekrandaki düğme. Büyük olaylar (`src/olay.js`) oyunu durdurmaz; yıkılan yapının enkazı yol ağına ve çarpışmaya işlenir.

Mekânın olayları `src/yer/<mekân>_olay.js` dosyasındadır; başındaki not neyin gerçek, neyin kurgu olduğunu söyler. Ortak araçlar `src/yer/ortak_olay.js` içinde. Yeni bir model ya da doku kullanan bölge `src/yer/kullanim.js` listesine eklenmelidir.

Yıkım benzetimleri Blender'ın katı cisim çözücüsüyle yapılır (`blender/yikimlib.py`; `evyik.py`, `siginakyik.py`, `tavanyik.py`, `vincev.py`, `bacayik.py`, `salonyik.py`, `ciftyik.py`, `kuleyik.py`, `kopruyik.py`, `yamacyik.py`, `suryik.py`), `yikimkoridor.py` enkazda yürünecek yolu alçaltır, `yikimduzelt.py` ve `yikimyatir.py` kaçak parçaları düzeltir, `tekpaket.py` dosyayı küçültür.

- Kapı, o bölgenin düşmanları temizlenince açılır. İçeri girince arkadaki kapı kapanır, geride kalan bölgenin modelleri, dokuları, düşmanları ve çarpışmaları bellekten silinir; ortak kullanılanlar kalır (`src/bolge.js`, `src/story.js`).
- Sonraki dış alan oyuncu binanın içindeyken, kare başına küçük parçalarla kurulur ve çıkış kapısı görünmezken yerine konur. Kapı ancak o alan hazır olunca açılır.
- Ölünce o bölgenin başından sürdürülür.
- Hangi bölgede hangi model ve dokunun gerektiği `src/yer/kullanim.js` içindedir (oyun içi kayıttan üretildi; yerleşim değişince yenilenmeli, eksik kalan model konsola `eksik model` yazar).

Konumlar `s` (başlangıçtan uzaklık) ve `l` (orta çizgiden sağa uzaklık) ile verilir. `W.path.at(s, l)` dünya konumunu, `W.floor(x, z)` basılan yüksekliği, `G.colliders` siperleri verir. Düşmanlar oyuncu ilerledikçe gelir, durunca yenisi gelmez.

Yeni mekân: `src/yer/` içine bir dosya ekle (`zones`: bölgeler, `build`: her bölgenin yerleşimi), `src/places.js` listesine yaz, `public/assets/ui/` içine `yer<sıra>.webp`, `-k.webp` (1200 px) ve `-m.webp` (480 px) koy.

### Doku kalitesi ve bellek

- Yüksek kalitede elde tutulan silahlar, kollar, askerler ve yakından görülen yüzeyler 4096, geri kalan her şey 2048 (tablet) kalır: `src/utils.js` içindeki `kenar`. 4K dosyası olan yüzeyler `src/assets.js` içindeki `DORT` listesindedir.
- Performans kipi 4K dosyaları ve ayrıntı dokusunu indirmez, sınırı 1024'tür.
- Adaların dokuları hikâyede ekran kartından atılır (`uyut`), adalara dönünce geri yüklenir (`uyandir`). Adada yalnızca oynanan adanın gökyüzü bellekte durur; sıradaki, menü açıkken yüklenir (`gokyuzu`, `gokHazirla`). Bir mekânda da görülen ada dokuları `src/yer/kullanim.js` sonundaki `ada` listesindedir; mekâna yeni bitki ya da kaya eklenirse liste de güncellenmeli.
- `src/world.js` içindeki `duzUV`, dokusu bir yönde 1,8 kattan çok uzayan üçgenlere metre ölçüsünde yeni doku yeri verir.

### Hız

Görüntüyü değiştirmeden işi azaltan kurallar; yeni kod yazarken bozulmamalı:

- Oyun sırasında gölgelendirici derlenmez. Yeni malzeme türleri `src/isinma.js` içindeki `warm` sırasında bir kez çizilmeli; sahnedeki ışık sayısı oyunda değişmemeli (ışık gizlemek yerine gücü sıfırlanır), yoksa bütün malzemeler yeniden derlenir.
- Durağan bir nesne yer değiştirir, eklenir ya da kalkarsa `shadowDirty()` çağrılır; bir olay sürerken gölge zaten bütünüyle yenilenir (`story.oynak`).
- `O.model(...)` ile konan olay nesneleri uzaklık basamaklarını kendiliğinden kullanır (`kademe`). Ağ kopyalanıp ölçeklenirse `userData.bas` içindeki ölçüler de çarpılmalı, silinirse nesne her uzaklıkta tam ağla çizilir.
- Malzeme `clone()` ile çoğaltılırsa `dress` yeniden çağrılmalı: kopya gölgelendirici ekini taşımaz, hem farklı görünür hem de oyunun ortasında derlenir.
- Yansıma geçişi ayrı bir hedefe çizilir, malzemelerin ekran kartındaki hâli orada başkadır. Isınma onu da bir kez çizer (`ayna.isin`); atlanırsa ilk karelerde takılma olur.
- Her karede çalışan kodda yeni vektör ya da dizi açılmaz.
- Bir karede çıkan hata döngüyü durdurmaz: kare atlanır, hata konsola bir kez yazılır (`main.js`, `frame`).
- Parmak olayları kaybolabilir; menü açılıp kapanırken `G.birak()` hareket çubuğunu ve tuşları sıfırlar.
- Kayıt noktasında doğunca önü kapalıysa oyuncu en yakın açık yöne döner (`story.js`, `acikYon`).
- Ekran kartı bağlantısı koparsa bildirim çıkar, sayfa yenilenince aynı bölge açılır.
- Sonucu görmek için ana menü > "Hız ölçümü".

### Görüntü geçişleri

Bir kare sırayla şunlardan oluşur; hepsi yalnızca Yüksek kalitede çalışır, Performans kipi eski, hafif yolu izler.

1. **Yansıma** (`yansima.js`): yalnızca denizin göründüğü ya da su birikintisi olan açık alanlarda, yarı çözünürlükte. Ayna düzlemi birikintilerin durduğu zemin, birikinti yoksa denizdir. Denizin görünüp görünmediği ekran kartına sorulur (`ayna.bak`).
2. **Sahne**: güneş gölgesinin kenarı, gölgeyi düşüren nesne uzaklaştıkça genişler (`golge.js`, `GENIS_GOLGE`).
3. **Hacimsel ışık** (`post.js`, `volMat`): çeyrek çözünürlükte, gölge haritası boyunca 18 adım; en yakın altı lamba da havayı aydınlatır. Yoğunluğu mekânın sisine bağlıdır.
4. **Duman ve kıvılcım**: sahnenin derinliğini okuyarak çizilir, duvara ve zemine değdiği yerde keskin çizgi bırakmaz.
5. **Hareket bulanıklığı** ve renk: yalnızca kameranın hareketinden doğar, eldeki silah net kalır. Menüden kapatılır; cihazda "hareketi azalt" açıksa kapalı başlar.

Kurallar:

- Katmanlar: `UFAK` yansımada çizilmez (ot, yakındaki ağır ağların aslı), `YANS` yalnızca yansımada çizilir (aynı ağların sade kopyaları, `aynaKopya`), `SIS` sahneden sonra çizilir (parçacıklar).
- Işık ekleyen (toplamalı) malzemeler `PARLA` karışımını kullanır. `AdditiveBlending` saydamlık kanalını doldurur, yansımada siyah kare çıkar.

### Tanıtım videoları

Bir mekân seçilince `public/assets/video/yer<sıra-1>.mp4` tam ekran oynar (`src/tanitim.js`); mekân arkada yüklenir. Dokunma, tıklama ya da herhangi bir tuş videoyu geçer. Video açılamazsa oyun beklemeden sürer. İnternet yavaşlayıp video 12 saniye takılı kalırsa video kapanır, oyun sürer. Videolar 2560×1440, 24 kare/sn, 20 saniye, H.264 High 5.0 + AAC 192 kbit/sn; dosya başına en çok 10 MB.

Videolar `blender/video/` ile üretilir: `v<no>_sahne.py <parça>` anahtar kareleri çizer (Cycles), `v<no>_kurgu.py film` kamera hareketini, dumanı, yağmuru, suyu, izli mermileri, yazıları ve sesi ekleyip dosyayı kodlar. `v<no>_kurgu.py kare 60 200` deneme karesi verir. `ONIZ=1` sahneyi küçük ve hızlı çizer. Çalışma klasörü `CALISMA` değişkeniyle seçilir. `BOY` görüntü yüksekliğidir (varsayılan 1440; `BOY=1080` küçük dosyalı eski biçimi üretir, sahneler de aynı `BOY` ile çizilmelidir). 1080 üstünde 4K-8K dokular ve kenar yumuşatma (`fxaa.py`) kullanılır. Araştırma notları ve kaynaklar: `blender/video/ARASTIRMA.md`.

Biten mekânlar tarayıcıda saklanır (`localStorage`, `adaHikaye`). Çömelme: `X`, dokunmatikte ÇÖMEL.

## GitHub Pages

`main` dalına her yüklemede `.github/workflows/pages.yml` oyunu derleyip Pages'e koyar. Bir kez yapılacak ayar: depo açık olmalı, Settings > Pages > Source: **GitHub Actions**. Elle çalıştırmak için: Actions > "Oyunu derle ve Pages'e koy" > Run workflow.
