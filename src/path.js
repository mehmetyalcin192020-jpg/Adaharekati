/* Hikâye mekânlarının omurgası: (s, l) koordinatları. s: yol boyunca metre, l: yolun sağına doğru metre */
const D2 = Math.PI / 180;
export class Path {
  /** @param turns [[düz metre, dönüş açısı°], ...]  @param len toplam uzunluk  @param R dönüş yarıçapı  @param o başlangıç yeri ve yönü { x, z, a } */
  constructor(turns, len, R = 88, o = null) {
    const n = this.n = Math.ceil(len) + 61, k = new Float32Array(n), q = new Float32Array(n); let i = 0; // k: metre başına dönüş
    for (const [d, a] of turns) { i += d; const m = Math.round(Math.abs(a) * D2 * R); for (let j = 0; j < m && i < n; j++) k[i++] = a * D2 / m; }
    const W = 14; for (let j = 0; j < n; j++) { let t = 0; for (let o = -W; o <= W; o++) t += k[Math.min(n - 1, Math.max(0, j + o))]; q[j] = t / (2 * W + 1); } // virajlara yumuşak giriş
    this.len = len; this.X = new Float32Array(n); this.Z = new Float32Array(n); this.A = new Float32Array(n); let x = o?.x ?? 0, z = o?.z ?? 0, a = o?.a ?? 0;
    for (let j = 0; j < n; j++) { this.X[j] = x; this.Z[j] = z; this.A[j] = a; a += q[j]; x -= Math.sin(a); z -= Math.cos(a); }
  }
  /** (s, l) noktasının dünyadaki yeri ve yönü; a = 0 iken ileri -z */
  at(s, l = 0, o = {}) {
    const m = this.n - 2, c = Math.max(0, Math.min(m, s)), i = Math.min(m, c | 0), f = c - i, e = s - c, A = this.A; const a = o.a = A[i] + (A[i + 1] - A[i]) * f, sa = Math.sin(a), ca = Math.cos(a);
    o.x = this.X[i] + (this.X[i + 1] - this.X[i]) * f + l * ca - e * sa; o.z = this.Z[i] + (this.Z[i + 1] - this.Z[i]) * f - l * sa - e * ca; return o;
  }
  /** dünya noktası -> { s, l }; hint: yakındaki bir s */
  project(x, z, hint, o = {}) {
    let s = hint; for (let k = 0; k < 7; k++) { const p = this.at(s, 0, T), dx = x - p.x, dz = z - p.z, f = -dx * Math.sin(p.a) - dz * Math.cos(p.a); s += f; o.l = dx * Math.cos(p.a) - dz * Math.sin(p.a); if (Math.abs(f) < .01) break; } o.s = s; return o;
  }
}
const T = {};
