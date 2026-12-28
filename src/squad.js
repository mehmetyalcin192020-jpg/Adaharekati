/* Hikâye düşmanları: sayısı baştan belli gruplar, bölge bölge, yalnızca oyuncu yürüdükçe gelir. Dış alanın yol ağı burada, binaların katlı ağı ana.js'te */
import * as THREE from 'three';
import { clamp, rand } from './utils.js';
import { G, P } from './state.js';
import { camera, LOW } from './scene.js';
import { spawn, canSee } from './enemies.js';
import { cast } from './bvh.js';
import { brain } from './tactics.js';
import { Nav, NB } from './nav.js';

const D = .4, H = 80, M = H * 2 + 1; // ızgara adımı (m), yarı ve tam genişlik (hücre)
const LEAD = 46, CAP = LOW ? 6 : 10, WALK = 8; // grup kaç metre kala gelir; aynı anda en çok düşman; iki grup arasında yürünmesi gereken yol (m)
const DOWN = new THREE.Vector3(0, -1, 0), A = new THREE.Vector3(), Q = {}, Q2 = {};
/** mekândaki toplam düşman */
export const total = i => 56 + i * 6;

/** bir bölgenin düşman payı: üç dış alan ve üç bina */
const PAY = [.2, .125, .19, .135, .2, .15];
export const pay = i => { const T = total(i), l = PAY.map(p => Math.round(T * p)); l[4] += T - l.reduce((a, b) => a + b, 0); return l; };

/* ---------- dış alanın yol ağı: tek kat ---------- */
export class YolNav extends Nav {
  constructor(W, S) { super(); this.W = W; this.S = S; this.M = M; this.D = D; this.N = Math.floor(W.len / D); this.P = this.T = this.N * M; }
  *kur() {
    const W = this.W, N = this.N, free = this.free = new Uint8Array(N * M), top = this.top = new Uint8Array(N * M), dk = this.dk = new Float32Array(N * M), yy = this.yy = new Float32Array(N * M).fill(NaN), q = {}; // dk: peron ve köprünün zeminden, yy: çevrelerindeki yüzeyin mutlak yüksekliği
    for (let a = 0; a < N; a++) { if (a % 12 == 11) yield; const s = a * D, [e0, e1] = W.lim(s), decks = W.decks.some(d => s >= d.s0 - 1.5 && s <= d.s1 + 1.5); for (let k = 0; k < M; k++) { const l = (k - H) * D; if (l < e0 + .5 || l > e1 - .5) { if (!W.rooms.length || !W.roomAt(s, l, -.2, 3.2)) continue; } free[a * M + k] = 1; if (decks) { const j = a * M + k; dk[j] = W.deck(s, l); yy[j] = W.h(s, l) + dk[j]; } } }
    let say = 0; for (const c of W.col) {
      if (++say % 60 == 0) yield; const p = W.path.project(c.x, c.z, c.s, q), cs = p.s, cl = p.l, R = (c.hx ? Math.hypot(c.hx, c.hz) : c.r) + .5;
      for (let a = Math.max(0, Math.floor((cs - R) / D)); a <= Math.min(N - 1, (cs + R) / D); a++) for (let k = Math.max(0, Math.floor((cl - R) / D) + H); k <= Math.min(M - 1, Math.ceil((cl + R) / D) + H); k++) {
        const j = a * M + k, up = c.tall - dk[j]; if (up <= .02 || up < .3 && !dk[j]) continue; const w = W.path.at(a * D, (k - H) * D, Q2), dx = w.x - c.x, dz = w.z - c.z; let d;
        if (c.hx) d = Math.hypot(Math.max(0, Math.abs(dx * c.c - dz * c.n) - c.hx), Math.max(0, Math.abs(dx * c.n + dz * c.c) - c.hz)); else d = Math.hypot(dx, dz) - c.r;
        if (d < .48) { free[j] = 0; if (d < .25) top[j] = Math.max(top[j], Math.min(250, up * 50)); }
      }
    }
    /* baştan yürüyerek varılabilen hücreler */
    yield; const seen = this.ok = new Uint8Array(N * M), que = this.que = new Int32Array(N * M); let n = 0; for (let k = 0; k < M; k++) { const j = Math.floor((W.agBas ?? 3) / D) * M + k; if (free[j] && Math.abs(k - H) < 7) { seen[j] = 1; que[n++] = j; } }
    for (let h = 0; h < n; h++) { if (h % 6000 == 5999) yield; const j = que[h], a = j / M | 0, k = j % M; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && !seen[o]) { seen[o] = 1; que[n++] = o; } } }
    /* siper: 1 alçak (üstünden ateş edilir), 2 yüksek; oyuncunun geldiği yönde */
    yield; const cov = this.cov = new Uint8Array(N * M); for (let j = 4 * M; j < N * M; j++) if (seen[j]) { let t = 0; for (let i = 1; i < 5; i++) t = Math.max(t, top[j - i * M]); cov[j] = t > 80 ? 2 : t > 36 ? 1 : 0; }
    yield; const rm = this.rm = new Uint8Array(N * M); if (W.rooms.length) for (let j = 0; j < N * M; j++) { if (j % 20000 == 19999) yield; if (seen[j] && W.roomAt((j / M | 0) * D, (j % M - H) * D, -.3)) rm[j] = 1; } // bina içi
    this.dist = new Int16Array(N * M).fill(-1); this.fc = -1; this.sayi = n;
  }
  /** (a, k) hücresinden (x, y) yönündeki komşuya geçilebiliyorsa komşunun sırası, yoksa -1 */
  go(j, a, k, x, y) {
    const A = a + x, B = k + y; if (A < 0 || A >= this.N || B < 0 || B >= M) return -1; const o = A * M + B, f = this.free; if (!f[o] || Math.abs(this.yy[o] - this.yy[j]) > .95) return -1;
    return x && y && !(f[a * M + B] && f[A * M + k]) ? -1 : o;
  }
  cellOf(e) { return this.near(this.cell(e.at.s, e.at.l)); }
  oyuncu() { const p = this.W.path.project(camera.position.x, camera.position.z, this.S.s, Q), j = this.near(this.cell(p.s, p.l)); return { j, a: Math.round(p.s / D), k: Math.round(p.l / D) + H, ic: p.s < this.W.len }; }
  at(x, z) { const p = this.W.path.project(x, z, this.S.s, Q); return this.near(this.cell(p.s, p.l)); }
  xz(j, o) { const s = (j / M | 0) * D, l = (j % M - H) * D; this.W.path.at(s, l, o); o.y = this.W.h(s, l) + this.dk[j]; return o; }
  cell(s, l) { const a = clamp(Math.round(s / D), 0, this.N - 1), k = clamp(Math.round(l / D) + H, 0, M - 1); return a * M + k; }
  /** en yakın yürünebilir hücre */
  near(j) { if (this.ok[j]) return j; const a = j / M | 0, k = j % M; for (let r = 1; r < 9; r++) for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) { if (Math.max(Math.abs(x), Math.abs(y)) != r) continue; const p = a + x, q = k + y; if (p >= 0 && p < this.N && q >= 0 && q < M && this.ok[p * M + q]) return p * M + q; } return -1; }
  yer(j) { const s = (j / M | 0) * D, l = (j % M - H) * D, p = this.W.path.at(s, l, {}); return { s, l, x: p.x, y: this.W.h(s, l) + this.dk[j], z: p.z }; }
  init(e, at) { Object.assign(e, { at: { s: at.s, l: at.l }, floors: null, fy: 0, yT: 0 }); e.g.position.y = at.y; }
  isikla(e) { e.body.light(this.W, e.g.position, e.at.s); }
  clamp(pos, rad, hint) { this.S.yolda(pos, rad, hint); }
  /** yürüdükten sonra: ayağı yere bas, lamba ışığını al */
  settle(e, dt) {
    const p = e.g.position, W = this.W;
    const q = W.path.project(p.x, p.z, e.at.s, e.at); if ((e.yT -= dt) < 0) {
      e.yT = .1; const h = W.h(q.s, q.l), y0 = h + W.deck(q.s, q.l); if (!e.floors || Math.abs(e.floors.s - q.s) > 2) { e.floors = this.near3(q.s); }
      const f = cast(e.floors.l, A.set(p.x, y0 + .6, p.z), DOWN, Math.max(.65, y0 + .6 - h))?.point.y ?? -99; e.fy = Math.max(h, f, y0 - .1); e.body.light(W, p, q.s);
    }
    p.y += clamp(e.fy - p.y, -7 * dt, 5 * dt);
  }
  /** s çevresindeki basılabilir yüzeyler */
  near3(s) { const S = this.W.sol, l = []; let a = 0, b = S.length; while (a < b) { const m = a + b >> 1; S[m].s < s - 40 ? a = m + 1 : b = m; } for (; a < S.length && S[a].s < s + 40; a++) { const e = S[a]; if (!e.o.userData.ground && Math.abs(e.s - s) < 4 + e.r) l.push(e.o); } return { s, l }; }
}

/* ---------- bölgenin düşmanları ---------- */
export class Squad {
  /** @param o { sira: bölgenin sırası 0..5, n: düşman sayısı, W ya da B, S }  @param kalan önceki bölgeden sağ kalıp sayılan askerler */
  constructor(o) { Object.assign(this, o); this.id = this.S.place.id; this.total = this.n; this.diff = 1 + this.id * .05; this.bina = !!this.B; this.nav = this.bina ? this.B.nav : this.W.nav; this.plan(); this.reset(); }
  /** toplamı bölgeye dağıtır; sonraki gruplar daha kalabalık ve daha karışık. Her açılışta aynı */
  plan() {
    let sd = 77 + this.id * 131 + this.sira * 977; const rnd = () => { sd = (sd * 1103515245 + 12345) & 0x7fffffff; return sd / 0x7fffffff; }, son = this.sira == 5;
    const boy = this.bina ? this.nav.boy : this.W.len, n = Math.max(1, Math.round(this.total / (this.bina ? 2.6 : 3.4))), a = this.bina ? 9 : this.sira ? 34 : 58, b = boy - (this.bina ? 3 : 16), size = Array(n).fill(Math.floor(this.total / n)); for (let left = this.total - size[0] * n; left > 0; left--) size[n - 1 - (left - 1) % n]++;
    const pos = size.map((_, i) => n < 2 ? (a + b) / 2 : a + (b - a) * i / (n - 1) + (i && i < n - 1 ? (rnd() - .5) * (this.bina ? 4 : 16) : 0));
    if (!this.bina) { for (const r of this.W.rooms) { let k = -1; for (let i = 0; i < n - 1; i++) if (Math.abs(pos[i] - r.s) < 30 && (k < 0 || Math.abs(pos[i] - r.s) < Math.abs(pos[k] - r.s)) && r.s > 50) k = i; if (k >= 0) pos[k] = r.s - 2; } pos.sort((x, y) => x - y); } // yakınında bina olan grup, binanın çevresine alınır
    this.groups = size.map((m, i) => {
      const last = i == n - 1, T = [], f = (this.sira + i / n) / 6; if (last && son && this.id == 9) T.push('boss'); else if (last && this.sira % 2 == 1 || i > 0 && i % 3 == 2 && (this.id || f > .5)) T.push('heavy');
      if (last && son && this.id > 5 && T.length < m) T.push('heavy'); let r = 0; while (T.length < m) { const run = rnd() < .36 && r < m / 2; if (run) r++; T.push(run ? 'rusher' : 'gunner'); } return { s: pos[i], at: pos[i] - (this.bina ? 15 : LEAD), all: T };
    });
  }
  reset() { this.kills = 0; this.walk = WALK; this.far = 0; this.wait = []; this.hunt = false; this.last = null; this.used = []; this.fT = 0; for (const g of this.groups) g.left = [...g.all]; }
  /** kayıt noktasından başlarken: geride kalan gruplar artık gelmez */
  gec(s) { for (const g of this.groups) if (g.s < s + 12) { this.kills += g.left.length; g.left = []; } this.far = s; }
  /** henüz ölmemiş düşman sayısı (gelmemişler dahil) */
  get left() { return this.total - this.kills; }
  get gelecek() { return this.wait.length + this.groups.reduce((a, g) => a + g.left.length, 0); }
  ilerleme() { if (!this.bina) return this.S.s; const j = this.nav.player(); return j < 0 ? 0 : this.nav.uzak[j] * D; }
  tick(dt) {
    const c = camera.position, live = G.enemies.filter(e => !e.dead), S = this.S, was = this.last, bizim = live.filter(e => e.squad == this); const step = was ? Math.hypot(c.x - was.x, c.z - was.z) : 0; this.last = { x: c.x, z: c.z }; this.walk += step; if (!this.bina || (this.ilT = (this.ilT ?? 0) - dt) < 0) { this.ilT = .2; this.far = Math.max(this.far, this.ilerleme()); }
    /* yeni grup: oyuncu yürüyor, noktaya geldi ve yer var */
    if (step > .004 && this.walk >= (this.bina ? 2.5 : WALK) && !this.wait.length) { const g = this.groups.find(g => g.left.length); if (g && this.far >= g.at && (!live.length || live.length + g.left.length <= CAP)) this.cagir(g); }
    if (this.wait.length) { const [g, t] = this.wait.shift(); this.koy(g, t); }
    if ((this.fT -= dt) < 0 && live.length) { this.fT = .3; this.nav.flow(); }
    const bitti = !this.gelecek; this.hunt = bitti && bizim.length > 0 && (bizim.length < 3 || this.bina ? bizim.length < 3 : S.s > this.W.len - 26);
    if (!this.bina) for (const e of bizim) if (S.s - e.at.s > 60 && step > 0) { this.used = []; const p = this.place(e.type, S.s - 40); e.g.position.set(p.x, p.y, p.z); e.at = { s: p.s, l: p.l }; e.floors = null; brain(e, e.reach); } // çok geride kalan, arkadan yetişir
  }
  /** sıradaki n grubu, oyuncunun nerede olduğuna bakmadan çevresine çağırır (savunma görevi). @returns gelen grup var mı */
  dalga(c) { if (this.wait.length || G.enemies.filter(e => !e.dead).length > CAP / 2) return false; const g = this.groups.find(g => g.left.length); if (!g) return false; g.s = c; this.cagir(g); return true; }
  cagir(g) { this.wait = g.left.map(t => [g, t]); g.left = []; this.walk = 0; this.used = []; }
  koy(g, t) { const at = this.bina ? this.odaya(t, g.s) : this.place(t, g.s); spawn(t, this.diff, at, this.nav); const e = G.enemies.at(-1); e.group = g; e.squad = this; return e; }
  /** Oyuncu daha dışarıdayken ön pencerelere, balkona ve dama asker diker */
  pencere(n) { const g = this.groups[0]; for (let i = 0; i < n && g.left.length; i++) { const t = g.left.shift(), e = this.koy({ ...g, s: 0, on: true }, t); e.group = g; } }
  /** Binada doğma yeri: girişten c metre içeride, oyuncunun göremediği bir köşe */
  odaya(type, c) {
    const nav = this.nav, cam = camera.position, list = [], on = !c; for (const j of nav.hucre) { const u = nav.uzak[j] * D; if (on) { const a = (j % nav.P) / nav.M | 0; if (a > 7 || nav.cov[j] != 1 || nav.yy[j] < 1 && Math.random() < .5) continue; list.push([j, Math.random() + (nav.yy[j] > 1 ? .5 : 0)]); continue; } const f = Math.abs(u - c); if (f > 14) continue; list.push([j, (nav.cov[j] == 1 ? 1.2 : nav.cov[j] ? .7 : 0) + Math.random() * 1.6 - f * .08]); }
    list.sort((x, y) => y[1] - x[1]); let best = null, bs = -1, n = 0; for (const [j] of list) { const o = nav.yer(j), d = Math.hypot(o.x - cam.x, (o.y + 1.6 - cam.y) * 2, o.z - cam.z); if (d < 6.5 || this.used.some(u => Math.hypot(u.x - o.x, u.z - o.z) < 1.8 && Math.abs(u.y - o.y) < 1)) continue; if (on || !canSee(cam, A.set(o.x, o.y + 1.05, o.z))) { best = o; break; } const a = Math.atan2(-(o.x - cam.x), -(o.z - cam.z)) - P.yaw, off = Math.cos(a) < .3 ? 100 : 0; if (d + off > bs) { bs = d + off; best = o; } if (++n > 40) break; }
    best ??= nav.yer(nav.cikis >= 0 ? nav.cikis : nav.hucre.at(-1)); this.used.push(best); return best;
  }
  /** Doğma yeri: c çevresinde, oyuncunun göremediği bir siper arkası */
  place(type, c) {
    const W = this.W, nav = this.nav, ps = this.S.s, cam = camera.position, ev = type == 'boss' ? -3 : Math.random() < .65 ? 1.4 : -.4; // yakında bina varsa üçte ikisi oradan çıkar
    if (c > ps) c = Math.min(Math.max(c, ps + 34), W.len - 8); if (Math.abs(c - ps) < 22) c = ps > 45 ? ps - 34 : ps + 34;
    const lo = Math.max(3, c - 12), hi = Math.min(W.len - 2, c + 20), list = []; for (let a = Math.ceil(lo / D); a < hi / D; a++) for (let k = 0; k < M; k++) { const j = a * M + k; if (!nav.ok[j]) continue; const v = nav.cov[j], r = Math.random() + (nav.rm[j] ? ev : 0); if (!v && r > .12 && !(nav.rm[j] && r > ev + .7)) continue; list.push([j, r + (v == 1 ? 2 : v == 2 ? 1 : 0)]); }
    list.sort((x, y) => y[1] - x[1]); let best = null, bs = -1, n = 0;
    for (const [j] of list) {
      const o = nav.yer(j), d = Math.hypot(o.x - cam.x, o.z - cam.z); if (d < 22 || this.used.some(u => Math.hypot(u.x - o.x, u.z - o.z) < 2.2)) continue;
      if (!canSee(cam, A.set(o.x, o.y + 1.05, o.z))) { best = o; break; } const a = Math.atan2(-(o.x - cam.x), -(o.z - cam.z)) - P.yaw, off = Math.cos(a) < .3 ? 100 : 0; if (d + off > bs) { bs = d + off; best = o; } if (++n > 32) break;
    }
    best ??= nav.yer(nav.near(nav.cell(c, 0))); this.used.push(best); return best;
  }
}
