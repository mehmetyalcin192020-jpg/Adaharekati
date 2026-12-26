# Model dosyalarındaki köşe verisini kayıpsız sıkıştırır (zlib): buffers[0].uri -> buffers[0].z ; oyun assets.js içinde açar
import json, base64, zlib, glob, os, sys
KOK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets')
once = sonra = 0
for f in sorted(glob.glob(os.path.join(KOK, '*', '*.gltf.json'))):
    j = json.load(open(f)); b = j['buffers'][0]; once += os.path.getsize(f)
    if 'uri' in b: b['z'] = base64.b64encode(zlib.compress(base64.b64decode(b.pop('uri').split(',')[1]), 9)).decode(); json.dump(j, open(f, 'w'), separators=(',', ':'))
    sonra += os.path.getsize(f)
print(round(once / 1e6, 1), '->', round(sonra / 1e6, 1), 'MB')
