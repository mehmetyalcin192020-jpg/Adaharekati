/* Yol bulmanın ortak kısmı: oyuncuya giden uzaklık haritası ve sıradaki adım. Hücre sırası j = kat * P + a * M + k */
export const NB = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
const Q = {};
export class Nav {
  /** hücrenin (a, k) yeri */
  ak(j) { const q = j % this.P; Q.a = q / this.M | 0; Q.k = q % this.M; return Q; }
  player() { return this.oyuncu().j; }
  /** oyuncuya giden yolun uzaklık haritası */
  flow() {
    const c = this.player(); if (c < 0 || c == this.fc) return; this.fc = c; const { dist, que, P, M } = this; dist.fill(-1); let n = 1; que[0] = c; dist[c] = 0;
    for (let h = 0; h < n; h++) { const j = que[h], q = j % P, a = q / M | 0, k = q % M; if (dist[j] > 420) continue; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && dist[o] < 0) { dist[o] = dist[j] + 1; que[n++] = o; } } }
  }
  /** oyuncuya doğru sıradaki adım: out.x, out.z birim yön. @returns yol var mı */
  toward(e, out) {
    let j = this.cellOf(e); if (j < 0 || this.dist[j] < 0) return false; for (let i = 0; i < 3 && this.dist[j] > 0; i++) { const q = j % this.P, a = q / this.M | 0, k = q % this.M; let b = j; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && this.dist[o] >= 0 && this.dist[o] < this.dist[b]) b = o; } if (b == j) break; j = b; }
    const p = this.xz(j, {}), dx = p.x - e.g.position.x, dz = p.z - e.g.position.z, d = Math.hypot(dx, dz); if (d < .05) return false; out.x = dx / d; out.z = dz / d; return true;
  }
}
