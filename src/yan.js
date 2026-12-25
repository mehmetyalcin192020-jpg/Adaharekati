/* Koridor dışındaki arazi kesitleri: (s, o, i, W) => koridor kenarından o metre ötede yükseklik farkı */
import { fbm, sm, lerp } from './world.js';
/** yumuşak yamaç */
export const yamac = (H, w = 14, k = 1.2, d = 0) => (s, o, i) => sm(d, d + w, o) * H * (.72 + .56 * fbm(s * .035 + i * 9, o * .02 + i)) + (fbm(s * .13 + i * 7, o * .13) - .5) * k * sm(0, 4, o);
/** dik kaya duvarı: basamaklı */
export const ucurum = (H, w = 5, d = .4) => (s, o, i) => { const n = fbm(s * .06 + i * 31, i * 5), q = o - d - n * 3 * (d ? 1 : .3); return Math.min(H, sm(0, w, q) * H * (.62 + .3 * n) + sm(w * 1.4, w * 2.4, q) * H * .35 + (fbm(s * .22, o * .22 + i * 9) - .5) * 2.2 * sm(0, 2.5, q)) + Math.max(0, o - w * 2.4) * .1; };
/** düz arazi, uzakta tepecikle kapanır */
export const duz = (H = 5, d = 24, k = .5) => (s, o, i) => (fbm(s * .08 + i * 5, o * .08) - .5) * k * sm(0, 3, o) + sm(d, d + 22, o) * H * (.6 + .8 * fbm(s * .03 + i * 9, 2));
/** suya inen kıyı */
export const kiyi = (y = -4, e = .1, d = 0) => (s, o, i) => Math.max(y, -Math.max(0, o - d) * e - Math.max(0, o - d) ** 2 * .006 + (fbm(s * .1, o * .1) - .5) * .5 * sm(0, 4, o));
/** rıhtım gibi dimdik inen kenar */
export const rihtim = (y = -5) => (s, o) => o < .5 ? 0 : y;
/** siper duvarı: toprak dik çıkar, üstü düz arazi */
export const siper = (h = 2.2, H = 2, d = 24) => (s, o, i) => sm(0, .55, o) * (h + (fbm(s * .2 + i * 7, 3) - .5) * .5) + sm(2.2, .8, Math.abs(o - 1.6)) * .28 + (fbm(s * .09 + i * 5, o * .09) - .5) * 1.6 * sm(3, 8, o) + sm(d, d + 22, o) * H;
/** iki kesiti d ötede birleştirir */
export const art = (a, b, d = 6, w = 4) => (s, o, i, W) => lerp(a(s, o, i, W), b(s, o, i, W), sm(d, d + w, o));
/** bomba çukurları: koridorun içine yumuşak çanaklar */
export const cukur = (sp = 17, r = 3.2, h = .8) => (s, l) => { let y = 0; const c = Math.floor(s / sp); for (let k = c - 1; k <= c + 1; k++) { const n = Math.sin(k * 91.7) * 43758.5, a = n - Math.floor(n), m = Math.sin(k * 37.3 + 5) * 9187.3, b = m - Math.floor(m), d = Math.hypot(s - (k + .2 + a * .6) * sp, l - (b - .5) * 15) / (r * (.7 + a * .6)); if (d < 1.5) y += d < 1 ? -h * (1 - d * d) + .22 * d * d : .22 * (1 - sm(1, 1.5, d)); } return y; };
/** dar boğaz: yol üstünde taban çöker (köprü altı) */
export const yarik = (at, w, d) => s => -d * sm(w, w * .55, Math.abs(s - at));
/** bitki payı: yol ortası çıplak (0), kenarlar bitkili (1) */
export const kenarli = (m = 1.5) => (s, l, a, b) => sm(m, 0, Math.min(l - a, b - l) - (fbm(s * .1, l * .1) - .5) * 3);
/** tekerlek izli yol: iki iz çıplak, ortası ve kenarı bitkili */
export const izli = (w = 1.1) => (s, l, a, b) => { const c = (a + b) / 2, d = Math.abs(Math.abs(l - c) - w); return sm(.35, 1.3, d + (fbm(s * .3, l * .4) - .5) * .8) * .9; };
