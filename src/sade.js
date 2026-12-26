/* Ağ sadeleştirme çekirdeği: yalnızca sayılarla çalışır, oyunda da yardımcı iş parçacığında da (isci.js) aynı sonucu verir */
/** tamsayı üçlülerini sıraya çeviren karma tablo: aynı üçlü aynı sırayı alır */
function table(n) {
  let size = 16; while (size < n * 2) size *= 2; const slot = new Int32Array(size).fill(-1), K = new Float64Array(n * 3); let c = 0;
  return (x, y, z) => { let h = Math.imul(x | 0, 73856093) ^ Math.imul(y | 0, 19349663) ^ Math.imul(z | 0, 83492791); h = (h ^ h >>> 15) & size - 1; for (;;) { const s = slot[h]; if (s < 0) { slot[h] = c; K[c * 3] = x; K[c * 3 + 1] = y; K[c * 3 + 2] = z; return c++; } if (K[s * 3] == x && K[s * 3 + 1] == y && K[s * 3 + 2] == z) return s; h = h + 1 & size - 1; } };
}

/** Kenar daraltma (kuadrik hata): köşeler yerinden oynamaz, yalnız azalır; doku dikişleri ve açık kenarlar korunur.
    Dönüş: kalan üçgenler ve yüzeyin en çok ne kadar saptığı (model birimi) */
function collapse(g, want) {
  const P = g.attributes.position, N = g.attributes.normal, I = Int32Array.from(g.index.array), n = P.count, R = g.boundingSphere.radius, key = table(n), pid = new Int32Array(n), at = [];
  for (let i = 0; i < n; i++) { const c = key(Math.round(P.getX(i) / R * 2e4), Math.round(P.getY(i) / R * 2e4), Math.round(P.getZ(i) / R * 2e4)); if (c == at.length) at.push(i); pid[i] = c; }
  const m = at.length, X = Float64Array.from(at, i => P.getX(i)), Y = Float64Array.from(at, i => P.getY(i)), Z = Float64Array.from(at, i => P.getZ(i)), Q = Array.from({ length: m }, () => new Float64Array(11)), T = I.length / 3, live = new Uint8Array(T).fill(1), of = Array.from({ length: m }, () => new Set()), stamp = new Int32Array(m), fn = [0, 0, 0];
  const norm = (a, b, c) => { const ux = X[b] - X[a], uy = Y[b] - Y[a], uz = Z[b] - Z[a], vx = X[c] - X[a], vy = Y[c] - Y[a], vz = Z[c] - Z[a]; const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1e-30; fn[0] = x / l; fn[1] = y / l; fn[2] = z / l; return l; };
  const plane = (q, a, b, c, d, w) => { q[0] += w * a * a; q[1] += w * a * b; q[2] += w * a * c; q[3] += w * a * d; q[4] += w * b * b; q[5] += w * b * c; q[6] += w * b * d; q[7] += w * c * c; q[8] += w * c * d; q[9] += w * d * d; q[10] += w; };
  const err = (q, x, y, z) => Math.abs(q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]);
  let left = T; const edges = new Map();
  for (let t = 0; t < T; t++) {
    const v = [I[t * 3], I[t * 3 + 1], I[t * 3 + 2]], q = v.map(i => pid[i]); if (q[0] == q[1] || q[1] == q[2] || q[0] == q[2]) { live[t] = 0; left--; continue; }
    const w = norm(q[0], q[1], q[2]), d = -(fn[0] * X[q[0]] + fn[1] * Y[q[0]] + fn[2] * Z[q[0]]); for (const i of q) { of[i].add(t); plane(Q[i], fn[0], fn[1], fn[2], d, w); }
    for (let k = 0; k < 3; k++) { const a = q[k], b = q[(k + 1) % 3], lo = Math.min(a, b), e = lo * m + Math.max(a, b), va = a == lo ? v[k] : v[(k + 1) % 3], vb = a == lo ? v[(k + 1) % 3] : v[k], o = edges.get(e); if (!o) edges.set(e, [a, b, 1, va, vb, fn[0], fn[1], fn[2]]); else { o[2]++; if (o[3] != va || o[4] != vb) o[2] = 9; } }
  }
  // açık kenar ve doku dikişi: kenara dik düzlemler
  for (const [a, b, c, , , x, y, z] of edges.values()) if (c != 2) { const ex = X[b] - X[a], ey = Y[b] - Y[a], ez = Z[b] - Z[a]; let nx = ey * z - ez * y, ny = ez * x - ex * z, nz = ex * y - ey * x; const l = Math.hypot(nx, ny, nz) || 1e-30, w = (ex * ex + ey * ey + ez * ez) * (c == 1 ? 3 : 1); nx /= l; ny /= l; nz /= l; const d = -(nx * X[a] + ny * Y[a] + nz * Z[a]); plane(Q[a], nx, ny, nz, d, w); plane(Q[b], nx, ny, nz, d, w); }
  /* öncelik kuyruğu: maliyet E, kaydın alanları düz dizilerde (her kayıt için nesne ayrılmaz) */
  let cap = edges.size * 4 + 64, L = 0, cnt = 0, E = new Float64Array(cap), ID = new Int32Array(cap), S5 = new Int32Array(cap * 4), SE = new Float64Array(cap); const free = [];
  const grow = () => { cap *= 2; const g = (A, k) => { const o = new A.constructor(cap * k); o.set(A); return o; }; E = g(E, 1); ID = g(ID, 1); S5 = g(S5, 4); SE = g(SE, 1); };
  const up = (c, a, b, sa, sb, e) => { if (L >= cap || cnt >= cap) grow(); const id = free.length ? free.pop() : cnt++, q = id * 4; S5[q] = a; S5[q + 1] = b; S5[q + 2] = sa; S5[q + 3] = sb; SE[id] = e; let i = L++; while (i) { const j = i - 1 >> 1; if (E[j] <= c) break; E[i] = E[j]; ID[i] = ID[j]; i = j; } E[i] = c; ID[i] = id; };
  const pop = () => { const r = ID[0], c = E[--L], id = ID[L]; if (L) { let i = 0; for (;;) { let j = i * 2 + 1; if (j >= L) break; if (j + 1 < L && E[j + 1] < E[j]) j++; if (E[j] >= c) break; E[i] = E[j]; ID[i] = ID[j]; i = j; } E[i] = c; ID[i] = id; } free.push(r); return r; };
  const push = (a, b) => { const x = X[b], y = Y[b], z = Z[b], qa = Q[a], qb = Q[b], l2 = (X[a] - x) ** 2 + (Y[a] - y) ** 2 + (Z[a] - z) ** 2, na = at[a], nb = at[b], dn = N ? 1 - (N.getX(na) * N.getX(nb) + N.getY(na) * N.getY(nb) + N.getZ(na) * N.getZ(nb)) : 0, w = qa[10] + qb[10] || 1e-30, e = (err(qa, x, y, z) + err(qb, x, y, z)) / w; up(e + l2 * (2e-4 + .004 * dn), a, b, stamp[a], stamp[b], e); };
  for (const [a, b] of edges.values()) { push(a, b); push(b, a); }
  const to = new Map(), q = [0, 0, 0]; let worst = 0;
  while (left > want && L) {
    const id = pop(), a = S5[id * 4], b = S5[id * 4 + 1], sa = S5[id * 4 + 2], sb = S5[id * 4 + 3], e = SE[id]; if (stamp[a] != sa || stamp[b] != sb || !of[a].size) continue; to.clear(); let ok = true;
    for (const t of of[a]) { let va = -1, vb = -1; for (let k = 0; k < 3; k++) { const v = I[t * 3 + k]; if (pid[v] == a) va = v; else if (pid[v] == b) vb = v; } if (vb >= 0) { if (to.has(va) && to.get(va) != vb) ok = false; to.set(va, vb); } }
    if (!ok || !to.size) continue;
    for (const t of of[a]) { q[0] = pid[I[t * 3]]; q[1] = pid[I[t * 3 + 1]]; q[2] = pid[I[t * 3 + 2]]; if (q[0] == b || q[1] == b || q[2] == b) continue; const k = q[0] == a ? 0 : q[1] == a ? 1 : 2; if (!to.has(I[t * 3 + k])) { ok = false; break; } norm(q[0], q[1], q[2]); const x = fn[0], y = fn[1], z = fn[2]; q[k] = b; if (norm(q[0], q[1], q[2]) < 1e-12 * R * R || x * fn[0] + y * fn[1] + z * fn[2] < .35) { ok = false; break; } }
    if (!ok) continue; worst = Math.max(worst, e); const near = new Set();
    for (const t of of[a]) { q[0] = pid[I[t * 3]]; q[1] = pid[I[t * 3 + 1]]; q[2] = pid[I[t * 3 + 2]]; if (q[0] == b || q[1] == b || q[2] == b) { live[t] = 0; left--; for (const i of q) if (i != a) of[i].delete(t); } else { const k = q[0] == a ? 0 : q[1] == a ? 1 : 2; I[t * 3 + k] = to.get(I[t * 3 + k]); of[b].add(t); } }
    of[a].clear(); for (let i = 0; i < 11; i++) Q[b][i] += Q[a][i]; stamp[b]++; stamp[a]++; for (const t of of[b]) for (let k = 0; k < 3; k++) { const i = pid[I[t * 3 + k]]; if (i != b) near.add(i); } for (const i of near) { push(b, i); push(i, b); }
  }
  const idx = []; for (let t = 0; t < T; t++) if (live[t]) idx.push(I[t * 3], I[t * 3 + 1], I[t * 3 + 2]); return { idx, err: Math.sqrt(worst) };
}
/** Bağlı parçalar (yapraklar) */
function pieces(g) {
  const n = g.attributes.position.count, I = g.index.array, up = new Int32Array(n).map((_, i) => i), root = i => { while (up[i] != i) i = up[i] = up[up[i]]; return i; };
  // dikişte ayrılmış ama aynı noktada duran köşeler tek parçadır (yoksa gemi gibi katı modeller yaprak sanılır)
  const P = g.attributes.position, key = table(n), at = [], did = new Uint8Array(n); for (const i of I) { if (did[i]) continue; did[i] = 1; const c = key(Math.round(P.getX(i) * 1e4), Math.round(P.getY(i) * 1e4), Math.round(P.getZ(i) * 1e4)); if (c == at.length) at.push(i); else up[root(i)] = root(at[c]); }
  for (let i = 0; i < I.length; i += 3) { const a = root(I[i]); up[root(I[i + 1])] = a; up[root(I[i + 2])] = a; }
  const m = [], of = new Int32Array(n).fill(-1); for (let i = 0; i < I.length; i += 3) { const r = root(I[i]); let l = m[of[r]]; if (!l) { of[r] = m.length; m.push(l = []); } l.push(I[i], I[i + 1], I[i + 2]); } return m;
}
/** Boyuna bölünmüş yaprak şeridini tek dörtgene indirir: sınırdaki en keskin dört köşe kalır, yaprağın yeri ve boyu değişmez. Şerit değilse olduğu gibi döner */
function flatten(p, l) {
  if (l.length < 12 || l.length > 18) return l; const next = new Map(), key = (a, b) => a + '_' + b, E = new Set(); for (let i = 0; i < l.length; i += 3) for (let k = 0; k < 3; k++) E.add(key(l[i + k], l[i + (k + 1) % 3]));
  for (let i = 0; i < l.length; i += 3) for (let k = 0; k < 3; k++) { const a = l[i + k], b = l[i + (k + 1) % 3]; if (E.has(key(b, a))) continue; if (next.has(a)) return l; next.set(a, b); }
  const s = l.find(v => next.has(v)), C = []; let v = s; do { C.push(v); v = next.get(v); } while (v !== undefined && v != s && C.length < 20); if (v != s || C.length < 5 || C.length != next.size || C.length != l.length / 3 + 2) return l;
  const n = C.length, turn = C.map((c, i) => { const a = C[(i + n - 1) % n] * 3, b = c * 3, d = C[(i + 1) % n] * 3, u = [0, 1, 2].map(k => p[b + k] - p[a + k]), w = [0, 1, 2].map(k => p[d + k] - p[b + k]); return [(u[0] * w[0] + u[1] * w[1] + u[2] * w[2]) / (Math.hypot(...u) * Math.hypot(...w) || 1e-30), i]; });
  const [a, b, c, d] = turn.sort((x, y) => x[0] - y[0]).slice(0, 4).map(t => t[1]).sort((x, y) => x - y).map(i => C[i]); return [a, b, c, a, c, d];
}
/** Yaprakları önce düzleştirir; yetmezse bir bölümünü atar, kalanları büyütür: uzaktan aynı doluluk */
function thin(p, L, frac) {
  const all = L, half = frac == .5; let T = 0, F = 0; if (frac <= .5) L = L.map(l => { const f = flatten(p, l); T += l.length; F += f.length; return f; }); if (F) frac = Math.min(1, frac * T / F);
  if (F && F < T * .8) { // dıştaki yaprak önce çizilsin, arkasında kalan boşuna boyanmasın
    const c = [0, 0, 0]; let n = 0; for (const l of L) { for (let k = 0; k < 3; k++) c[k] += p[l[0] * 3 + k]; n++; } const far = l => Math.hypot(p[l[0] * 3] - c[0] / n, p[l[0] * 3 + 1] - c[1] / n, p[l[0] * 3 + 2] - c[2] / n); L = L.map(l => [far(l), l]).sort((a, b) => b[0] - a[0]).map(a => a[1]);
  } else if (half) { frac = 1; L = all; } // ince dallar ilk basamakta aynen kalır
  const pos = Float32Array.from(p), idx = [], grow = Math.min(frac < .15 ? 2.4 : 1.75, Math.sqrt(1 / frac)); let acc = 1e-6;
  for (const l of L) {
    acc += frac; if (acc < 1) continue; acc--; const V = new Set(l), c = [0, 0, 0]; for (const i of V) { c[0] += pos[i * 3]; c[1] += pos[i * 3 + 1]; c[2] += pos[i * 3 + 2]; }
    for (const i of V) for (let k = 0; k < 3; k++) { const m = c[k] / V.size, v = pos[i * 3 + k]; pos[i * 3 + k] = m + (v - m) * grow; } for (const i of l) idx.push(i);
  }
  return { thin: true, pos, idx: Uint32Array.from(idx) };
}
const view = a => a && { count: a.length / 3, getX: i => a[i * 3], getY: i => a[i * 3 + 1], getZ: i => a[i * 3 + 2] };
/** @param d { p, n: köşe ve normaller (çift duyarlı), i: üçgenler, r: yarıçap }  @returns yaprakta { thin, pos, idx }, yüzeyde { idx, err } */
export function reduce(d, frac) {
  const g = { attributes: { position: view(d.p), normal: view(d.n) }, index: { array: d.i }, boundingSphere: { radius: d.r } }, T = d.i.length, L = pieces(g);
  if (L.length > 60 && T / 3 / L.length < 9) return thin(d.p, L, frac); const r = collapse(g, T / 3 * frac); return { idx: Uint32Array.from(r.idx), err: r.err };
}
