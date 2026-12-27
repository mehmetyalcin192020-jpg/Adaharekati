/* Bölgelerin ortak parçaları: yan yolun ara duvarı ve ikmali, ana binaların iki yanını kapatan cepheler */
import { lerp } from './world.js';
const PI = Math.PI;
/** Ana yolla yan yol arasındaki engel. R.bolme: duvar | cit | kaya | torba | konteyner | calilik */
export function yanYol(K, W, q, R) {
  const tip = q.tip ?? R.bolme ?? 'duvar', a = q.s0 + 9, b = q.s1 - 9, g = q.g, ic = s => W.yolIc(q, s) + g * .25;
  if (tip == 'duvar') { const L = 5.2, n = Math.max(1, Math.round((b - a) / L)); for (let i = 0; i < n; i++) { const s = lerp(a, b, (i + .5) / n), h = Math.max(0, q.h); W.wall(R.duvarM ?? 'tas', s, ic(s), PI / 2, (b - a) / n + .1, 2.7 + h, { t: .42, ruin: i % 3 == 1 ? .32 : .1, y: -Math.max(0, h) - .3, open: i % 4 == 2 && !q.h ? [[0, 1.1, 1.05, 1.9]] : [] }); } }
  else if (tip == 'kaya') for (let s = a; s < b; s += 2.1) K.kaya(s, ic(s), W.rr(2, 2.7)); else if (tip == 'torba') { for (let s = a; s < b; s += 2.1) K.torba(s, ic(s), PI / 2, 2); }
  else if (tip == 'konteyner') for (let s = a + 2; s < b; s += 6.6) K.yigin?.(s, ic(s)); else for (let s = a; s < b; s += 3.2) { W.wall('tahta', s, ic(s), PI / 2, 3.3, 1.9, { t: .12, y: -.1 }); }
  /* yan yolun sonunda ikmal ve siper */
  const m = (q.s0 + q.s1) / 2, o = q.w / 2 + .5; K.sandik(m - 6, ic(m - 6) + g * (o + .7)); K.torba(m + 7, ic(m + 7) + g * (o - .6), .1, 1); K.varil(m + 1, ic(m + 1) + g * (q.w + .1), 2);
}
/** Ana binanın iki yanı: şehirde bitişik cepheler, kırda toprak set (dünya yükseltisi yapar) */
export function uclar(K, W, R) {
  if (!R.cephe) return; for (const f of W.ayak) { if (f.giris ? R.bas === false : R.son === false) continue; const s = f.giris ? 3.6 : W.len - 3.6; for (const g of [-1, 1]) for (let i = 0; i < 4; i++) { const w = 9.4, l = f.l + g * (f.w / 2 + .3 + w / 2 + i * (w + .05)); K.bina(f.giris ? s - 4.6 : s + 4.6, l, w, 9, 2 + (i + (g > 0)) % 2, { ...(R.cephe === true ? {} : R.cephe), ry: 0, on: f.giris ? 1 : 0, uc: 1 }); } }
}
