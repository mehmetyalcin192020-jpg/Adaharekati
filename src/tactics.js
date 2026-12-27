/* Düşman taktiği: siper seçer, arkasında saklanır, kalkıp uzaktan kısa seriler atar, yeri açığa çıkınca siper değiştirir. Adada ve hikâyede aynı.
   Izgara (nav) iki yerden gelir: hikâyede bölgenin ağı (squad.js, ana.js), adada aşağıdaki Field. Ortak alanlar: N, M, P = N x M (bir katın hücre sayısı), D (hücre boyu), top (engel yüksekliği x50), go(), cellOf(), xz() */
import * as THREE from 'three';
import { clamp, rand } from './utils.js';
import { G, P, R } from './state.js';
import { camera } from './scene.js';
import { canSee } from './enemies.js';
import { cast } from './bvh.js';

/** lo-hi: oyuncuya korumak istediği uzaklık (m); burst: bir seride atış; gap: atış arası; hide: saklanma süresi; peeks: aynı siperden kaç kez çıkar; run: koşu çarpanı; flank: yandan sarkma isteği */
export const ROLE = {
  rusher: { lo: 16, hi: 30, burst: [2, 3], gap: .2, hide: [.7, 1.4], peeks: [1, 3], run: 1.05, flank: 1.6 },
  gunner: { lo: 20, hi: 34, burst: [3, 4], gap: .24, hide: [.8, 1.7], peeks: [3, 5], run: 1.6, flank: .5 },
  heavy: { lo: 16, hi: 30, burst: [6, 9], gap: .17, hide: [.9, 1.8], peeks: [3, 5], run: 1.4, flank: 0 },
  boss: { lo: 16, hi: 32, burst: [9, 13], gap: .16, hide: [.7, 1.4], peeks: [2, 3], run: 1.4, flank: .3 },
};
const NB = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]], EYE = 1.5, CROUCH = .85; // ayakta namlu, çömelince baş yüksekliği
const A = new THREE.Vector3(), B = new THREE.Vector3(), O = {}, DOWN = new THREE.Vector3(0, -1, 0);
const irand = ([a, b]) => Math.floor(rand(a, b + .999));

/* ---------- ada ızgarası ---------- */
const TALL = new WeakMap(); // engel yükseklikleri
class Field {
  constructor() {
    const D = this.D = .5, N = this.N = this.M = Math.ceil(R / D) * 2 + 1, H = this.H = N >> 1, free = this.free = new Uint8Array(N * N), top = this.top = new Uint8Array(N * N); this.P = this.T = N * N; this.cols = G.colliders; const hard = G.solids.filter(o => !o.userData.crown && o.userData.surf != 'sand');
    for (let a = 0; a < N; a++) for (let k = 0; k < N; k++) if (Math.hypot(a - H, k - H) * D < R - 1) free[a * N + k] = 1;
    for (const c of G.colliders) {
      let h = c.tall ?? TALL.get(c); if (h == null) { h = 0; for (const [x, z] of [[0, 0], [.4, 0], [-.4, 0], [0, .4], [0, -.4]]) { const y = cast(hard, A.set(c.x + x * c.r, 9, c.z + z * c.r), DOWN, 9)?.point.y ?? 0; h = Math.max(h, y); } TALL.set(c, h); }
      const r = c.r + .55, n = Math.ceil(r / D), ca = Math.round(c.x / D) + H, ck = Math.round(c.z / D) + H;
      for (let a = Math.max(0, ca - n); a <= Math.min(N - 1, ca + n); a++) for (let k = Math.max(0, ck - n); k <= Math.min(N - 1, ck + n); k++) { const d = Math.hypot((a - H) * D - c.x, (k - H) * D - c.z); if (d < r) free[a * N + k] = 0; if (d < c.r + .1) top[a * N + k] = Math.max(top[a * N + k], Math.min(250, h * 50)); }
    }
  }
  go(j, a, k, x, y) { const A = a + x, B = k + y, N = this.N; if (A < 0 || B < 0 || A >= N || B >= N) return -1; const f = this.free, o = A * N + B; return !f[o] || x && y && !(f[a * N + B] && f[A * N + k]) ? -1 : o; }
  at(x, z) { const N = this.N, a = clamp(Math.round(x / this.D) + this.H, 0, N - 1), k = clamp(Math.round(z / this.D) + this.H, 0, N - 1); if (this.free[a * N + k]) return a * N + k; for (let r = 1; r < 9; r++) for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) { const p = a + x, q = k + y; if (Math.max(Math.abs(x), Math.abs(y)) == r && p >= 0 && q >= 0 && p < N && q < N && this.free[p * N + q]) return p * N + q; } return -1; }
  cellOf(e) { return this.at(e.g.position.x, e.g.position.z); }
  oyuncu() { const c = camera.position, N = this.N; return { j: this.at(c.x, c.z), a: Math.round(c.x / this.D) + this.H, k: Math.round(c.z / this.D) + this.H }; }
  xz(j, o) { o.x = ((j / this.N | 0) - this.H) * this.D; o.z = (j % this.N - this.H) * this.D; o.y = 0; return o; }
}
let field = null;
/** bölüm başında ızgarayı hazırlar */
export const warm = () => { field = new Field(); };
const nav = e => { if (e.nav) return e.nav; if (field?.cols != G.colliders) field = new Field(); return field; };

/* ---------- arama ---------- */
let mark = new Int32Array(0), from = mark, step = mark, que = mark, stamp = 0, frame = -1;
function bfs(n, start, max, block) {
  const T = n.T; if (mark.length < T) { mark = new Int32Array(T); from = new Int32Array(T); step = new Int32Array(T); que = new Int32Array(T); stamp = 0; }
  stamp++; let c = 1; que[0] = start; mark[start] = stamp; from[start] = -1; step[start] = 0;
  for (let h = 0; h < c; h++) { const j = que[h]; if (step[j] >= max) break; const q = j % n.P, a = q / n.M | 0, k = q % n.M; for (const [x, y] of NB) { const o = n.go(j, a, k, x, y); if (o < 0 || mark[o] == stamp || block(a + x, k + y, o)) continue; mark[o] = stamp; from[o] = j; step[o] = step[j] + 1; que[c++] = o; } }
  return c;
}
const trail = j => { const p = []; for (; j >= 0; j = from[j]) p.push(j); return p.reverse(); };
/** (x, z) üstünde boyu h olan nokta oyuncuyu görüyor mu */
const los = (o, h) => canSee(A.set(o.x, o.y + h, o.z), B.copy(camera.position));

/** Siper arar. @param need oyuncuyu görebileceği bir yer şart mı @param danger kaçılacak nokta {x, z} */
function pick(e, need, danger) {
  const n = nav(e), T = e.tac, r = e.rol, D = n.D, M = n.M, P = n.P, s = e.s, start = n.cellOf(e), { j: pc, a: pa, k: pk } = n.oyuncu(); if (start < 0 || pc < 0) return false;
  const pk0 = pc - pc % P, sa = start % P / M | 0, sk = start % P % M, now = Math.hypot(sa - pa, sk - pk) * D, hunt = G.story?.squad.hunt, ic = n.ic, lo = hunt ? ic ? 3 : 7 : T.lo, hi = hunt ? ic ? 11 : 16 : T.hi, gate = Math.min(ic ? 3 : 9, now - 1.2) / D, top = n.top;
  const c = bfs(n, start, (now > hi + 14 ? 44 : 30) / D, (a, k, j) => Math.hypot(a - pa, k - pk) < gate && (!ic || j - j % P == pk0));
  const mates = G.enemies.filter(o => o != e && !o.dead).map(o => { const j = o.nav == e.nav ? o.tac.post?.h ?? n.cellOf(o) : -1, a = j < 0 ? -99 : j % P / M | 0, k = j < 0 ? -99 : j % P % M; return { a, k, w: Math.atan2(k - pk, a - pa) }; }), tubes = G.solids.filter(o => o.userData.tube).map(o => o.userData.tube).filter(t => Math.hypot(t.x - e.g.position.x, t.z - e.g.position.z) < 36);
  const best = new Map(); let flee = -1, fd = 0;
  for (let i = 0; i < c; i++) {
    const j = que[i], jq = j % P, jk = j - jq, a = jq / M | 0, k = jq % M, da = pa - a, dk = pk - k, L = Math.hypot(da, dk) || 1, d = L * D; let danger2 = 99; if (danger) { n.xz(j, O); danger2 = Math.hypot(O.x - danger.x, O.z - danger.z); if (danger2 > fd && step[j] * D < 9) { fd = danger2; flee = j; } if (danger2 < 8.5) continue; }
    let t = 0; for (let q = 1; q < 4; q++) { const x = Math.round(a + da / L * q), y = Math.round(k + dk / L * q); if (x >= 0 && y >= 0 && x < n.N && y < M) t = Math.max(t, top[jk + x * M + y]); } if (t < 38 * s) continue;
    let v = (t < 74 * s ? 1.1 : .5) - Math.max(0, lo - d) * .45 - Math.max(0, d - hi) * .3 - step[j] * D * (danger ? .3 : .07) + (n.rm?.[j] ? 1 : 0) + Math.random() * 1.6;
    if (now <= hi && d < now - 1.5) v -= (now - d) * .22; // menzildeyken yaklaşmak için sebep yok
    const w = Math.atan2(k - pk, a - pa); let near = 9; for (const m of mates) { if (Math.hypot(m.a - a, m.k - k) * D < 2.6) { v -= 20; break; } near = Math.min(near, Math.abs(Math.atan2(Math.sin(m.w - w), Math.cos(m.w - w)))); } if (mates.length) v += Math.min(near, .7) * r.flank * 1.8; // arkadaşlarından farklı açı
    if (T.bad.some(b => Math.hypot(b[0] - a, b[1] - k) * D < 2.4)) v -= 5; if (v < -8) continue;
    const key = (jk / P << 20) + (a >> 2) * 1024 + (k >> 2), b = best.get(key); if (b && b[1] >= v) continue; if (tubes.length) { n.xz(j, O); if (tubes.some(t => Math.hypot(t.x - O.x, t.z - O.z) < 4.5)) v -= 4; if (b && b[1] >= v) continue; } best.set(key, [j, v]); // patlayan tüpün dibinde durulmaz
  }
  const list = [...best.values()].sort((x, y) => y[1] - x[1]).slice(0, 12); let rays = 0;
  for (const [j] of list) {
    if (rays > 34) break; const h = n.xz(j, {}); rays++; if (los(h, CROUCH * s)) continue; // çömelince de görünüyor
    let f = null, fj = j; rays++; if (los(h, EYE * s)) f = h;
    else { const a = j % P / M | 0, k = j % P % M, da = pa - a, dk = pk - k, side = Math.abs(da) > Math.abs(dk) ? [0, 1] : [1, 0], g = Math.random() < .5 ? 1 : -1; for (const q of [g, -g]) { let x = a, y = k, c = j; for (let i = 1; i * D < 2.1 && !f; i++) { const o = n.go(c, x, y, side[0] * q, side[1] * q); if (o < 0) break; c = o; x += side[0] * q; y += side[1] * q; if (i * D < .7) continue; rays++; const w = n.xz(c, {}); if (los(w, EYE * s)) { f = w; fj = c; } } if (f) break; } }
    if (!f && need) continue; T.post = { h: j, H: h, F: f, fj }; T.path = trail(j); T.i = 0; return true;
  }
  if (danger && flee >= 0) { T.post = { h: flee, H: n.xz(flee, {}), F: null }; T.path = trail(flee); T.i = 0; return true; }
  return false;
}

/* ---------- davranış ---------- */
/** @param sight mekânda görüş uzaklığı (sis) */
export function brain(e, sight = 48) {
  const r = e.rol; e.reach = Math.min(sight, r.hi + 12); e.duck = 0; e.gun = false;
  e.tac = { mode: 'pick', t: 0, wait: rand(0, .5), hi: Math.min(r.hi, sight - 8, e.nav?.ic ? 17 : 99), lo: Math.min(r.lo, sight - 20, e.nav?.ic ? 4.5 : 99), post: null, path: null, i: 0, bad: [], peeks: irand(r.peeks), fired: 0, burst: 0, seen: 0, sup: 0, exp: 0, cd: 0, chk: rand(0, .3), age: 0, stuck: 0, px: 0, pz: 0, side: Math.random() < .5 ? -1 : 1, nade: 0, patience: rand(6, 11) };
}
const set = (e, mode, t = 0) => { const T = e.tac; T.mode = mode; T.t = t; T.age = 0; T.exp = 0; };
function leave(e) { const T = e.tac, n = nav(e); if (T.post) { const q = T.post.h % n.P; T.bad.push([q / n.M | 0, q % n.M]); if (T.bad.length > 3) T.bad.shift(); } T.post = null; T.peeks = irand(e.rol.peeks); T.cd = rand(2.5, 4.5); set(e, 'pick'); }
/** (x, z)'ye yürü; vardıysa true */
function walk(e, x, z, k, out, near = .22) { const dx = x - e.g.position.x, dz = z - e.g.position.z, d = Math.hypot(dx, dz); if (d < near) return true; out.x = dx / d * k; out.z = dz / d * k; return false; }

/** Her karede bir kez: yürüyüşü out'a, çömelmeyi e.duck'a, ateş iznini e.gun'a yazar */
export function think(e, dt, dx, dz, d, sees, out) {
  const T = e.tac, r = e.rol; out.x = out.z = 0; e.gun = false; e.run = false; T.t -= dt; T.wait -= dt; T.cd -= dt; T.sup -= dt; T.age += dt; T.seen = sees ? 0 : T.seen + dt; let low = false;
  /* yakına düşen el bombası: siperi bırakıp kaç */
  if (G.nades?.length && T.mode != 'flee' && (T.chk2 = (T.chk2 ?? 0) - dt) < 0) { T.chk2 = .25; const b = G.nades.find(o => Math.hypot(o.position.x - e.g.position.x, o.position.z - e.g.position.z) < 6.5); if (b && !T.nade) T.nade = Math.random() < .8 ? .3 : -1; else if (T.nade > 0 && (T.nade -= .25) <= 0) { T.nade = -1; if (b && pick(e, false, b.position)) set(e, 'flee'); } } else if (!G.nades?.length) T.nade = 0;
  const live = G.enemies.filter(o => !o.dead), up = live.filter(o => o != e && (o.tac.mode == 'peek' || o.tac.mode == 'out')).length, moving = live.filter(o => o != e && o.tac.mode == 'go').length;
  switch (T.mode) {
    case 'pick': // karede en çok bir düşman arar
      low = d > 9; if (T.wait > 0 || frame == G.time) break; frame = G.time; if (pick(e, T.need || !!G.story?.squad.hunt)) { T.need = false; set(e, 'go'); } else { T.wait = rand(1.5, 2.5); set(e, 'open', T.wait); T.bad.length = 0; } break;
    case 'go': case 'flee': {
      const n = nav(e), p = e.g.position; while (T.i < T.path.length - 1) { n.xz(T.path[T.i], O); if (Math.hypot(O.x - p.x, O.z - p.z) > .6 || Math.abs(O.y - p.y) > 1.2) break; T.i++; }
      n.xz(T.path[Math.min(T.path.length - 1, T.i + (T.i < T.path.length - 1 ? 1 : 0))], O); e.run = d > 8 || !sees; if (!e.run && T.mode == 'go') e.gun = true;
      if (walk(e, O.x, O.z, r.run * (e.run ? 1 : .75), out, .3) && T.i >= T.path.length - 2) { set(e, 'hide', T.mode == 'flee' ? 1.2 : rand(...r.hide) * .6); break; }
      if ((T.stuck += dt) > 1) { T.stuck = 0; if (Math.hypot(p.x - T.px, p.z - T.pz) < .35 && e.stun <= 0) leave(e); T.px = p.x; T.pz = p.z; } break;
    }
    case 'hide': {
      const S = T.post; low = true; if (Math.hypot(S.H.x - e.g.position.x, S.H.z - e.g.position.z) > .4) { walk(e, S.H.x, S.H.z, .8, out); low = false; }
      if ((T.chk -= dt) < 0) { T.chk = .35; if (los({ x: e.g.position.x, y: e.g.position.y, z: e.g.position.z }, CROUCH * e.s)) T.exp += .35; else T.exp = 0; }
      if (T.exp > .6 || d < 8 && sees) { if (T.cd <= 0) { leave(e); break; } if (S.F == null || T.exp > .6) set(e, 'open', 1.6); else set(e, 'out', 1.4); break; } // yeri açığa çıktı
      if (T.seen > T.patience || d > e.reach + 4) { if (moving < Math.max(1, live.length / 3)) { T.seen = 0; T.need = true; T.patience = rand(6, 11); leave(e); } break; }
      if (T.t > 0 || T.sup > 0) break; if (T.peeks <= 0 || !S.F) { if (T.cd <= 0 && moving < Math.max(1, live.length / 3)) { leave(e); break; } T.peeks = 1; if (!S.F) { T.t = 1; break; } }
      if (up < Math.max(2, live.length * .6)) { T.burst = irand(r.burst); T.fired = 0; set(e, 'out', 1.4); } break;
    }
    case 'out': if (walk(e, T.post.F.x, T.post.F.z, .8, out) || T.t < 0) set(e, 'peek', 3.6); break;
    case 'peek':
      e.gun = T.fired < T.burst; if (e.gun) T.end = rand(.5, 1); else T.end -= dt; if (T.end <= 0 || T.t <= 0 || (T.sup > 0 || e.stun > 0) && e.type != 'boss' && T.age > .25) { if (!T.fired && T.t <= 0) T.peeks = 0; else T.peeks--; set(e, 'back', 1.4); if (e.stun > 0) T.hit = true; } break;
    case 'back': if (walk(e, T.post.H.x, T.post.H.z, .9, out) || T.t < 0) { set(e, 'hide', rand(...r.hide) * (T.hit ? 1.4 : 1)); T.hit = false; } break;
    case 'open': { // siper yok: mesafeyi koruyarak yana kay, kısa seriler at
      if (T.t <= 0) { set(e, 'pick'); T.wait = 0; break; } const n = e.nav; if (!sees && (d > T.hi || n?.ic)) { if (!n?.toward(e, out)) { out.x = dx / d; out.z = dz / d; } e.run = true; break; }
      const back = d < T.lo * .7 ? -.8 : 0; out.x = dx / d * back - dz / d * T.side * .5; out.z = dz / d * back + dx / d * T.side * .5; if (Math.random() < dt * .6) T.side *= -1; e.gun = T.t % 1.6 < 1; break;
    }
  }
  if (e.stun > 0 && e.gun) e.gun = false; e.duck += ((low ? 1 : 0) - e.duck) * Math.min(1, dt * 8);
}
/** oyuncunun mermisi yakınından geçen düşman başını eğer */
export function suppress(o, dir, len) {
  for (const e of G.enemies) { if (e.dead || !e.tac) continue; B.copy(e.g.position); B.y += 1.2 * e.s; A.copy(B).sub(o); const t = A.dot(dir); if (t < 2 || t > len + 1.5 || A.addScaledVector(dir, -t).lengthSq() > 1.4) continue; const T = e.tac; e.aim *= .85; if (T.sup < -1.2 && Math.random() < (e.type == 'boss' ? .1 : e.type == 'heavy' ? .3 : .6)) T.sup = rand(.6, 1.3); }
}
