/* Görünürlük: kadraja girmeyen örnekler çizim listesine alınmaz. Kadraj birkaç derece paylı tutulur; oyuncu paydan taşmadıkça listeler yeniden kurulmaz */
const PAD = .1, SLACK = .7, MOVE = .6; // rad, m, m
export const view = { x: 1e9, y: 0, z: 0, P: new Float64Array(15), id: 0, h: 768, px: 500, st: .024, yans: false }; // h: çizilen görüntünün yüksekliği (yüksek kalitede bir buçuk katı: basamaklar çeyrek piksele göre ölçüldü, altıda birinde geçilir; kar ve su parlaması farkı büyütür), px: 1 m uzakta metre başına piksel (uzaklık basamakları buna bakar), st: gölgede seçilen en küçük ayrıntı (m)
const K = new Float64Array(12);
function axes(cam) { const e = cam.matrixWorld.elements; for (let i = 0; i < 3; i++) { K[i] = e[i]; K[3 + i] = e[4 + i]; K[6 + i] = -e[8 + i]; } return e; }
/** Kamera, son kurulan paylı kadrajın dışına taştıysa kadrajı yeniler. @returns listeler yeniden kurulmalı mı */
export function look(cam, force) {
  const e = axes(cam), tv = Math.tan(cam.fov * Math.PI / 360) / cam.zoom, th = tv * cam.aspect, P = view.P; let bad = force || Math.hypot(e[12] - view.x, e[14] - view.z) > MOVE || Math.abs(e[13] - view.y) > MOVE; const px = view.h / 2 / tv; if (px > view.px * 1.08 || px < view.px * .8) bad = true;
  if (!bad) for (let c = 0; c < 4 && !bad; c++) { const a = c & 1 ? th : -th, b = c & 2 ? tv : -tv, x = K[6] + K[0] * a + K[3] * b, y = K[7] + K[1] * a + K[4] * b, z = K[8] + K[2] * a + K[5] * b; for (let i = 0; i < 12; i += 3) if (P[i] * x + P[i + 1] * y + P[i + 2] * z < 0) { bad = true; break; } }
  if (!bad) return false; view.px = px; view.x = e[12]; view.y = e[13]; view.z = e[14]; view.id++;
  const ust = view.yans ? 3 : -1; // aşağı bakınca suda, kadrajın üstünde kalan ağaç ve çatılar yansır
  for (let p = 0; p < 4; p++) { const h = p < 2, a = Math.min(1.5, Math.atan(h ? th : tv) + PAD + (p == ust ? Math.max(0, 2 * Math.asin(Math.max(-1, Math.min(1, -K[7]))) + PAD * 2) : 0)), c = Math.cos(a) * (p & 1 ? -1 : 1), s = Math.sin(a), o = h ? 0 : 3; for (let i = 0; i < 3; i++) P[p * 3 + i] = K[o + i] * c + K[6 + i] * s; }
  for (let i = 0; i < 3; i++) P[12 + i] = K[6 + i]; return true;
}
/** küre paylı kadraja değiyor mu */
export function seen(x, y, z, r) {
  const P = view.P, a = x - view.x, b = y - view.y, c = z - view.z, m = -r - SLACK;
  return P[0] * a + P[1] * b + P[2] * c > m && P[3] * a + P[4] * b + P[5] * c > m && P[12] * a + P[13] * b + P[14] * c > m && P[6] * a + P[7] * b + P[8] * c > m && P[9] * a + P[10] * b + P[11] * c > m;
}
/** Örneklerin sınır küreleri. geos: türün bütün geometrileri, list: 4x4 matris dizileri -> [x, y, z, r, ...] */
export function spheres(geos, list) {
  let a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (const g of geos) { g.boundingBox ?? g.computeBoundingBox(); const { min: m, max: M } = g.boundingBox; a = [Math.min(a[0], m.x), Math.min(a[1], m.y), Math.min(a[2], m.z)]; b = [Math.max(b[0], M.x), Math.max(b[1], M.y), Math.max(b[2], M.z)]; }
  const x = (a[0] + b[0]) / 2, y = (a[1] + b[1]) / 2, z = (a[2] + b[2]) / 2, R = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / 2, B = new Float32Array(list.length * 4);
  list.forEach((e, i) => { const s = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10])); B[i * 4] = e[0] * x + e[4] * y + e[8] * z + e[12]; B[i * 4 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; B[i * 4 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; B[i * 4 + 3] = (R * 1.06 + .3) * s; }); return B; // pay: rüzgâr ve seyrelen yaprakların büyümesi
}

/* ---------- arazi ve dolu engellerin arkası ---------- */
const RAYS = 320, STEP = 1.25, BINS = 32, BIN = 6, EDGE = .35;
/** Yükseklik haritası (1 m, hep alt sınır) üzerinden, kameradan çıkan ışınların boyunca ufuk çizgisi. Tamamı ufkun altında kalan nesne görünemez */
export class Horizon {
  constructor(x0, z0, x1, z1) { this.x = Math.floor(x0) - 2; this.z = Math.floor(z0) - 2; this.w = Math.ceil(x1) - this.x + 3; this.h = Math.ceil(z1) - this.z + 3; this.H = new Float32Array(this.w * this.h).fill(1e6); this.T = new Float32Array(RAYS * BINS); this.on = false; }
  /** arazinin bir dörtgeni: değdiği hücrelere en alçak köşesi yazılır */
  quad(p, a, b, c, d) {
    const X = i => p[i * 3], Y = i => p[i * 3 + 1], Z = i => p[i * 3 + 2], y = Math.min(Y(a), Y(b), Y(c), Y(d)), H = this.H, W = this.w, i1 = Math.floor(Math.max(X(a), X(b), X(c), X(d))) - this.x, j1 = Math.floor(Math.max(Z(a), Z(b), Z(c), Z(d))) - this.z;
    for (let j = Math.floor(Math.min(Z(a), Z(b), Z(c), Z(d))) - this.z; j <= j1; j++) for (let i = Math.floor(Math.min(X(a), X(b), X(c), X(d))) - this.x; i <= i1; i++) if (H[j * W + i] > y) H[j * W + i] = y;
  }
  /** yere oturan dolu kutu (m: matris, box: sınırlar): yalnızca tümüyle içinde kalan hücreler yükselir */
  solid(m, box) {
    const sx = Math.hypot(m[0], m[1], m[2]), sz = Math.hypot(m[8], m[9], m[10]), hx = (box.max.x - box.min.x) / 2 * sx - .75, hz = (box.max.z - box.min.z) / 2 * sz - .75; if (hx <= 0 || hz <= 0 || Math.abs(m[5]) < .98 * Math.hypot(m[4], m[5], m[6])) return;
    const bx = (box.max.x + box.min.x) / 2, bz = (box.max.z + box.min.z) / 2, cx = m[0] * bx + m[8] * bz + m[12], cz = m[2] * bx + m[10] * bz + m[14], y0 = m[13] + box.min.y * m[5], y1 = m[13] + box.max.y * m[5] - .15, c = m[0] / sx, s = m[2] / sx, R = Math.hypot(hx, hz);
    for (let j = Math.floor(cz - R); j <= cz + R; j++) for (let i = Math.floor(cx - R); i <= cx + R; i++) { const dx = i + .5 - cx, dz = j + .5 - cz; if (Math.abs(dx * c + dz * s) > hx || Math.abs(-dx * s + dz * c) > hz) continue; const q = (j - this.z) * this.w + i - this.x; if (q >= 0 && q < this.H.length && this.H[q] > y0 - .7 && this.H[q] < y1) this.H[q] = y1; }
  }
  /** iki ışın arasından kaçabilecek dar aralıklar kapanmasın: her hücre komşularının en alçağı olur */
  close() { const { H, w, h } = this, t = new Float32Array(H.length); for (let k = 0; k < H.length; k++) if (H[k] > 1e5) H[k] = -1e6; for (const [a, b, o] of [[H, t, 1], [t, H, w]]) for (let k = 0; k < a.length; k++) b[k] = Math.min(a[k], a[k - o] ?? -1e6, a[k + o] ?? -1e6); }
  /** kamera yerinden ufku çıkarır */
  scan() {
    const { H, T, w, h } = this, P = view.P, x = view.x, y = view.y - .45, z = view.z; const a0 = this.a = Math.atan2(P[12], P[14]), hv = Math.atan2(Math.hypot(P[12], P[14]), 1e-6); this.on = Math.abs(P[13]) < .6 && hv > 0; if (!this.on) return; const S = this.span = 1.35; this.k = (RAYS - 1) / (2 * S);
    for (let r = 0; r < RAYS; r++) { const a = a0 - S + r / this.k, dx = Math.sin(a), dz = Math.cos(a); let m = -1e6, t = 2; for (let b = 0; b < BINS; b++) { T[r * BINS + b] = m; for (const e = (b + 1) * BIN; t < e; t += STEP) { const i = Math.floor(x + dx * t) - this.x, j = Math.floor(z + dz * t) - this.z; if (i < 0 || j < 0 || i >= w || j >= h) { t = 1e9; break; } const s = (H[j * w + i] - y) / t; if (s > m) m = s; } } }
  }
  /** küre bütünüyle ufkun altında mı. T[b]: b. dilimin başına kadarki ufuk */
  hides(x, y, z, r) {
    if (!this.on) return false; const dx = x - view.x, dz = z - view.z, d = Math.hypot(dx, dz), n = d - r - .8; if (n < BIN * 1.5) return false; const b = Math.min(BINS - 1, n / BIN | 0), top = y + r + EDGE - view.y + .45, s = top / (top > 0 ? n : d + r);
    let a = Math.atan2(dx, dz) - this.a; if (a > Math.PI) a -= 2 * Math.PI; else if (a < -Math.PI) a += 2 * Math.PI; const q = Math.asin(Math.min(1, (r + .8) / d)), i0 = Math.floor((a - q + this.span) * this.k) - 1, i1 = Math.ceil((a + q + this.span) * this.k) + 1; if (i0 < 0 || i1 >= RAYS) return false;
    const T = this.T; for (let i = i0; i <= i1; i++) if (T[i * BINS + b] <= s) return false; return true;
  }
}
