/* Görüş ışını: "arada bir şey var mı" sorusuna hızlı yanıt. Her geometri için ilk kullanımda bir kutu ağacı kurulur; ilk çarpmada durulur */
import * as THREE from 'three';

const TREES = new WeakMap(), INFO = new WeakMap(), LEAF = 6, stack = new Int32Array(64), V = new THREE.Vector3(), W = new THREE.Vector3();

/** düğüm: 6 sayılık kutu + [ilk üçgen ya da sağ çocuk, üçgen sayısı (0: dal)]; sol çocuk hep bir sonraki düğüm */
function build(geo) {
  const P = geo.attributes.position, I = geo.index, n = (I ? I.count : P.count) / 3 | 0, raw = new Float32Array(n * 9), C = new Float32Array(n * 3), ord = new Uint32Array(n);
  for (let t = 0; t < n; t++) { ord[t] = t; for (let v = 0; v < 3; v++) { const i = I ? I.getX(t * 3 + v) : t * 3 + v, x = P.getX(i), y = P.getY(i), z = P.getZ(i); raw.set([x, y, z], t * 9 + v * 3); C[t * 3] += x; C[t * 3 + 1] += y; C[t * 3 + 2] += z; } }
  const box = [], meta = [];
  const node = (a, b) => {
    const id = meta.length / 2, B = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], K = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = a; i < b; i++) { const t = ord[i]; for (let q = 0; q < 9; q++) { const v = raw[t * 9 + q], x = q % 3; if (v < B[x]) B[x] = v; if (v > B[x + 3]) B[x + 3] = v; } for (let x = 0; x < 3; x++) { const v = C[t * 3 + x]; if (v < K[x]) K[x] = v; if (v > K[x + 3]) K[x + 3] = v; } }
    box.push(...B); meta.push(a, b - a); if (b - a <= LEAF) return; const s = [K[3] - K[0], K[4] - K[1], K[5] - K[2]], x = s[0] > s[1] ? s[0] > s[2] ? 0 : 2 : s[1] > s[2] ? 1 : 2, m = (a + b) >> 1; if (s[x] <= 0) return;
    ord.subarray(a, b).sort((p, q) => C[p * 3 + x] - C[q * 3 + x]); meta[id * 2 + 1] = 0; node(a, m); meta[id * 2] = meta.length / 2; node(m, b);
  };
  if (n) node(0, n); const tri = new Float32Array(n * 9); for (let i = 0; i < n; i++) tri.set(raw.subarray(ord[i] * 9, ord[i] * 9 + 9), i * 9); return { box: new Float32Array(box), meta: new Uint32Array(meta), tri, n };
}
/** o + d * t (0 < t < 1) doğru parçası ağaçtaki bir üçgeni kesiyor mu; two: arka yüzler de sayılır */
function hit({ box, meta, tri, n }, ox, oy, oz, dx, dy, dz, two) {
  if (!n) return false; let sp = 0; stack[sp++] = 0; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
  while (sp) {
    const k = stack[--sp], b = k * 6; let a0 = (box[b] - ox) * ix, a1 = (box[b + 3] - ox) * ix, lo = Math.min(a0, a1), hi = Math.max(a0, a1); a0 = (box[b + 1] - oy) * iy; a1 = (box[b + 4] - oy) * iy; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1)); a0 = (box[b + 2] - oz) * iz; a1 = (box[b + 5] - oz) * iz; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1));
    if (hi < lo - 1e-6 || hi < 0 || lo > 1) continue; const c = meta[k * 2 + 1]; if (!c) { stack[sp++] = meta[k * 2]; stack[sp++] = k + 1; continue; }
    for (let i = meta[k * 2] * 9, e = i + c * 9; i < e; i += 9) {
      const x = tri[i], y = tri[i + 1], z = tri[i + 2], ux = tri[i + 3] - x, uy = tri[i + 4] - y, uz = tri[i + 5] - z, vx = tri[i + 6] - x, vy = tri[i + 7] - y, vz = tri[i + 8] - z, px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if (two ? det == 0 : det <= 0) continue;
      const f = 1 / det, tx = ox - x, ty = oy - y, tz = oz - z, u = (tx * px + ty * py + tz * pz) * f; if (u < 0 || u > 1) continue; const qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux, v = (dx * qx + dy * qy + dz * qz) * f; if (v < 0 || u + v > 1) continue; const t = (vx * qx + vy * qy + vz * qz) * f; if (t >= 0 && t <= 1) return true;
    }
  }
  return false;
}
/** from ile to arasında, durağan nesnelerden biri var mı */
export function blocked(list, from, to) {
  const dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z, L2 = dx * dx + dy * dy + dz * dz || 1e-9;
  for (const o of list) {
    let f = INFO.get(o); if (!f) { const g = o.geometry; g.boundingSphere ?? g.computeBoundingSphere(); const s = g.boundingSphere.clone().applyMatrix4(o.matrixWorld), m = o.matrixWorld; INFO.set(o, f = { x: s.center.x, y: s.center.y, z: s.center.z, r: s.radius * s.radius, inv: m.clone().invert(), two: o.material.side == THREE.DoubleSide, flip: m.determinant() < 0 }); }
    const x = f.x - from.x, y = f.y - from.y, z = f.z - from.z, t = Math.max(0, Math.min(1, (x * dx + y * dy + z * dz) / L2)), a = x - dx * t, b = y - dy * t, c = z - dz * t; if (a * a + b * b + c * c > f.r) continue;
    let T = TREES.get(o.geometry); if (!T) TREES.set(o.geometry, T = build(o.geometry)); V.copy(from).applyMatrix4(f.inv); W.copy(to).applyMatrix4(f.inv).sub(V); if (hit(T, V.x, V.y, V.z, W.x, W.y, W.z, f.two || f.flip)) return true;
  }
  return false;
}
