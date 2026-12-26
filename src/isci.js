/* Yardımcı iş parçacığı: dosyayı indirir, modeli açar, dokuyu çözer. Oyunun iş parçacığı bu sırada boş kalır */
import { unzlibSync } from 'three/addons/libs/fflate.module.js';
import { reduce } from './sade.js';
const files = new Map();
const bytes = Uint8Array.fromBase64 ? s => Uint8Array.fromBase64(s) : s => { const b = atob(s), n = b.length, o = new Uint8Array(n); for (let i = 0; i < n; i++) o[i] = b.charCodeAt(i); return o; };
async function get(url) { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r; }
export function toGLB(j) {
  const B = j.buffers[0], bin = B.z ? unzlibSync(bytes(B.z)) : bytes(B.uri.split(',')[1]); delete B.uri; delete B.z; j.buffers[0].byteLength = bin.length;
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
  async model(url) { const j = await (await get(url)).json(), isik = j.isik; delete j.isik; const maps = (j.images ?? []).map(i => i.uri); return { glb: toGLB(j), maps, isik }; },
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
