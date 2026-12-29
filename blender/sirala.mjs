/* Model dosyalarını ekran kartına göre dizer ve uzaklık basamaklarını ekler. Görüntü değişmez: köşelerin değerleri aynı kalır, yalnız dosyadaki sıraları değişir.
   Art arda gelen üçgenler ortak köşe kullanınca ekran kartı her köşeyi bir kez hesaplar (yaklaşık yarı yarıya az iş), dosya da küçülür.
   node blender/sirala.mjs <meshoptimizer klasörü> [basamaklar.json ölçüm.json]   sonra: python blender/paket.py   (yalnız sıralanmamış dosyalar işlenir)
   Üçgen listesi (kod türü 'u'): köşe son 16 yeni köşeden biriyse yalnız kaç köşe önce geldiği, değilse 16 ve bir önceki yeni köşeye uzaklığı yazılır; src/isci.js açar */
import fs from 'fs'; import path from 'path'; import zlib from 'zlib'; import { fileURLToPath } from 'url'; import { Worker, isMainThread, workerData, parentPort } from 'worker_threads';
const KOK = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'public', 'assets'), [MO, ADAY, OLCUM] = isMainThread ? process.argv.slice(2) : workerData, PX = 1548 / 2 / Math.tan(37.5 * Math.PI / 180);
/** yapraklar: sade.js seyreltirken dosyadaki yaprak sırasına bakar */
const YAPRAK = /MASK|BLEND/, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
/** eldeki silahlar ve kollar göze 30 cm'den bakılır: ilk basamakları kalsın. Ötekilere 2 metreden yakında tek basamak yeter */
const ELDE = /^(akm|pompali|kollar|eller|thompson|m1897|sten|enfield|ppsh|mosin|bomba)$/;

/* ---------- dosya biçimi: sikistir.py'nin bayt düzlemleri ---------- */
const metin = (s, n) => { const o = new Uint8Array(n), h = c => c - 32 - (c > 34) - (c > 92); let b = 0, k = 0; for (let i = 0, p = 0; p < n; i += 2) { b = b << 13 | h(s.charCodeAt(i)) * 93 + h(s.charCodeAt(i + 1)); k += 13; while (k >= 8 && p < n) o[p++] = b >>> (k -= 8); b &= 255; } return o; };
/** her erişimci -> satır satır tamsayı baytları ('q' konumlar 16 bit kalır) */
function coz(z, kod) {
  let p = 0; return kod.map(([t, , n, c, w]) => {
    const o = new Uint8Array(n * c * w); for (let q = 0; q < c; q++, p += n * w) for (let i = 0, a = 0; i < n; i++) { const d = (i * c + q) * w; if (t == 'f') { for (let r = 0; r < w; r++) o[d + r] = z[p + r * n + i]; continue; } if (w == 1) { o[d] = a = a + z[p + i] & 255; continue; } let v = z[p + i] | z[p + n + i] << 8; if (w == 4) v |= z[p + 2 * n + i] << 16 | z[p + 3 * n + i] << 24; v = v >>> 1 ^ -(v & 1); a = a + v | 0; for (let r = 0; r < w; r++) o[d + r] = a >>> 8 * r; } return o;
  });
}
const N16 = new Int32Array(16);
/** üçgen listesi -> [kaç köşe önce, yeni köşe farkı] düzlemleri */
export function listele(T, w) {
  N16.fill(-1); let h = 0, son = 0; const K = new Uint8Array(T.length), D = []; const yas = v => { for (let k = 0; k < 16; k++) if (N16[h - 1 - k + 32 & 15] == v) return k; return 16; };
  for (let t = 0; t < T.length; t += 3) { const q = [T[t], T[t + 1], T[t + 2]], y = q.map(yas), b = y.indexOf(Math.min(...y)); for (let r = 0; r < 3; r++) { const v = q[(b + r) % 3], k = K[t + r] = yas(v); if (k == 16) { D.push(v - son); son = v; N16[h] = v; h = h + 1 & 15; } } }
  const o = [K]; for (let r = 0; r < w; r++) o.push(Uint8Array.from(D, v => (v << 1 ^ v >> 31) >>> 8 * r)); return [o, D.length];
}
function kodla(b, [t, , n, c, w]) {
  const o = []; for (let q = 0; q < c; q++) { const P = Array.from({ length: w }, () => new Uint8Array(n)); for (let i = 0, a = 0; i < n; i++) { const d = (i * c + q) * w; if (t == 'f') { for (let r = 0; r < w; r++) P[r][i] = b[d + r]; continue; } if (w == 1) { P[0][i] = b[d] - a; a = b[d]; continue; } let v = b[d] | b[d + 1] << 8; if (w == 4) v |= b[d + 2] << 16 | b[d + 3] << 24; let e = v - a | 0; a = v; if (w == 2) e = e << 16 >> 16; const z = e << 1 ^ e >> 31; for (let r = 0; r < w; r++) P[r][i] = z >>> 8 * r; } o.push(...P); } return o;
}

/* ---------- basamak seçimi: iki eşiğin (çeyrek ve yarım piksel) ortası ---------- */
function sec(ad, ag, ol) {
  let L = []; ag.b.forEach(([, i], k) => { const [a, b] = [ol.at[0][k], ol.at[1][k]], d = a && b ? Math.sqrt(a * b) : a || b * 1.5; if (d && d < 180) L.push([d, i]); }); L = L.filter(([d], k) => !L.slice(k + 1).some(q => q[0] < d * 1.12));
  if (!ELDE.test(ad)) { const y = L.filter(q => q[0] < 2); L = [...y.slice(-1), ...L.filter(q => q[0] >= 2)]; }
  for (;;) { let k = -1, e = L.length > 6 ? 99 : ELDE.test(ad) ? 1.4 : 1.6; for (let i = 0; i + 1 < L.length; i++) { const o = L[i + 1][0] / L[i][0] + (L[i][0] < .5 ? 1 : 0); if (o < e) { e = o; k = i; } } if (k < 0) return L; L.splice(k, 1); }
}

if (isMainThread) {
  const D = [], once = {}; for (const d of ['models', 'story']) for (const f of fs.readdirSync(path.join(KOK, d))) if (/\.gltf\.json$|^silah_\w+\.json$|^cam\.json$/.test(f)) D.push(d + '/' + f); D.sort((a, b) => fs.statSync(path.join(KOK, b)).size - fs.statSync(path.join(KOK, a)).size); let i = 0, a = 0, b = 0;
  await Promise.all(Array.from({ length: 4 }, () => new Promise((ok, no) => { const w = new Worker(fileURLToPath(import.meta.url), { workerData: process.argv.slice(2) }), ver = () => i < D.length ? w.postMessage(D[i++]) : (w.terminate(), ok()); w.on('error', no); w.on('message', r => { if (r) { console.log(r.f, (r.a / 1e3).toFixed(0), '->', (r.b / 1e3).toFixed(0), 'KB', r.n); a += r.a; b += r.b; } ver(); }); }))); console.log('toplam', (a / 1e6).toFixed(1), '->', (b / 1e6).toFixed(1), 'MB');
} else {
  const { MeshoptEncoder: C } = await import(path.resolve(MO, 'meshopt_encoder.js')); await C.ready; const A = ADAY ? JSON.parse(fs.readFileSync(ADAY)) : {}, O = ADAY ? JSON.parse(fs.readFileSync(OLCUM)) : {};
  const diz = T => { const V = Math.max(...[T.reduce((a, b) => Math.max(a, b), 0)]) + 1, c = Uint32Array.from(T), [rm, u] = C.reorderMesh(c, true, true); return [c, rm, u, V]; };
  function isle(j, ad, key) {
    const B = j.buffers[0]; if (B.sira) return ''; const z = zlib.inflateSync(B.e ? metin(B.e, B.n) : Buffer.from(B.d, 'base64')), S = coz(z, B.kod), out = []; let nu = 0, nb = 0; if (S.reduce((a, s) => a + s.length, 0) != z.length) throw Error('boy ' + key);
    const U = new Map(); j.meshes.forEach((me, m) => me.primitives.forEach((p, pi) => {
      if (p.indices == null || (p.mode ?? 4) != 4) return; const ki = B.kod[p.indices], wi = ki[4], T = wi == 2 ? new Uint16Array(S[p.indices].buffer) : wi == 4 ? new Uint32Array(S[p.indices].buffer) : S[p.indices], V = j.accessors[p.attributes.POSITION].count; let eski = null; // yeni köşe -> eski köşe
      if (!YAPRAK.test(j.materials?.[p.material]?.alphaMode ?? '')) {
        const [c, rm, u] = diz(T); eski = new Uint32Array(V); let e = u; const nw = new Uint32Array(V); for (let i = 0; i < V; i++) { const k = i < rm.length && rm[i] != 0xffffffff ? rm[i] : e++; eski[k] = i; nw[i] = k; } if (e != V) throw Error('köşe ' + key);
        for (const q of Object.values(p.attributes)) { const [, , n, cc, w] = B.kod[q], s = cc * w, a = S[q], o = new Uint8Array(a.length); if (n != V) throw Error('uzunluk ' + key); for (let i = 0; i < V; i++) o.set(a.subarray(eski[i] * s, eski[i] * s + s), i * s); S[q] = o; }
        U.set(p.indices, c); nu++;
        const ag = A[key]?.find(q => q.m == m && q.p == pi), ol = O[key]?.find(q => q.m == m && q.p == pi); if (ag && ol) { const bas = []; for (const [d, i] of sec(ad, ag, ol)) {
          const x = new Uint32Array(Uint8Array.from(Buffer.from(i, 'base64')).buffer).map(v => nw[v]), w = V > 65534 ? 4 : 2, of = B.byteLength + 3 & ~3; { const [c2, r2] = diz(x), ge = new Uint32Array(r2.length); r2.forEach((v, q) => { if (v != 0xffffffff) ge[v] = q; }); for (let q = 0; q < x.length; q++) x[q] = ge[c2[q]]; }
          B.byteLength = of + x.length * w; bas.push([+(d / PX).toFixed(6), j.accessors.length]); U.set(j.accessors.length, x); j.bufferViews.push({ buffer: 0, byteOffset: of, byteLength: x.length * w, target: 34963 }); j.accessors.push({ bufferView: j.bufferViews.length - 1, componentType: w == 2 ? 5123 : 5125, count: x.length, type: 'SCALAR' }); B.kod.push(['d', of, x.length, 1, w]); nb++;
        } if (bas.length) (p.extras ??= {}).bas = bas; }
      }
    }));
    B.kod.forEach((e, i) => { if (U.has(i)) { const T = U.get(i), w3 = T.reduce((a, b) => Math.max(a, b), 0) > 32767 ? 3 : 2, [P, n] = listele(T, w3); e[0] = 'u'; e[5] = n; e[6] = w3; out.push(...P); } else out.push(...kodla(S[i], e)); });
    for (const k of ['e', 'n', 'd']) delete B[k]; B.d = zlib.deflateSync(Buffer.concat(out), { level: 9, memLevel: 9 }).toString('base64'); B.sira = 1; return `${nu} ağ ${nb} basamak`;
  }
  parentPort.on('message', f => { const p = path.join(KOK, f), a = fs.statSync(p).size, j = JSON.parse(fs.readFileSync(p)), n = j.buffers ? isle(j, path.basename(f).replace('.gltf.json', ''), f) : Object.entries(j).map(([k, g]) => isle(g, k, f + '#' + k)).join(' '); fs.writeFileSync(p, JSON.stringify(j)); parentPort.postMessage({ f, a, b: fs.statSync(p).size, n }); }); parentPort.postMessage(null);
}
