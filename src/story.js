/* Hikâye bölümü: bölgelere ayrılmış mekânların yüklenmesi, yürütülmesi, havası ve menüsü */
import * as THREE from 'three';
import { $, clamp } from './utils.js';
import { G, NADES, P, fullMags } from './state.js';
import { scene, camera, renderer, setMood, shadowDirty, LOW, ayna } from './scene.js';
import { loadPack, dropPack, prefetch, models, uyut, uyandir, adaEksik, adaIcin } from './assets.js';
import { tanit, tanitimDurum } from './tanitim.js';
import { setLit } from './effects.js';
import { setSeaWorld, followSea, denizYuzu } from './sea.js';
import { collide } from './enemies.js';
import { dropIsland } from './island.js';
import { placeTubes } from './tubes.js';
import { Path } from './path.js';
import { World } from './world.js';
import { makeKit } from './kit.js';
import { PLACES } from './places.js';
import { audio, sfx } from './audio.js';
import { cast } from './bvh.js';
import { warm, precompile, derlendi, sabitle, yansir } from './isinma.js';
import { clearActors, msg, play, showMenu, cover, menuInfo } from './game.js';
import { kusan, packOf, adaKiligi } from './donem.js';
import kullanim, { ada } from './yer/kullanim.js';
import { takeGuns } from './gun.js';
import { prepLimbs } from './character.js';
import { Squad, YolNav, pay, total } from './squad.js';
import { Ana } from './ana.js';
import { NB } from './nav.js';
import { Sahne } from './olay.js';
import { Zincir } from './gorev.js';
import { yanYol, uclar } from './bolge.js';

const KEY = 'adaHikaye'; let done = {}; try { done = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
const base = { cloud: 0, snow: 0, wet: 0, disc: 1, rays: 0, bloom: .16, dust: [1, 1, 1], lift: [0, .004, .01], gain: [1, 1, 1], sat: 1.04, con: 1.1, vig: .34, bounce: .8, env: 1.1, sand: 0x8a8070, surf: 'sand' };
PLACES.forEach((p, i) => { p.id = i; for (const k in base) p[k] ??= base[k]; });

/* ---------- yağış ---------- */
const FALL = { kar: { n: 1500, v: 1.5, w: .9, s: .045, c: [1, 1, 1], a: .85, l: 0 }, yagmur: { n: 1300, v: 13, w: .5, s: .5, c: [.75, .8, .88], a: .22, l: 1 }, kul: { n: 420, v: .35, w: .8, s: .03, c: [.75, .7, .66], a: .6, l: 0 }, toz: { n: 380, v: -.05, w: .5, s: .022, c: [1, .92, .75], a: .55, l: 0 } };
let fall = null;
function weather(L) {
  if (fall) { scene.remove(fall); fall.geometry.dispose(); fall.material.dispose(); fall = null; } const F = FALL[L.weather]; if (!F) return;
  const n = LOW ? F.n >> 1 : F.n, p = new Float32Array(n * 3).map(() => Math.random()), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, o: { value: camera.position }, h: { value: innerHeight }, k: { value: 1 } },
    vertexShader: `uniform float t,h;uniform vec3 o;varying float a;const vec3 B=vec3(26.,14.,26.);void main(){vec3 p=position*B;p.y-=t*${F.v.toFixed(2)}*(.7+position.x*.6);p.x+=sin(t*.7+position.z*40.)*${F.w.toFixed(2)}+t*${(F.w * .8).toFixed(2)};p.z+=cos(t*.5+position.x*40.)*${F.w.toFixed(2)};
     p=mod(p-o,B)-B*.5+o;vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;float d=-m.z;a=smoothstep(.5,1.6,d)*(1.-smoothstep(9.,13.,d));gl_PointSize=max(1.4,${F.s.toFixed(3)}*h*projectionMatrix[1][1]/max(d,.1)*.5);}`,
    fragmentShader: `uniform float k;varying float a;void main(){vec2 q=gl_PointCoord-.5;float d=${F.l ? 'smoothstep(.035,.0,abs(q.x))*smoothstep(.5,.2,abs(q.y))' : 'smoothstep(.5,.1,length(q))'};if(d*k<.01)discard;gl_FragColor=vec4(${F.c.map(v => v.toFixed(2))},d*a*k*${F.a});}` });
  fall = new THREE.Points(g, m); fall.frustumCulled = false; fall.renderOrder = 5; scene.add(fall);
}

/* ---------- bölgeler ---------- */
/* Mekân altı bölgedir: üç dış alan (World) ve onları bağlayan üç çok katlı bina (Ana). Çift sıra dış alan, tek sıra bina.
   Oyuncu binadayken sonraki dış alan ve bina parça parça kurulur; çıkış kapısı kapanınca gerideki bölge bellekten atılır */
const ANA = (i, k) => `an${i}_${k}`, tane = L => L.bolge.length, bol = (L, k) => Object.assign(Object.create(L), { bina: [], water: L.water && k == 0 ? L.water : null }, L.bolge[k]);
/** bölgenin model ve dokuları */
function paket(L, k) {
  const R = bol(L, k), K = kullanim[L.id]?.[k], doku = l => l.flatMap(t => LOW ? [`z_${t}_renk`, `z_${t}_normal`] : [`z_${t}_renk`, `z_${t}_normal`, `z_${t}_orm`]);
  return { m: [...new Set([...(R.bina.length ? ['bn' + L.id] : []), ANA(L.id, k), ...(K?.m ?? R.models)])], t: [...new Set([...doku(K ? [...K.t, ...K.b, ...(k ? kullanim[L.id][k - 1].b : [])] : R.texs), L.sky, ...(R.gokler ?? [])])] };
}
/** adaların dokularından bu mekânda da görülenler: zemin, bitkiler, deniz, tüp, bomba, sağlık çantası */
const adaDoku = L => { const g = L.ground, r = new RegExp(`^(?:(${[g.a, g.b, g.c, 'dalga', 'kopuk', 'ayrinti', 'tup', 'bomba', 'sandik2', ...(L.sky ? [] : ['gok' + L.id]), ...ada[L.id]].join('|')})(_|$))`); return ad => r.test(ad); };
/** oyuncu menüdeyken (arkası çizilmez) adaların kalan dokularına yer açtırır */
async function yerAc(L, p) { const f = adaDoku(L); G.uyku = true; uyut(f); await uyandir(f, p); }
const ortakPaket = L => ['parca', ...packOf(L, LOW)], yukle = (L, ks, p, ek = []) => { const P = ks.map(k => paket(L, k)); return loadPack([...ortakPaket(L), ...ek, ...P.flatMap(q => q.m)], P.flatMap(q => q.t), p, Math.min(8, renderer.capabilities.getMaxAnisotropy())); };
const onyukle = (L, k) => { const p = paket(L, k); prefetch([...p.m, ...p.t]); };
const bitir = g => { let r; do r = g.next(); while (!r.done); return r.value; };

class Story {
  constructor(L) { this.L = L; this.s = 0; this.nagT = 0; this.ortak = new Map(); this.sira = 0; this.Ws = []; this.Bs = []; this.W = null; this.B = null; this.sonra = null; this.isler = []; this.pay = pay(L.id); this.oldu = 0; this.hedef = null; this.gorev = ''; this.zincir = null; this.kayit = null; this.egim = 0; }
  get place() { return this.L; }
  get bolge() { return this.L.bolge[this.sira >> 1]; }
  get icerde() { return !!(this.sira & 1); }
  /** suyun içinde yürümek yavaşlatır */
  yavas() { const O = this.sahne; if (!O?.sular.length) return 1; const d = O.derin(camera.position.x, camera.position.z, P.y - 1.7); return d > .15 ? Math.max(.5, 1 - d * .45) : 1; }
  /** bulunulan bölgenin canlı sahnesi (varsa) */
  get sahne() { return (this.icerde ? this.B : this.W)?.sahne; }
  get ad() { const b = this.bolge; return this.icerde ? b.ana : b.ad; }

  /* ---------- kurma ---------- */
  /** k. dış alanı ve sonundaki binayı adım adım kurar. once: önceki bina (yol onun çıkışından başlar) */
  *kur(k, once) {
    const L = this.L, R = bol(L, k), c = once?.u.kapi.find(q => q.ad == 'cikis'), o = c ? { ...once.world(c.x, c.z), a: once.a } : null, y = c ? once.y + c.y - .05 : 0, path = new Path(R.turns, R.len, R.R ?? 90, o), W = new World(R, path, this.ortak, { y, tohum: 1 + L.id * 7919 + k * 331 }); yield;
    if (c) W.ayak.push({ ...once.ayak, giris: true, y, s: -(once.ayak.z1 - once.ayak.z0) / 2, l: -c.x, R: once.R, set: L.bolge[k - 1].set2 ?? L.bolge[k - 1].set ?? 7 });
    const ad = ANA(L.id, k), u = (models[ad].children.find(q => q.userData.ana) ?? models[ad]).userData, g = u.kapi.find(q => q.ad == 'giris'), p = path.at(R.len, 0, {}), C = Math.cos(p.a), N = Math.sin(p.a), B = new Ana(ad, W, { x: p.x - g.x * C - g.z * N, z: p.z + g.x * N - g.z * C, a: p.a, y: W.base(R.len) });
    W.ayak.push({ ...B.ayak, giris: false, y: B.y, s: R.len + (B.ayak.z1 - B.ayak.z0) / 2, l: -g.x, R: B.R, set: R.set ?? 7 }); W.B = B;
    for (const q of R.yollar ?? []) W.yan(...q); for (const [n, s, g, o] of R.bina) W.room(n, s, g, o); const K = makeKit(W); W.glow = K.glow(0xffffff, 3); yield;
    const lay = function* () { for (const z of W.zones) { const n = W.col.length, son = z.s1 > W.len - 1; W.alan = [z.s0 - 4, son ? z.s1 - .5 : z.s1 + 3]; const y = L.build[z.type](z.s0, z.s1, K, W, z); if (y?.next) yield* y; W.col = W.col.filter((c, i) => i < n || !W.dis(c.s)); W.alan = null; yield; } for (const q of W.yollar) { yanYol(K, W, q, R); yield; } uclar(K, W, R); R.ek?.(K, W, R.len); yield; }; W.dry = true; yield* lay(); W.reset(); yield* lay(); W.build(); yield;
    W.tup = tubeSpots(W); yield* W.finish(); W.nav = new YolNav(W, this); yield* W.nav.kur(); const iz = W.iz; W.iz = B.iz = { m: iz.m, t: new Set() }; yield* B.kur(); W.iz = iz; if (R.disSahne) { W.sahne = new Sahne(this, W, null, R.disSahne); yield; } if (R.icSahne) { B.sahne = new Sahne(this, W, B, R.icSahne); yield; } if (R.water) W.deniz = yield* denizYuzu(W); return { W, B };
  }
  /** kurulan bölgeyi sahneye alır */
  al({ W, B }) { W.group.visible = B.group.visible = true; W.group.position.y = B.group.position.y = 0; W.group.updateMatrixWorld(true); B.group.updateMatrixWorld(true); scene.add(W.group, B.group); placeTubes(W.tup, W); if (W.deniz) setSeaWorld(W); this.Ws.push(W); this.Bs.push(B); W.last = { s: 0, w: -99, x: 0, z: 0, yaw: 0 }; this.kirli = true; shadowDirty(); }
  /** oyuncu binadayken: sonraki bölgenin dosyaları gelir, kare başına birkaç milisaniyede kurulur ve ekran kartına hazırlanır */
  async hazirla(k) {
    const n = this.no = {}, L = this.L, bas = performance.now(); try {
      await yukle(L, [k - 1, k], null, k > 1 ? [ANA(L.id, k - 2)] : []); /* arkadaki kapalı kabuk hâlâ görünür */ if (this.no != n) return; const r = await this.sirala(this.kur(k, this.B)); if (this.no != n) { r.W.dispose(); r.B.dispose(); return; }
      this.sonra = r; await this.sirala(this.isit(r)); r.ms = performance.now() - bas; if (this.no == n) r.hazir = true;
    } catch (e) { console.error('bölge yüklenemedi', e); if (this.no == n) this.tekrar = 4; }
  }
  sirala(g) { return new Promise((ok, no) => this.isler.push([g, ok, no])); }
  isle(ms) { const t0 = performance.now(); while (this.isler.length) { const [g, ok, no] = this.isler[0]; try { do { const r = g.next(); if (r.done) { this.isler.shift(); ok(r.value); break; } if (r.value == 'kare') return; } while (performance.now() - t0 < ms); } catch (e) { this.isler.shift(); no(e); } if (performance.now() - t0 >= ms) return; } }
  /** yeni ağlar yerin altında birer kez çizilir: oyuncu kapıyı açınca takılma olmaz */
  *isit({ W, B }) {
    for (const G2 of [W.group, B.group]) { G2.position.y = -900; G2.updateMatrixWorld(true); const l = [], gizli = []; G2.traverse(o => { if (o == G2) return; if (o.isMesh || o.isPoints) { l.push([o, o.visible, o.frustumCulled, o.count]); o.visible = false; } else if (!o.visible && !o.isLight) { gizli.push(o); o.visible = true; /* olayı bekleyen araçlar da hazırlansın */ } }); scene.add(G2); G2.visible = true; for (const [o] of l) { precompile(o); yield; } const t = performance.now(); while (performance.now() - t < 6000 && !derlendi()) yield 'kare';
      for (let i = 0; i < l.length; i += 5) { const a = l.slice(i, i + 5); for (const [o] of a) { o.visible = true; o.frustumCulled = false; if (o.isInstancedMesh && !o.count) o.count = 1; } ayna.isin = yansir(W, this.L) ? G2 : null; yield 'kare'; ayna.isin = null; for (const [o, , f, c] of a) { o.visible = false; o.frustumCulled = f; if (c !== undefined) o.count = c; } } for (const [o, v] of l) o.visible = v; for (const o of gizli) o.visible = false; G2.visible = false; }
  }
  /** Sonraki bölge gösterilir: oyuncu çıkışa bakmıyorken */
  degis() { const { W, B } = this.sonra; this.W.kesik = true; this.W.last = null; this.al({ W, B }); this.sonra.gorunur = true; }

  /* ---------- oyuncunun yeri ---------- */
  /** dış alanda: koridorun içinde tutar */
  yolda(pos, rad, hint = this.s) {
    const W = this.W, p = W.path.project(pos.x, pos.z, hint, Q), [a, b] = W.lim(p.s), l = clamp(p.l, a + rad, b - rad), s = clamp(p.s, .5, W.len - .25); if (l == p.l && s == p.s) return;
    const q = W.path.at(s, l, Q2); let d = Math.hypot(q.x - pos.x, q.z - pos.z), x = q.x, z = q.z; for (const r of W.rooms) { // bina içi ve kapı önü de yürünür
      if (!r.pad || Math.abs(p.s - r.s) > r.R) continue; const o = W.local(r, pos.x, pos.z), u = clamp(o.x, .1 - r.w / 2, r.w / 2 - .1), v = clamp(o.z, .1 - r.d / 2, r.d / 2 + 3.5), e = Math.hypot(u - o.x, v - o.z); if (e < d) { d = e; x = r.x + u * r.c + v * r.n; z = r.z - u * r.n + v * r.c; } } pos.x = x; pos.z = z;
  }
  clamp(pos, rad) {
    const B = this.B, q = B.local(pos.x, pos.z, Q3), K = B.kapi, gx = q.x - K.giris.lx, cx = q.x - K.cikis.lx, dar = k => Math.abs(k) < 3;
    if (!this.icerde) { if (K.giris.t > .3 && dar(gx) && q.z < K.giris.lz + .5) { if (q.z > K.giris.lz - K.giris.t0 || q.z > K.giris.lz - .65 && Math.abs(gx) <= K.giris.w / 2 - rad + .12) this.esik(pos, B, q, K.giris, rad); else B.nav.clamp(pos, rad); return; }
      const son = this.W.sahne?.sinir; if (son != null) { const p = this.W.path.project(pos.x, pos.z, this.s, Q); if (p.s > son - rad) { const q = this.W.path.at(son - rad, p.l, Q2); pos.x = q.x; pos.z = q.z; } } // olay yolu henüz açmadı
      this.yolda(pos, rad); return; }
    if (K.cikis.t > .3 && dar(cx) && (q.z < K.cikis.lz + K.cikis.t0 || q.z < K.cikis.lz + .65 && Math.abs(cx) <= K.cikis.w / 2 - rad + .12)) { this.esik(pos, B, q, K.cikis, rad); return; } B.nav.clamp(pos, rad);
  }
  /** kapı eşiğinde yalnızca kapının eninde yürünür */
  esik(pos, B, q, k, rad) { const m = k.w / 2 - rad + .12, x = clamp(q.x, k.lx - m, k.lx + m); if (x == q.x) return; const p = B.world(x, q.z); pos.x = p.x; pos.z = p.z; }
  ground = (x, z) => { for (const B of this.Bs) if (B.nav && B.icinde(x, z, -.05)) return B.dip - 1; return (this.icerde && this.sonra?.gorunur && this.B.local(x, z, Q3).z < 0 ? this.sonra.W : this.W).ground(x, z); };
  /** y verilmezse yakındaki askerin ya da oyuncunun katı */
  floor = (x, z, y) => { for (const B of this.Bs) if (B.nav && B.icinde(x, z, -.05)) { if (y == null) { let d = 5; y = P.y - 1.7; for (const e of G.enemies) { const p = e.g.position, r = (p.x - x) ** 2 + (p.z - z) ** 2; if (r < d) { d = r; y = p.y; } } } return B.kot(x, z, y); } return (this.icerde && this.sonra?.gorunur ? this.sonra.W : this.W).floor(x, z); };

  /* ---------- her kare ---------- */
  update(dt) {
    if (this.film) { this.film.kare(dt); return; }
    const cam = camera.position; let p; for (const W of this.Ws) { const q = W.update(cam, camera.rotation.y); if (W == this.W) p = q; if (W.degisti) { W.degisti = false; this.kirli = true; } } this.s = p.s; followSea(cam.x, cam.z);
    for (const B of this.Bs) { const y = B.yakin; B.update(cam); if (B.kirli || !(Math.abs(y - B.toplu) < 3)) { B.kirli = false; B.toplu = B.yakin; this.kirli = true; } } if (this.kirli) this.topla();
    if (fall) { fall.material.uniforms.t.value = G.time; fall.material.uniforms.h.value = renderer.domElement.height; const u = fall.material.uniforms.k, w = this.roof ? 0 : 1; if ((this.rt = (this.rt ?? 0) - dt) < 0) { this.rt = .25; this.roof = !!cast(G.floors, cam, UP, 12); } u.value += (w - u.value) * Math.min(1, dt * 3); }
    if (G.state != 'pause') for (const O of this.sahneler) O.update(dt);
    if (this.isler.length) this.isle(G.state == 'play' ? 4 : 24);
  }
  topla() { this.kirli = false; G.solids = this.Ws.flatMap(W => W.yakinS ?? []); G.colliders = this.Ws.flatMap(W => W.yakinC ?? []); G.floors = this.Ws.flatMap(W => W.yakinF ?? []); for (const B of this.Bs) { if (B.yakin < B.R + 95) { const l = B.sol.map(e => e.o); G.solids.push(...l); if (B.yakin < B.R + 8) G.floors.push(...l); } if (B.yakin < B.R + 60) G.colliders.push(...B.col); } for (const O of this.sahneler) { G.solids.push(...O.sol); G.floors.push(...O.sol); G.colliders.push(...O.col); } }
  get sahneler() { return [...this.Ws, ...this.Bs].map(q => q.sahne).filter(Boolean); }
  casters = inside => { for (const W of this.Ws) W.casters(inside); };
  /** gölge veren bir parça kıpırdıyor mu: olay oynuyor, kapı açılıp kapanıyor, film sürüyor */
  get oynak() { return !!this.film || this.Ws.some(W => W.sahne?.akan.length) || this.Bs.some(B => B.sahne?.akan.length || Object.values(B.kapi).some(k => k.t != k.hedef || k.enkaz?.position.y > 0)); }
  get gruplar() { return this.film ? [this.film.grup] : [...this.Ws.map(W => W.group), ...this.Bs.map(B => B.group)]; }

  /** oyun sırasında: temizlik, kapılar, görev */
  tick(dt) {
    if (this.film) return; for (const O of this.sahneler) O.tick(dt); const Z = this.zincir; Z?.tick(dt); if (G.state != 'play') return; const temiz = Z ? Z.acik : !this.squad.left;
    const sq = this.squad, B = this.B, K = B.kapi, q = B.local(camera.position.x, camera.position.z, Q3), R = this.bolge, son = this.sira >> 1 == tane(this.L) - 1; sq.tick(dt); if (this.basla) { this.basla = false; this.duyur(); }
    const sag = G.enemies.filter(e => !e.dead && e.squad == sq), yakin = sq.gelecek == 0 && sag.length <= 3 && sag.length ? sag.reduce((a, e) => dist2(e) < dist2(a) ? e : a) : null;
    if (!this.icerde) {
      const kalan = this.W.len - this.s; if (!this.ic && kalan < 80) { this.ic = new Squad({ sira: this.sira + 1, n: this.pay[this.sira + 1], B, S: this }); this.ic.pencere(LOW ? 2 : 3); } if ((sq.left <= sq.total / 2 || Z && this.s > this.W.len * .4) && !son && !this.on) { this.on = true; onyukle(this.L, (this.sira >> 1) + 1); }
      if (temiz) { if (!this.acik) { this.acik = true; K.giris.isik(true); if (!Z) msg(`${this.ad} temizlendi`, 2.4); sfx.tone(440, 880, .3, .1, 'triangle'); } if (kalan < 15 && K.giris.git(1)) sfx.kapi?.(K.giris); this.yaz(R.gir ?? `${R.ana}: içeri gir`, K.giris, 1.2); if (q.z < K.giris.lz - K.giris.t0 - .9 && Math.abs(q.x - K.giris.lx) < 6 && P.y < B.y + 4) this.gir(); }
      else if (Z) { if (kalan < 7 && (this.nagT -= dt) < 0) { this.nagT = 7; msg('Kapı kilitli: önce görevi bitir', 2.6); } }
      else { this.yaz(`${R.isle ?? 'Bölgeyi temizle'} · ${sq.left} düşman`, yakin ?? K.giris, 1.2, yakin && 'kizil'); if (kalan < 7 && (this.nagT -= dt) < 0) { this.nagT = 7; msg(`Kapı kilitli: kalan ${sq.left} düşmanı temizle`, 2.6); } }
    } else {
      const s = this.sonra; if (this.tekrar > 0 && (this.tekrar -= dt) <= 0) this.hazirla((this.sira >> 1) + 1);
      if (s?.hazir && !s.gorunur) { s.bek = (s.bek ?? 0) + dt; A.copy(K.cikis.g.position).sub(camera.position).normalize(); if (camera.getWorldDirection(V).dot(A) < .25 || s.bek > 5 || camera.position.distanceTo(K.cikis.g.position) > 26) this.degis(); }
      if (temiz && (son || s?.gorunur)) { if (!this.acik) { this.acik = true; K.cikis.isik(true); K.cikis.git(1); sfx.kapi?.(K.cikis); if (!Z) msg(`${this.ad} temizlendi`, 2.4); sfx.tone(440, 880, .3, .1, 'triangle'); } this.yaz(R.cik ?? (son ? 'Çıkışa ulaş' : 'Çıkışa ulaş'), this.yolGoster(K.cikis), 1.2); if (Math.abs(P.y - 1.7 - K.cikis.y) < 1.6 && Math.abs(q.x - K.cikis.lx) < K.cikis.w / 2 + .6) { if (son && q.z < K.cikis.lz + 1.8) this.sonuc(); else if (!son && q.z < K.cikis.lz - .9) this.cik(); } }
      else if (Z && !temiz); else if (sq.left && !Z) this.yaz(`${R.ic ?? 'Binayı temizle'} · ${sq.left} düşman`, yakin ?? this.yolGoster(K.cikis), 1.1, yakin && 'kizil'); else this.yaz('Çıkış açılıyor…', K.cikis, 1.2);
    }
  }
  /** Binada çıkışa giden yolun birkaç metre ilerisi: merdiven ve kapılar böyle gösterilir */
  yolGoster(k) {
    const nav = this.B.nav; if ((this.yT = (this.yT ?? 0) - .016) > 0 && this.yN && this.yK == k) return this.yN; this.yT = .4; this.yK = k; if (nav.cikK != k) { nav.cikK = k; const u = this.B.local(k.x, k.z, {}), son = k.g ? nav.cikis : nav.bul(u.x, u.z, k.y - this.B.y, true); if (son < 0) return this.yN = k; const d = nav.cik = new Int16Array(nav.T).fill(-1), que = [son]; d[son] = 0; for (let h = 0; h < que.length; h++) { const j = que[h], c = j % nav.P, a = c / nav.M | 0, b = c % nav.M; for (const [x, y] of NB) { const o = nav.go(j, a, b, x, y); if (o >= 0 && d[o] < 0) { d[o] = d[j] + 1; que.push(o); } } } }
    let j = nav.player(); if (j < 0 || nav.cik[j] < 0) return this.yN = k; let i = 0; const y0 = nav.yy[j]; for (; i < 24 && nav.cik[j] > 0; i++) { const c = j % nav.P, a = c / nav.M | 0, b = c % nav.M; let e = j; for (const [x, y] of NB) { const o = nav.go(j, a, b, x, y); if (o >= 0 && nav.cik[o] >= 0 && nav.cik[o] < nav.cik[e]) e = o; } if (e == j) break; j = e; if (i > 9 && Math.abs(nav.yy[j] - y0) > 1.4) break; } if (nav.cik[j] < 4) return this.yN = k; const o = nav.yer(j); o.m = nav.cik[nav.player()] * nav.D; return this.yN = o;
  }
  yaz(t, k, dy, renk) { this.gorev = t; const o = k.g ? k.g.position : k; this.hedef = { x: o.x, y: o.y + dy + (k.g && k.squad ? .9 : .3), z: o.z, renk: renk || (this.acik ? 'yesil' : ''), m: k.m }; }
  duyur() { const n = this.squad.left, Z = this.zincir; if (Z?.adim) { if (!this.sira && !this.kayit) giris(this.L); msg(Z.adim.duyur || Z.adim.ad, 3.6); return; } if (!this.sira) { msg(`${this.L.name}: ${this.pay.reduce((a, b) => a + b, 0)} düşman, ${this.pay.length} bölge`, 3.4); giris(this.L); } else msg(`${this.ad} · ${n} düşman`, 3); }

  /* ---------- bölge değişimi ---------- */
  /** ölüler, ganimetler ve bombalar geride kalır */
  sil(hepsi) { for (const e of G.enemies) if (hepsi || e.dead || e.squad != this.ic) { scene.remove(e.g); e.body.dispose(); e.sil = true; } G.enemies = G.enemies.filter(e => !e.sil); for (const p of G.pickups) scene.remove(p); G.pickups = []; }
  ikmal() { const nade = P.nades < NADES.max; if (nade) P.nades++; P.hp = Math.min(100, P.hp + 35); }
  /** binaya girildi: kapı kapanır, sonraki bölge hazırlanmaya başlar */
  gir() {
    const B = this.B; B.kapi.giris.git(0); B.kapi.giris.isik(false); sfx.kapi?.(B.kapi.giris, 1); this.sil(); this.sira++; this.acik = this.on = false; this.squad = this.ic ?? new Squad({ sira: this.sira, n: this.pay[this.sira], B, S: this }); this.ic = null; this.yN = null; this.squad.last = null; this.ikmal(); this.zincirKur(); this.duyur(); const k = (this.sira >> 1) + 1; if (k < tane(this.L)) this.hazirla(k);
  }
  /** binadan çıkıldı: arkadaki bölge kapanır ve silinir */
  cik() {
    const eski = this.W, B = this.B, k = this.sira >> 1; B.kapi.cikis.isik(false); if (this.bolge.cokme) { B.kapi.cikis.cok(); } else { B.kapi.cikis.git(0); sfx.kapi?.(B.kapi.cikis, 1); } this.sil(true); this.sira++; this.W = this.sonra.W; this.B = this.sonra.B; this.ms = this.sonra.ms; this.sonra = null; this.acik = false; this.s = 0;
    this.Ws = this.Ws.filter(w => w != eski); eski.dispose(); this.Bs = this.Bs.filter(b => b == B || b == this.B ? true : (b.dispose(), false)); B.kabuk(); this.temizle(k + 1); this.kirli = true; this.squad = new Squad({ sira: this.sira, n: this.pay[this.sira], W: this.W, S: this }); this.ikmal(); this.zincirKur(); this.duyur(); this.bolgeSonu?.(); this.bolgeSonu = null;
  }
  /** sonraki bölgelerde geçmeyen model ve dokuları bellekten atar */
  temizle(k) {
    const L = this.L, kal = new Set([...ortakPaket(L), ANA(L.id, k - 1)]); for (let i = k; i < tane(L); i++) { const p = paket(L, i); for (const n of [...p.m, ...p.t]) kal.add(n); } const atildi = dropPack(kal);
    for (const [key, m] of this.ortak) if (m.userData.bina && !models[m.userData.bina] || atildi.some(n => n.startsWith('z_' + m.userData.doku + '_'))) { m.dispose(); this.ortak.delete(key); }
  }
  bitti() { const i = this.L.id; done[i] = 1; try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {} showMenu('bitti', 'MEKÂN TAMAMLANDI', this.L.son_yazi ? `${this.L.son_yazi} ${i < PLACES.length - 1 ? `Sıradaki: ${PLACES[i + 1].name}.` : ''}` : i < PLACES.length - 1 ? `Altı bölge de temizlendi. Sıradaki: ${PLACES[i + 1].name}.` : 'Son mekânı da temizledin.', i < PLACES.length - 1 ? 'Sonraki mekân' : 'Mekânlar'); }

  /** bulunulan bölgenin görev zincirini kurar; kayıt noktası varsa oradan */
  zincirKur() { const O = this.sahne, i = this.kayit?.sira == this.sira ? this.kayit.i : 0; if (!i) this.kayit = null; this.egim = 0; if (O?.basladi) O.yenile(); P.isle = false; this.zincir = O?.adim.length ? new Zincir(this, O, i) : null; }
  /** son bölge bitti: varsa kapanış filmi, sonra tamamlandı ekranı */
  sonuc() { if (!this.L.film || this.film) { this.bitti(); return; } this.sil(true); this.film = this.L.film(this, () => { this.film?.at(); this.film = null; this.bitti(); }); }
  /** oyuncuyu bölgenin başına (ya da kayıt noktasına) koyar, düşmanları yeniden dizer */
  basa(ilk) {
    if (ilk) this.kayit = null; this.zincirKur(); const kn = this.kayit?.yer; this.sil(true); const W = this.W, B = this.B, g = B.kapi.giris; let x, z, y, a; if (this.icerde) { const p = B.world(g.lx, g.lz - g.t0 - 1.1); x = p.x; z = p.z; y = B.kot(x, z, g.y); a = B.a; } else { const s = this.sira ? 1.6 : 3, [e0, e1] = W.lim(s), p = W.path.at(s, clamp(0, e0 + 1, e1 - 1), {}); x = p.x; z = p.z; y = W.floor(x, z); a = p.a; this.ic = null; } if (kn) { x = kn.x; z = kn.z; a = kn.a ?? a; y = this.icerde ? B.kot(x, z, kn.y) : W.floor(x, z); }
    Object.assign(P, { hp: 100, mags: fullMags(), swap: 0, rack: false, reload: 0, yaw: a, pitch: 0, vy: 0, air: false, ground: 0, jet: 0, jetUsed: false, taps: 0, tapAt: -9, nades: Math.max(ilk ? NADES.max : P.nades, NADES.start), toss: 0, duck: 0, low: false, y: y + 1.7 });
    this.acik = false; g.git(0, true); g.isik(false); if (!this.icerde || !this.sonra) { B.kapi.cikis.git(0, true); B.kapi.cikis.isik(false); } this.squad.reset(); if (kn && !this.icerde) this.squad.gec(W.path.project(x, z, kn.s ?? 0, {}).s); this.yN = null; this.basla = true; camera.position.set(x, P.y, z); camera.rotation.set(0, a, 0); camera.updateMatrixWorld(); this.s = this.icerde ? W.len + 2 : kn?.s ?? 1.6; W.last = null; W.last = { s: this.s, w: -99, x: 0, z: 0, yaw: 0 }; this.kirli = true; this.update(0); const d = this.acikYon(camera.position, a, y); if (d) { P.yaw = a + d; camera.rotation.set(0, P.yaw, 0); camera.updateMatrixWorld(); }
  }
  /** Doğulan yerde önü kapalıysa (duvar, olayın bıraktığı enkaz) en yakın açık yöne ne kadar dönmeli: ileri basınca karakter yerinde kalmasın */
  acikYon(o, a, feet) {
    let en = 0, eu = 0; for (const d of YON) { const x = -Math.sin(a + d), z = -Math.cos(a + d); A.copy(o); for (let i = 0; i < 12; i++) { A.x += x * .2; A.z += z * .2; collide(A, .45, feet, .25); } const u = (A.x - o.x) * x + (A.z - o.z) * z; if (u > 2) return d; if (u > eu + .3) { eu = u; en = d; } } return en;
  }
  dispose() { ayna.isin = null; this.film?.at(); this.film = null; for (const O of this.sahneler) O.at(); this.no = null; for (const [g] of this.isler) g.return?.(); this.isler = []; if (this.sonra && !this.sonra.gorunur) { this.sonra.W.dispose(); this.sonra.B.dispose(); } for (const W of this.Ws) W.dispose(); for (const B of this.Bs) B.dispose(); for (const m of this.ortak.values()) m.dispose(); this.ortak.clear(); this.Ws = []; this.Bs = []; }
}
const YON = [0, .5, -.5, 1, -1, 1.6, -1.6, 2.3, -2.3, Math.PI], Q = {}, Q2 = {}, Q3 = {}, UP = new THREE.Vector3(0, 1, 0), A = new THREE.Vector3(), V = new THREE.Vector3(), dist2 = e => e.g.position.distanceToSquared(camera.position);
/** hikâyeden çıkış: mekânı bellekten atar */
export function closeStory() { if (!G.story) return; G.story.dispose(); G.story = null; G.groundY = G.floorY = () => 0; G.solids = []; G.colliders = []; if (fall) weather({}); }
/** Mekânı kurar. sira: başlanacak bölge (0..5) */
export function buildPlace(i, sira = 0) {
  const L = PLACES[i], t0 = performance.now(), k = sira >> 1; closeStory(); dropIsland(); clearActors(); kusan(L, LOW); takeGuns(LOW); setMood(i, L); setLit(L.dust); const S = new Story(L); let once = null;
  if (k) { const W0 = new World(bol(L, k - 1), new Path([[30, 0]], 30), S.ortak); W0.glow = makeKit(W0).glow(0xffffff, 3); once = new Ana(ANA(i, k - 1), W0, { x: 0, y: 0, z: 0, a: 0 }); bitir(once.kur()); scene.add(once.group); once.kabuk(); S.Bs.push(once); }
  const r = bitir(S.kur(k, once)); S.W = r.W; S.B = r.B; S.al(r); S.sira = sira; G.story = S; G.groundY = S.ground; G.floorY = S.floor; if (!r.W.deniz) setSeaWorld(null); weather(L);
  S.squad = new Squad(S.icerde ? { sira, n: S.pay[sira], B: S.B, S } : { sira, n: S.pay[sira], W: S.W, S }); S.basa(true); S.ms = performance.now() - t0; G.uyku = false; return S.W;
}
/** deneme: mekânı doğrudan bir bölgesinden açar */
export async function bolgeAc(i, sira = 0) { const k = sira >> 1; if (G.story) closeStory(); await yerAc(PLACES[i]); await yukle(PLACES[i], k ? [k - 1, k] : [0]); return buildPlace(i, sira); }
/* patlayan tüpler: her 90 metrede bir, engelsiz bir kenarda */
function tubeSpots(W) {
  const out = []; for (let s = 50; s < W.len - 20; s += 80) for (let t = 0; t < 30; t++) { const q = s + W.rr(-20, 20), [a, b] = W.edges(q), g = W.rnd() < .5; if (W.zones[W.zoneAt(q)].noTube) break; const l = g ? a + W.rr(1, 2.2) : b - W.rr(1, 2.2), p = W.path.at(q, l, {}); if (W.col.some(c => Math.abs(c.s - q) < 12 && Math.hypot(c.x - p.x, c.z - p.z) < (c.hx ? Math.hypot(c.hx, c.hz) : c.r) + (b - a < 8 ? 2 : 1.1)) || W.dolu(q, l, 1, 3)) continue; out.push({ x: p.x, y: W.h(q, l) + W.deck(q, l), z: p.z, s: q }); break; } return out;
}
/** yaralanıp düşünce: bölgenin başından */
export function revive() { G.story.basa(); }
/** @returns yerinde yeniden başladı mı (yoksa mekân baştan yüklenir) */
export function restartPlace() { const S = G.story; clearActors(); if (S.sira == 0) { S.basa(true); return true; } choose(S.L.id, true); return false; }

/* ---------- menü ---------- */
let busy = 0;
/** başlangıç yazısı: yer, tarih ve görev */
let girisT; function giris(p) { const e = $('giris'); e.innerHTML = `<b>${p.name}</b><i>${p.yer} · ${p.tarih}</i><span>${p.desc}</span>`; e.className = 'ac'; clearTimeout(girisT); girisT = setTimeout(() => e.className = '', 9000); }
export function openPlaces() {
  showMenu('hikaye', 'HİKÂYE BÖLÜMÜ', 'On mekân, her biri altı bölge: dış alanlar ve içinden geçilen çok katlı binalar. Bir bölgeyi temizleyince sonrakinin kapısı açılır.', '');
  $('yerler').innerHTML = PLACES.map((p, i) => `<li><button data-i="${i}"><img alt="" width="480" height="270" src="./assets/ui/yer${i}-m.webp"><small>${p.tarih}</small><b>${p.name}</b><span>${p.desc}</span><i>${total(i)} düşman</i>${done[i] ? '<em>Tamamlandı</em>' : ''}</button></li>`).join('');
}
/** @param yine tanıtım videosu oynatılmaz  @param sira başlanacak bölge (0..5) */
export async function choose(i, yine, sira = 0) {
  if (!yine) tanit(i); const L = PLACES[i], n = ++busy, go = $('go'); showMenu('yer', L.name.toLocaleUpperCase('tr'), `${L.yer}, ${L.tarih}. ${L.desc}`, 'Yükleniyor… %0'); cover('yer' + i); go.disabled = true; go.style.setProperty('--p', 0); tanitimDurum(go.textContent);
  try {
    if (G.story) closeStory(); await yerAc(L); if (n != busy) return; await yukle(L, sira > 1 ? [(sira >> 1) - 1, sira >> 1] : [0], p => { if (n == busy) { go.textContent = `Yükleniyor… %${Math.round(p * 92)}`; go.style.setProperty('--p', p * .92); tanitimDurum(go.textContent); } });
    if (n != busy) return; go.textContent = 'Mekân kuruluyor…'; tanitimDurum(go.textContent); go.style.setProperty('--p', .96); await new Promise(r => setTimeout(r, 40)); if (n != busy) return;
    buildPlace(i, sira); prepLimbs(); menuInfo(); precompile(); await new Promise(r => setTimeout(r, 30)); if (n != busy) return; warm(); sabitle(); await new Promise(r => setTimeout(r, 60)); if (n != busy) return; go.disabled = false; go.textContent = 'Başla'; tanitimDurum('Mekân hazır');
  } catch (e) { console.error('mekân yüklenemedi', e); if (n == busy && G.story) closeStory(); if (n == busy) go.textContent = 'Yüklenemedi: yeniden dene', tanitimDurum('Mekân yüklenemedi'), go.disabled = false, G.state = 'yerHata'; }
}
$('yerler').onclick = e => { const b = e.target.closest('button'); if (b) { audio(); choose(+b.dataset.i); } };
/** ana menüye dönüş */
export async function home() {
  const n = ++busy, go = $('go'); go.disabled = false; ana(); if (!adaEksik(G.level)) { G.uyku = false; return; } const ad = go.textContent, y = p => { if (n == busy) { go.textContent = `Adalar yükleniyor… %${Math.round(p * 100)}`; go.style.setProperty('--p', p); } };
  go.disabled = true; y(0); if (G.story) { closeStory(); clearActors(); } adaKiligi(); takeGuns(); dropPack(new Set()); // hikâyenin paketi bırakılır, adaların dokuları geri gelir
  try { await uyandir(adaIcin(G.level), y); if (n == busy) { G.uyku = false; go.disabled = false; go.textContent = ad; } } catch (e) { console.error('adalar yüklenemedi', e); if (n == busy) { go.disabled = false; go.textContent = 'Yüklenemedi: yeniden dene'; G.state = 'adaHata'; } }
}
const ana = () => showMenu('menu', 'ADA HAREKÂTI', 'Üç ada, her adada üç dalga. Her dalga bir öncekinden zor.', 'Oyuna başla');
$('storyBtn').onclick = () => { audio(); G.state == 'hikaye' ? home() : (busy++, $('go').disabled = false, openPlaces()); };
/** @returns hikâye durumunda "go" düğmesi işlendi mi */
export function storyGo() {
  const i = G.story?.place.id; if (G.state == 'yer' || (G.state == 'pause' && G.story)) { play(); return true; } if (G.state == 'yerHata') { openPlaces(); return true; } if (G.state == 'adaHata') { home(); return true; }
  if (G.state == 'bitti') { i < PLACES.length - 1 ? choose(i + 1) : openPlaces(); return true; } if (G.state == 'dead' && G.story) { revive(); play(); return true; } if (G.story) closeStory(); return false;
}
