# Verilen model dosyalarını (yol yol) sikistir.py + paket.py'nin yaptığı gibi sıkıştırır: yeni eklenen birkaç model için
import sys, json, os
import sikistir, paket
for f in sys.argv[1:]:
    j = json.load(open(f)); a = os.path.getsize(f); sikistir.paket(j); paket.donustur(j); json.dump(j, open(f, 'w'), separators=(',', ':'), ensure_ascii=False); print(os.path.basename(f), a >> 10, '->', os.path.getsize(f) >> 10, 'KB')
