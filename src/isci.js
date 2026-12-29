/* Yardımcı iş parçacığı: dosyayı indirir, modeli açar, dokuyu çözer. Oyunun iş parçacığı bu sırada boş kalır */
import { unzlibSync } from 'three/addons/libs/fflate.module.js';
import { reduce } from './sade.js';
const files = new Map();
const bytes = Uint8Array.fromBase64 ? s => Uint8Array.fromBase64(s) : s => { const b = atob(s), n = b.length, o = new Uint8Array(n); for (let i = 0; i < n; i++) o[i] = b.charCodeAt(i); return o; };
/** blender/paket.py: 93 harflik alfabe, iki karakterde 13 bit */
export const metin = (s, n) => { const o = new Uint8Array(n), h = c => c - 32 - (c > 34) - (c > 92); let b = 0, k = 0; for (let i = 0, p = 0; p < n; i += 2) { b = b << 13 | h(s.charCodeAt(i)) * 93 + h(s.charCodeAt(i + 1)); k += 13; while (k >= 8 && p < n) o[p++] = b >>> (k -= 8); b &= 255; } return o; };
async function get(url) { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r; }
/** blender/sikistir.py'nin tersi: bayt düzlemleri -> farkların toplamı -> köşe verisi */
export function ac(z, { kod, byteLength }) {
  const buf = new ArrayBuffer(byteLength), U = new Uint8Array(buf); let p = 0;
  for (const [t, o, n, c, w, lo, k] of kod) {
    if (t == 'u') { // üçgen listesi (blender/sirala.mjs): lo yeni köşe sayısı, k farkların bayt sayısı
      const A = w == 2 ? new Uint16Array(buf, o, n) : new Uint32Array(buf, o, n), F = new Uint32Array(16); let h = 0, d = p + n, a = 0; for (let i = 0; i < n; i++) { const q = z[p + i]; if (q < 16) { A[i] = F[h - 1 - q & 15]; continue; } let v = z[d] | z[d + lo] << 8; if (k == 3) v |= z[d + 2 * lo] << 16; d++; a += v >>> 1 ^ -(v & 1); A[i] = F[h] = a; h = h + 1 & 15; } p += n + lo * k; continue;
    }
    if (t == 'f') { for (let q = 0; q < c; q++) for (let r = 0; r < w; r++) for (let i = 0, d = o + q * w + r, s = w * c; i < n; i++, d += s) U[d] = z[p++]; continue; }
    const A = t == 'q' ? new Float32Array(buf, o, n * c) : w == 1 ? new Uint8Array(buf, o, n * c) : w == 2 ? new Uint16Array(buf, o, n * c) : new Uint32Array(buf, o, n * c);
    for (let q = 0; q < c; q++, p += n * w) for (let i = 0, a = 0; i < n; i++) {
      if (w == 1) a = a + z[p + i] & 255; else { let v = z[p + i] | z[p + n + i] << 8; if (w == 4) v |= z[p + 2 * n + i] << 16 | z[p + 3 * n + i] << 24; v = v >>> 1 ^ -(v & 1); a = w == 2 ? a + v & 65535 : a + v >>> 0; }
      A[i * c + q] = t == 'q' ? lo[q] + a * k[q] : a;
    }
  }
  return U;
}
export function toGLB(j) {
  const B = j.buffers[0], bin = B.e ? ac(unzlibSync(metin(B.e, B.n)), B) : B.d ? ac(unzlibSync(bytes(B.d)), B) : B.z ? unzlibSync(bytes(B.z)) : bytes(B.uri.split(',')[1]); delete B.uri; delete B.z; delete B.d; delete B.e; delete B.n; delete B.kod; delete B.sira; j.buffers[0].byteLength = bin.length;
  const tx = new TextEncoder().encode(JSON.stringify(j)), a = tx.length + 3 & ~3, b = bin.length + 3 & ~3, out = new Uint8Array(28 + a + b), v = new DataView(out.buffer);
  v.setUint32(0, 0x46546C67, true); v.setUint32(4, 2, true); v.setUint32(8, out.length, true);
  v.setUint32(12, a, true); v.setUint32(16, 0x4E4F534A, true); out.fill(32, 20, 20 + a); out.set(tx, 20);
  v.setUint32(20 + a, b, true); v.setUint32(24 + a, 0x004E4942, true); out.set(bin, 28 + a); return out.buffer;
}
/** webp başlığından boyut ve saydamlık */
function head(b) {
  const v = new DataView(b), k = v.getUint32(12), u24 = i => v.getUint16(i, true) | v.getUint8(i + 2) << 16; if (v.getUint32(8) != 0x57454250) return null;
  if (k == 0x56503858) return { w: u24(24) + 1, h: u24(27) + 1, alpha: !!(v.getUint8(20) & 16) };
  if (k == 0x56503820) return { w: v.getUint16(26, true) & 16383, h: v.getUint16(28, true) & 16383, alpha: false };
  return { w: 2048, h: 2048, alpha: true };
}
export const JOB = {
  /** model: açılmış GLB, dokularının adları ve gömülü ışık haritası */
  async model(url) { const [, ad] = url.split('#'), J = await (await get(url)).json(), j = ad ? J[ad] : J, isik = j.isikE ? new Blob([metin(j.isikE, j.isikN)], { type: 'image/webp' }) : null; delete j.isikE; delete j.isikN; const maps = (j.images ?? []).map(i => i.uri); return { glb: toGLB(j), maps, isik }; },
  /** uzaktan görünecek sade kopya */
  sade: (key, d, frac) => reduce(d, frac),
  /** dokuyu indirir, çözmeden tutar */
  async al(url) { let f = files.get(url); if (!f) { files.set(url, f = { n: 0 }); f.b = get(url).then(r => r.arrayBuffer()); f.b.catch(() => files.delete(url)); } f.n++; const h = head(await f.b); if (!h || h.alpha) files.delete(url); return h; },
  /** tutulan dokuyu çözer. Yalnızca saydam olmayanlar: renkleri saydamlıkla çarpılıp bozulmasın */
  async coz(url, flip) { const f = files.get(url), b = await f.b; if (--f.n <= 0) files.delete(url); return createImageBitmap(new Blob([b], { type: 'image/webp' }), { imageOrientation: flip ? 'flipY' : 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); },
};
if (typeof window == 'undefined') {
  onmessage = async ({ data: [id, job, a] }) => { try { const r = await JOB[job](...a), t = r?.glb ?? (r instanceof ImageBitmap ? r : null); postMessage([id, r], t ? [t] : []); } catch (e) { postMessage([id, null, String(e)]); } };
  postMessage(0);
}
