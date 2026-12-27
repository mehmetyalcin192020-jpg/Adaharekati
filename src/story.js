/* Hikâye bölümü: çizgisel mekânların yüklenmesi, yürütülmesi, havası ve menüsü */
import * as THREE from 'three';
import { $, clamp } from './utils.js';
import { G, NADES, P, fullMags } from './state.js';
import { scene, camera, renderer, setMood, LOW } from './scene.js';
import { loadPack } from './assets.js';
import { tanit, tanitimDurum } from './tanitim.js';
import { setLit } from './effects.js';
import { setSeaWorld, followSea } from './sea.js';
import { dropIsland } from './island.js';
import { placeTubes } from './tubes.js';
import { Path } from './path.js';
import { World } from './world.js';
import { makeKit } from './kit.js';
import { PLACES } from './places.js';
import { audio } from './audio.js';
import { cast } from './bvh.js';
import { warm, precompile } from './isinma.js';
import { clearActors, msg, play, showMenu, cover, menuInfo } from './game.js';
import { kusan, packOf } from './donem.js';
import { takeGuns } from './gun.js';
import { prepLimbs } from './character.js';
import { Squad, total } from './squad.js';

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

/* ---------- mekân ---------- */
class Story {
  constructor(W) { this.W = W; this.s = 0; this.nagT = 0; }
  get place() { return this.W.L; }
  /** oyuncuyu koridorun içinde tutar */
  clamp(pos, rad, hint = this.s) {
    const W = this.W, p = W.path.project(pos.x, pos.z, hint, Q), [a, b] = W.lim(p.s), l = clamp(p.l, a + rad, b - rad), s = clamp(p.s, .5, W.len + 4); if (l == p.l && s == p.s) return;
    const q = W.path.at(s, l, Q2); let d = Math.hypot(q.x - pos.x, q.z - pos.z), x = q.x, z = q.z; for (const r of W.rooms) { // bina içi ve kapı önü de yürünür
      if (!r.pad || Math.abs(p.s - r.s) > r.R) continue; const o = W.local(r, pos.x, pos.z), u = clamp(o.x, .1 - r.w / 2, r.w / 2 - .1), v = clamp(o.z, .1 - r.d / 2, r.d / 2 + 3.5), e = Math.hypot(u - o.x, v - o.z); if (e < d) { d = e; x = r.x + u * r.c + v * r.n; z = r.z - u * r.n + v * r.c; } } pos.x = x; pos.z = z;
  }
  /** her karede: çevreyi doldur, ilerlemeyi ölç */
  update(dt) {
    const p = this.W.update(camera.position, camera.rotation.y); this.s = p.s; followSea(camera.position.x, camera.position.z);
    if (fall) { fall.material.uniforms.t.value = G.time; fall.material.uniforms.h.value = renderer.domElement.height; const u = fall.material.uniforms.k, w = this.roof ? 0 : 1; if ((this.rt = (this.rt ?? 0) - dt) < 0) { this.rt = .25; this.roof = !!cast(G.floors, camera.position, UP, 12); } u.value += (w - u.value) * Math.min(1, dt * 3); }
  }
  /** oyun sırasında: bitişe varıldı mı */
  tick(dt) {
    const sq = this.squad; sq.tick(dt);
    const z = this.W.zones[this.W.zoneAt(clamp(this.s, 0, this.W.len))]; if (z != this.zone) { this.zone = z; this.enter(z); }
    if (this.s > this.W.len - 1.5 && sq.left) { sq.hunt = true; if ((this.nagT -= dt) < 0) { this.nagT = 6; msg(`Çıkış için kalan ${sq.left} düşmanı temizle`, 3); } }
    else if (this.s > this.W.len - 1) { const i = this.place.id; done[i] = 1; try { localStorage.setItem(KEY, JSON.stringify(done)); } catch (e) {} showMenu('bitti', 'MEKÂN TAMAMLANDI', i < PLACES.length - 1 ? `${sq.total} düşmanın hepsi temizlendi. Sıradaki: ${PLACES[i + 1].name}.` : 'Son mekânı da temizledin.', i < PLACES.length - 1 ? 'Sonraki mekân' : 'Mekânlar'); }
  }
  /** yeni bölgeye ilk giriş: adı ve küçük ikmal */
  enter(z) {
    const first = !this.squad.zones.has(z), start = !this.squad.zones.size; this.squad.zones.add(z); if (start) { msg(`${this.squad.total} düşman var`, 3.4); giris(this.place); return; }
    const nade = first && P.nades < NADES.max; if (nade) P.nades++; if (first) P.hp = Math.min(100, P.hp + 25); if (z.name) msg(z.name + (nade ? ' · +1 bomba' : ''), 2.6);
  }
  dispose() { this.W.dispose(); }
}
const Q = {}, Q2 = {}, UP = new THREE.Vector3(0, 1, 0);
/** hikâyeden çıkış: mekânı bellekten atar */
export function closeStory() { if (!G.story) return; G.story.dispose(); G.story = null; G.groundY = G.floorY = () => 0; G.solids = []; G.colliders = []; if (fall) weather({}); }
export function buildPlace(i) {
  const L = PLACES[i], t0 = performance.now(); closeStory(); dropIsland(); clearActors(); kusan(L, LOW); takeGuns(LOW); const path = new Path(L.turns, 1650, L.R ?? 90), W = new World(L, path); setMood(i, L); setLit(L.dust);
  for (const [n, s, g, o] of L.bina) W.room(n, s, g, o); const K = makeKit(W); W.glow = K.glow(0xffffff, 3); const lay = () => { for (const z of W.zones) L.build[z.type]?.(z.s0, z.s1, K, W, z); }; W.dry = true; lay(); W.reset(); lay(); W.build();
  G.story = new Story(W); G.groundY = W.ground; G.floorY = W.floor; const tubes = tubeSpots(W); W.finish(); placeTubes(tubes, W); setSeaWorld(W); weather(L); G.story.squad = new Squad(W, G.story); toStart(); W.ms = performance.now() - t0; return W;
}
/* patlayan tüpler: her 110 metrede bir, engelsiz bir kenarda */
function tubeSpots(W) {
  const out = []; for (let s = 70; s < W.len - 30; s += 110) for (let t = 0; t < 30; t++) { const q = s + W.rr(-20, 20), [a, b] = W.edges(q), g = W.rnd() < .5; if (W.zones[W.zoneAt(q)].noTube) break; const l = g ? a + W.rr(1, 2.2) : b - W.rr(1, 2.2), p = W.path.at(q, l, {}); if (W.col.some(c => Math.abs(c.s - q) < 12 && Math.hypot(c.x - p.x, c.z - p.z) < (c.hx ? Math.hypot(c.hx, c.hz) : c.r) + (b - a < 8 ? 2 : 1.1)) || W.roomAt(q, l, 1, 3)) continue; out.push({ x: p.x, y: W.h(q, l) + W.deck(q, l), z: p.z, s: q }); break; } return out;
}
function toStart(s = 2) {
  const W = G.story.W, [a, b] = W.edges(s), p = W.path.at(s, (a + b) / 2, {}); Object.assign(P, { hp: 100, mags: fullMags(), swap: 0, rack: false, reload: 0, yaw: p.a, pitch: 0, vy: 0, air: false, ground: 0, jet: 0, jetUsed: false, taps: 0, tapAt: -9, nades: NADES.max, toss: 0, duck: 0, low: false }); G.story.s = s; G.story.zone = null; W.last = { s, w: s, x: 0, z: 0, yaw: 0 }; P.y = W.ground(p.x, p.z) + 1.7; camera.position.set(p.x, P.y, p.z); camera.rotation.y = P.yaw; W.last = null; W.update(camera.position, P.yaw, true);
}
export const restartPlace = () => { clearActors(); toStart(); G.story.squad.reset(); };
/** yaralanıp düşünce: çevrede düşman yokken geçilen son noktadan sürdür */
export function revive() {
  const p = G.story.squad.retry(); if (!p) toStart(); else { const W = G.story.W; Object.assign(P, { y: p.y, yaw: p.yaw, pitch: 0, vy: 0, air: false, jet: 0, jetUsed: false, taps: 0, toss: 0, reload: 0, mags: fullMags(), swap: 0, rack: false, low: false }); camera.position.set(p.x, p.y, p.z); G.story.s = p.s; W.last = null; W.path.project(p.x, p.z, p.s, Q); W.last = { s: p.s, w: -99, x: 0, z: 0, yaw: 0 }; W.update(camera.position, P.yaw, true); }
  P.hp = 100; P.nades = Math.max(P.nades, NADES.start);
}

/* ---------- menü ---------- */
let busy = 0;
/** başlangıç yazısı: yer, tarih ve görev */
let girisT; function giris(p) { const e = $('giris'); e.innerHTML = `<b>${p.name}</b><i>${p.yer} · ${p.tarih}</i><span>${p.desc}</span>`; e.className = 'ac'; clearTimeout(girisT); girisT = setTimeout(() => e.className = '', 9000); }
export function openPlaces() {
  showMenu('hikaye', 'HİKÂYE BÖLÜMÜ', 'On mekân, her biri baştan sona düşmanlarla dolu bir yol. İlerledikçe yenileri gelir; çıkmak için hepsini temizle.', '');
  $('yerler').innerHTML = PLACES.map((p, i) => `<li><button data-i="${i}"><img alt="" width="480" height="270" src="./assets/ui/yer${i}-m.webp"><small>${p.tarih}</small><b>${p.name}</b><span>${p.desc}</span><i>${total(i)} düşman</i>${done[i] ? '<em>Tamamlandı</em>' : ''}</button></li>`).join('');
}
export async function choose(i) {
  tanit(i); const L = PLACES[i], n = ++busy, go = $('go'); showMenu('yer', L.name.toLocaleUpperCase('tr'), `${L.yer}, ${L.tarih}. ${L.desc}`, 'Yükleniyor… %0'); cover('yer' + i); go.disabled = true; go.style.setProperty('--p', 0);
  try {
    await loadPack(['bn' + i, 'parca', ...packOf(L, LOW), ...L.models], [...new Set([...L.texs.flatMap(t => LOW ? [`z_${t}_renk`, `z_${t}_normal`] : [`z_${t}_renk`, `z_${t}_normal`, `z_${t}_orm`]), L.sky])], p => { if (n == busy) { go.textContent = `Yükleniyor… %${Math.round(p * 92)}`; go.style.setProperty('--p', p * .92); tanitimDurum(go.textContent); } }, Math.min(8, renderer.capabilities.getMaxAnisotropy()));
    if (n != busy) return; go.textContent = 'Mekân kuruluyor…'; tanitimDurum(go.textContent); go.style.setProperty('--p', .96); await new Promise(r => setTimeout(r, 40)); if (n != busy) return;
    buildPlace(i); prepLimbs(); menuInfo(); precompile(); await new Promise(r => setTimeout(r, 30)); if (n != busy) return; warm(); await new Promise(r => setTimeout(r, 60)); if (n != busy) return; go.disabled = false; go.textContent = 'Başla'; tanitimDurum('Mekân hazır');
  } catch (e) { console.error('mekân yüklenemedi', e); if (n == busy && G.story) closeStory(); if (n == busy) go.textContent = 'Yüklenemedi: yeniden dene', tanitimDurum('Mekân yüklenemedi'), go.disabled = false, G.state = 'yerHata'; }
}
$('yerler').onclick = e => { const b = e.target.closest('button'); if (b) { audio(); choose(+b.dataset.i); } };
/** ana menüye dönüş */
export function home() { busy++; $('go').disabled = false; showMenu('menu', 'ADA HAREKÂTI', 'Üç ada, her adada üç dalga. Her dalga bir öncekinden zor.', 'Oyuna başla'); }
$('storyBtn').onclick = () => { audio(); G.state == 'hikaye' ? home() : (busy++, $('go').disabled = false, openPlaces()); };
/** @returns hikâye durumunda "go" düğmesi işlendi mi */
export function storyGo() {
  const i = G.story?.place.id; if (G.state == 'yer' || (G.state == 'pause' && G.story)) { play(); return true; } if (G.state == 'yerHata') { openPlaces(); return true; }
  if (G.state == 'bitti') { i < PLACES.length - 1 ? choose(i + 1) : openPlaces(); return true; } if (G.state == 'dead' && G.story) { revive(); play(); return true; } if (G.story) closeStory(); return false;
}
