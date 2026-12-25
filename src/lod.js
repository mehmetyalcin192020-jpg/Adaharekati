// Uzak kopyalar: çok üçgenli türlerin sade hâlleri (yükleme sırasında bir kez hesaplanır)
import * as THREE from 'three';

const memo = new WeakMap();

/** Izgara birleştirme: aynı hücredeki tepeler tek noktada toplanır. Doku dikişleri bozulmasın diye uv ayrı tutulur */
function weld(g, cell) {
  const P = g.attributes.position, U = g.attributes.uv, I = g.index.array, n = P.count, at = new Map(), cl = new Int32Array(n), sum = [], keys = new Map(), to = new Int32Array(n), pick = [], home = [];
  for (let i = 0; i < n; i++) {
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = Math.round(x / cell) + ',' + Math.round(y / cell) + ',' + Math.round(z / cell);
    let c = at.get(k); if (c === undefined) { at.set(k, c = sum.length); sum.push([0, 0, 0, 0]); } const q = sum[c]; q[0] += x; q[1] += y; q[2] += z; q[3]++; cl[i] = c;
    const u = U ? c + '|' + Math.floor(U.getX(i) * 14) + ',' + Math.floor(U.getY(i) * 14) : c; let v = keys.get(u); if (v === undefined) { keys.set(u, v = pick.length); pick.push(i); home.push(c); } to[i] = v;
  }
  const idx = []; for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2]; if (cl[a] != cl[b] && cl[b] != cl[c] && cl[a] != cl[c]) idx.push(to[a], to[b], to[c]); }
  return { idx, build() { const o = copy(g, pick); pick.forEach((_, i) => { const q = sum[home[i]]; o.attributes.position.setXYZ(i, q[0] / q[3], q[1] / q[3], q[2] / q[3]); }); o.setIndex(idx); return o; } };
}
function copy(g, pick) {
  const o = new THREE.BufferGeometry();
  for (const n in g.attributes) { const a = g.attributes[n], w = a.itemSize, get = ['getX', 'getY', 'getZ', 'getW'], d = new Float32Array(pick.length * w); for (let i = 0; i < pick.length; i++) for (let c = 0; c < w; c++) d[i * w + c] = a[get[c]](pick[i]); o.setAttribute(n, new THREE.BufferAttribute(d, w)); }
  return o;
}
/** Bağlı parçalar (yapraklar) */
function pieces(g) {
  const n = g.attributes.position.count, I = g.index.array, up = new Int32Array(n).map((_, i) => i), root = i => { while (up[i] != i) i = up[i] = up[up[i]]; return i; };
  for (let i = 0; i < I.length; i += 3) { const a = root(I[i]); up[root(I[i + 1])] = a; up[root(I[i + 2])] = a; }
  const m = new Map(); for (let i = 0; i < I.length; i += 3) { const r = root(I[i]); let l = m.get(r); if (!l) m.set(r, l = []); l.push(I[i], I[i + 1], I[i + 2]); } return [...m.values()];
}
/** Yaprakların bir bölümünü atar, kalanları büyütür: uzaktan aynı doluluk */
function thin(g, L, frac) {
  const o = copy(g, Array.from({ length: g.attributes.position.count }, (_, i) => i)), P = o.attributes.position, idx = [], grow = Math.min(1.75, Math.sqrt(1 / frac)); let acc = 0;
  for (const l of L) {
    acc += frac; if (acc < 1) continue; acc--; const V = new Set(l), c = [0, 0, 0]; for (const i of V) { c[0] += P.getX(i); c[1] += P.getY(i); c[2] += P.getZ(i); }
    for (const i of V) P.setXYZ(i, ...[P.getX(i), P.getY(i), P.getZ(i)].map((v, k) => { const m = c[k] / V.size; return m + (v - m) * grow; })); idx.push(...l);
  }
  o.setIndex(idx); return o;
}
/** g'nin yaklaşık frac oranında üçgenli kopyası */
export function simple(g, frac) {
  let m = memo.get(g); if (!m) memo.set(g, m = {}); if (m[frac]) return m[frac]; const T = g.index.count, L = pieces(g); let o;
  if (L.length > 60 && T / 3 / L.length < 14) o = thin(g, L, frac);
  else {
    g.boundingSphere ?? g.computeBoundingSphere(); let a = 0, b = g.boundingSphere.radius * .5, best = null;
    for (let i = 0; i < 8; i++) { const c = (a + b) / 2, w = weld(g, c); if (w.idx.length > T * frac) a = c; else { b = c; best = w; } } o = best && best.idx.length ? best.build() : g;
  }
  o.boundingSphere = g.boundingSphere; return m[frac] = o;
}
