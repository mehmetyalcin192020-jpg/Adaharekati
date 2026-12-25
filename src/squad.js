/* Hikâye düşmanları: sayısı baştan belli gruplar, yalnızca oyuncu yürüdükçe gelir. Yol bulma, siper arkasında tutunma ve kalınan yerden sürdürme */
import * as THREE from 'three';
import { clamp, rand } from './utils.js';
import { G, P } from './state.js';
import { scene, camera, LOW } from './scene.js';
import { spawn, canSee, ray } from './enemies.js';
import { brain } from './tactics.js';

const D = .4, H = 80, M = H * 2 + 1; // ızgara adımı (m), yarı ve tam genişlik (hücre)
const LEAD = 46, CAP = LOW ? 6 : 10, WALK = 8; // grup kaç metre kala gelir; aynı anda en çok düşman; iki grup arasında yürünmesi gereken yol (m)
const NB = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]], DOWN = new THREE.Vector3(0, -1, 0), A = new THREE.Vector3(), Q = {}, Q2 = {};
/** mekândaki toplam düşman */
export const total = i => 56 + i * 6;

export class Squad {
  constructor(W, S) { this.M = M; this.D = D; this.W = W; this.S = S; this.id = W.L.id; this.total = total(this.id); this.diff = 1 + this.id * .05; this.nav(); this.plan(); this.reset(); }

  /* ---------- yürünebilir alan ---------- */
  nav() {
    const W = this.W, N = this.N = Math.floor(W.len / D), free = this.free = new Uint8Array(N * M), top = this.top = new Uint8Array(N * M), dk = this.dk = new Float32Array(N * M), yy = this.yy = new Float32Array(N * M).fill(NaN), q = {}; // dk: peron ve köprünün zeminden, yy: çevrelerindeki yüzeyin mutlak yüksekliği
    for (let a = 0; a < N; a++) { const s = a * D, [e0, e1] = W.lim(s), decks = W.decks.some(d => s >= d.s0 - 1.5 && s <= d.s1 + 1.5); for (let k = 0; k < M; k++) { const l = (k - H) * D; if (l < e0 + .5 || l > e1 - .5) { if (!W.rooms.length || !W.roomAt(s, l, -.2, 3.2)) continue; } free[a * M + k] = 1; if (decks) { const j = a * M + k; dk[j] = W.deck(s, l); yy[j] = W.h(s, l) + dk[j]; } } }
    for (const c of W.col) {
      const p = W.path.project(c.x, c.z, c.s, q), cs = p.s, cl = p.l, R = (c.hx ? Math.hypot(c.hx, c.hz) : c.r) + .5;
      for (let a = Math.max(0, Math.floor((cs - R) / D)); a <= Math.min(N - 1, (cs + R) / D); a++) for (let k = Math.max(0, Math.floor((cl - R) / D) + H); k <= Math.min(M - 1, Math.ceil((cl + R) / D) + H); k++) {
        const j = a * M + k, up = c.tall - dk[j]; if (up <= .02 || up < .3 && !dk[j]) continue; const w = W.path.at(a * D, (k - H) * D, Q2), dx = w.x - c.x, dz = w.z - c.z; let d;
        if (c.hx) d = Math.hypot(Math.max(0, Math.abs(dx * c.c - dz * c.n) - c.hx), Math.max(0, Math.abs(dx * c.n + dz * c.c) - c.hz)); else d = Math.hypot(dx, dz) - c.r;
        if (d < .48) { free[j] = 0; if (d < .25) top[j] = Math.max(top[j], Math.min(250, up * 50)); }
      }
    }
    /* baştan yürüyerek varılabilen hücreler */
    const seen = this.ok = new Uint8Array(N * M), que = this.que = new Int32Array(N * M); let n = 0; for (let k = 0; k < M; k++) { const j = Math.floor(2 / D) * M + k; if (free[j] && Math.abs(k - H) < 5) { seen[j] = 1; que[n++] = j; } }
    for (let h = 0; h < n; h++) { const j = que[h], a = j / M | 0, k = j % M; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && !seen[o]) { seen[o] = 1; que[n++] = o; } } }
    /* siper: 1 alçak (üstünden ateş edilir), 2 yüksek; oyuncunun geldiği yönde */
    const cov = this.cov = new Uint8Array(N * M); for (let j = 4 * M; j < N * M; j++) if (seen[j]) { let t = 0; for (let i = 1; i < 5; i++) t = Math.max(t, top[j - i * M]); cov[j] = t > 80 ? 2 : t > 36 ? 1 : 0; }
    const rm = this.rm = new Uint8Array(N * M); for (let j = 0; j < N * M; j++) if (seen[j] && W.roomAt((j / M | 0) * D, (j % M - H) * D, -.3)) rm[j] = 1; // bina içi
    this.dist = new Int16Array(N * M).fill(-1); this.f0 = this.f1 = 0; this.fc = -1; this.fT = 0;
  }
  /** (a, k) hücresinden (x, y) yönündeki komşuya geçilebiliyorsa komşunun sırası, yoksa -1 */
  go(j, a, k, x, y) {
    const A = a + x, B = k + y; if (A < 0 || A >= this.N || B < 0 || B >= M) return -1; const o = A * M + B, f = this.free; if (!f[o] || Math.abs(this.yy[o] - this.yy[j]) > .95) return -1;
    return x && y && !(f[a * M + B] && f[A * M + k]) ? -1 : o;
  }
  cellOf(e) { return this.near(this.cell(e.at.s, e.at.l)); }
  player() { const p = this.W.path.project(camera.position.x, camera.position.z, this.S.s, Q); return this.near(this.cell(p.s, p.l)); }
  at(x, z) { const p = this.W.path.project(x, z, this.S.s, Q); return this.near(this.cell(p.s, p.l)); }
  xz(j, o) { const s = (j / M | 0) * D, l = (j % M - H) * D; this.W.path.at(s, l, o); o.y = this.W.h(s, l) + this.dk[j]; return o; }
  cell(s, l) { const a = clamp(Math.round(s / D), 0, this.N - 1), k = clamp(Math.round(l / D) + H, 0, M - 1); return a * M + k; }
  /** en yakın yürünebilir hücre */
  near(j) { if (this.ok[j]) return j; const a = j / M | 0, k = j % M; for (let r = 1; r < 9; r++) for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) { if (Math.max(Math.abs(x), Math.abs(y)) != r) continue; const p = a + x, q = k + y; if (p >= 0 && p < this.N && q >= 0 && q < M && this.ok[p * M + q]) return p * M + q; } return -1; }
  /** oyuncuya giden yolun uzaklık haritası, çevredeki 140 metrede */
  flow() {
    const p = this.W.path.project(camera.position.x, camera.position.z, this.S.s, Q), c = this.near(this.cell(p.s, p.l)); if (c < 0 || c == this.fc) return; this.fc = c;
    const { dist, que } = this; dist.fill(-1, this.f0, this.f1); const a0 = c / M | 0, lo = Math.max(0, a0 - 170), hi = Math.min(this.N, a0 + 180); this.f0 = lo * M; this.f1 = hi * M; let n = 1; que[0] = c; dist[c] = 0;
    for (let h = 0; h < n; h++) { const j = que[h], a = j / M | 0, k = j % M; for (const [x, y] of NB) { if (a + x < lo || a + x >= hi) continue; const o = this.go(j, a, k, x, y); if (o >= 0 && dist[o] < 0) { dist[o] = dist[j] + 1; que[n++] = o; } } }
  }
  /** oyuncuya doğru sıradaki adım: out.x, out.z birim yön. @returns yol var mı */
  toward(e, out) {
    let j = this.near(this.cell(e.at.s, e.at.l)); if (j < 0 || this.dist[j] < 0) return false; for (let i = 0; i < 4 && this.dist[j] > 0; i++) { const a = j / M | 0, k = j % M; let b = j; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && this.dist[o] >= 0 && this.dist[o] < this.dist[b]) b = o; } if (b == j) break; j = b; }
    const p = this.W.path.at((j / M | 0) * D, (j % M - H) * D, Q), dx = p.x - e.g.position.x, dz = p.z - e.g.position.z, d = Math.hypot(dx, dz); if (d < .05) return false; out.x = dx / d; out.z = dz / d; return true;
  }

  /* ---------- gruplar ---------- */
  /** toplamı yola dağıtır; sonraki gruplar daha kalabalık ve daha karışık. Her açılışta aynı */
  plan() {
    let sd = 77 + this.id * 131; const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; };
    const n = Math.round(this.total / 4), a = 72, b = this.W.len - 24, size = Array(n).fill(2); for (let left = this.total - 2 * n; left > 0;) { const i = Math.min(n - 1, Math.pow(rnd(), .7) * n | 0); if (size[i] < 6) { size[i]++; left--; } }
    const pos = size.map((_, i) => a + (b - a) * i / (n - 1) + (i && i < n - 1 ? (rnd() - .5) * 26 : 0)); // yakınında bina olan grup, binanın çevresine alınır
    for (const r of this.W.rooms) { let k = -1; for (let i = 0; i < n - 1; i++) if (Math.abs(pos[i] - r.s) < 40 && (k < 0 || Math.abs(pos[i] - r.s) < Math.abs(pos[k] - r.s)) && r.s > 66) k = i; if (k >= 0) pos[k] = r.s - 2; } pos.sort((x, y) => x - y);
    this.groups = size.map((m, i) => {
      const f = i / (n - 1), last = i == n - 1, s = pos[i], T = []; if (last && this.id == 9) T.push('boss'); else if (last || i > 1 && i % 4 == 3 && (this.id || f > .5)) T.push('heavy');
      if (last && this.id > 5 && T.length < m) T.push('heavy'); let r = 0; while (T.length < m) { const run = rnd() < .36 && r < m / 2; if (run) r++; T.push(run ? 'rusher' : 'gunner'); } return { s, at: s - LEAD, all: T };
    });
  }
  reset() { this.kills = 0; this.walk = WALK; this.far = 0; this.wait = []; this.hunt = false; this.last = null; this.save = null; this.zones = new Set(); for (const g of this.groups) g.left = [...g.all]; }
  /** henüz ölmemiş düşman sayısı (gelmemişler dahil) */
  get left() { return this.total - this.kills; }
  /** ölmeyen düşmanlar sıraya döner, oyuncu son güvenli noktaya */
  retry() {
    for (const e of G.enemies) if (!e.dead) { e.group.left.push(e.type); scene.remove(e.g); e.body.dispose(); } G.enemies = G.enemies.filter(e => e.dead); for (const [g, t] of this.wait) g.left.push(t); this.wait = [];
    this.walk = 0; this.last = null; this.hunt = false; this.far = this.save?.s ?? 0; return this.save;
  }
  tick(dt) {
    const c = camera.position, live = G.enemies.filter(e => !e.dead), S = this.S, was = this.last; const step = was ? Math.hypot(c.x - was.x, c.z - was.z) : 0; this.last = { x: c.x, z: c.z }; this.walk += step; this.far = Math.max(this.far, S.s);
    if (!live.length && !this.wait.length && !P.air) this.save = { s: S.s, x: c.x, y: P.y, z: c.z, yaw: P.yaw };
    /* yeni grup: oyuncu yürüyor, noktaya geldi ve yer var */
    if (step > .004 && this.walk >= WALK && !this.wait.length) { const g = this.groups.find(g => g.left.length); if (g && this.far >= g.at && (!live.length || live.length + g.left.length <= CAP)) { this.wait = g.left.map(t => [g, t]); g.left = []; this.walk = 0; this.used = []; } }
    if (this.wait.length) { const [g, t] = this.wait.shift(), at = this.place(t, g.s); spawn(t, this.diff, at); const e = G.enemies.at(-1); e.group = g; }
    if ((this.fT -= dt) < 0 && live.length) { this.fT = .3; this.flow(); }
    for (const e of live) if (S.s - e.at.s > 72 && step > 0) { this.used = []; const p = this.place(e.type, S.s - 46); e.g.position.set(p.x, p.y, p.z); e.at = { s: p.s, l: p.l }; e.floors = null; brain(e, e.reach); } // çok geride kalan, arkadan yetişir
  }
  /** Doğma yeri: c çevresinde, oyuncunun göremediği bir siper arkası */
  place(type, c) {
    const W = this.W, ps = this.S.s, cam = camera.position, ev = type == 'boss' ? -3 : Math.random() < .65 ? 1.4 : -.4; // yakında bina varsa üçte ikisi oradan çıkar
    if (c > ps) c = Math.min(Math.max(c, ps + 38), W.len - 14); if (Math.abs(c - ps) < 26) c = ps > 60 ? ps - 40 : ps + 40;
    const lo = Math.max(3, c - 12), hi = Math.min(W.len - 2, c + 20), list = []; for (let a = Math.ceil(lo / D); a < hi / D; a++) for (let k = 0; k < M; k++) { const j = a * M + k; if (!this.ok[j]) continue; const v = this.cov[j], r = Math.random() + (this.rm[j] ? ev : 0); if (!v && r > .12 && !(this.rm[j] && r > ev + .7)) continue; list.push([j, r + (v == 1 ? 2 : v == 2 ? 1 : 0)]); }
    list.sort((x, y) => y[1] - x[1]); let best = null, bs = -1, n = 0;
    for (const [j] of list) {
      const s = (j / M | 0) * D, l = (j % M - H) * D, p = W.path.at(s, l, Q), d = Math.hypot(p.x - cam.x, p.z - cam.z); if (d < 24 || this.used.some(u => Math.hypot(u.x - p.x, u.z - p.z) < 2.2)) continue;
      const y = W.h(s, l) + this.dk[j], o = { s, l, x: p.x, y, z: p.z }; if (!canSee(cam, A.set(o.x, y + 1.05, o.z))) { best = o; break; } const a = Math.atan2(-(p.x - cam.x), -(p.z - cam.z)) - P.yaw, off = Math.cos(a) < .3 ? 100 : 0; if (d + off > bs) { bs = d + off; best = o; } if (++n > 32) break;
    }
    if (!best) { const j = this.near(this.cell(c, 0)), s = (j / M | 0) * D, l = (j % M - H) * D, p = W.path.at(s, l, Q); best = { s, l, x: p.x, y: W.h(s, l) + this.dk[j], z: p.z }; } this.used.push(best); return best;
  }

  /* ---------- davranış ---------- */
  init(e, at) { Object.assign(e, { at: { s: at.s, l: at.l }, floors: null, fy: 0, yT: 0 }); e.g.position.y = at.y; }
  /** yürüdükten sonra: ayağı yere bas, lamba ışığını al */
  settle(e, dt) {
    const p = e.g.position, W = this.W;
    const q = W.path.project(p.x, p.z, e.at.s, e.at); if ((e.yT -= dt) < 0) {
      e.yT = .1; const h = W.h(q.s, q.l), y0 = h + W.deck(q.s, q.l); if (!e.floors || Math.abs(e.floors.s - q.s) > 2) { e.floors = this.near3(q.s); }
      ray.set(A.set(p.x, y0 + .6, p.z), DOWN); ray.far = Math.max(.65, y0 + .6 - h); const f = ray.intersectObjects(e.floors.l, false)[0]?.point.y ?? -99; e.fy = Math.max(h, f, y0 - .1); e.body.light(W, p, q.s);
    }
    p.y += clamp(e.fy - p.y, -7 * dt, 5 * dt);
  }
  /** s çevresindeki basılabilir yüzeyler */
  near3(s) { const S = this.W.sol, l = []; let a = 0, b = S.length; while (a < b) { const m = a + b >> 1; S[m].s < s - 40 ? a = m + 1 : b = m; } for (; a < S.length && S[a].s < s + 40; a++) { const e = S[a]; if (!e.o.userData.ground && Math.abs(e.s - s) < 4 + e.r) l.push(e.o); } return { s, l }; }
}
