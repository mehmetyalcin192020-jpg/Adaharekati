/* Ekran göstergeleri */
import { Vector3 } from 'three';
import { $ } from './utils.js';
import { G, GUNS, P } from './state.js';
import { camera } from './scene.js';
import { spread } from './recoil.js';

const cross = [...$('cross').children], hit = $('hit'), ticks = [...hit.children], dirs = [...$('dirs').children].map(el => ({ el, t: 0, src: null }));
const HIT = { body: { c: '#ffffff', d: .18, s: 1 }, head: { c: '#ffd23f', d: .26, s: 1.35 }, kill: { c: '#ff3b2f', d: .42, s: 1.6 } };
let ht = 0, hk = HIT.body, di = 0, gap = 8;
export function hitMarker(kind) { if (hk == HIT.kill && ht > .2 && kind != 'kill') return; hk = HIT[kind]; ht = hk.d; hit.style.color = hk.c; }
export function damageFrom(src) { const d = dirs[di = (di + 1) % dirs.length]; d.t = 1.1; d.src = { x: src.x, z: src.z }; }
const msgE = $('msg'), pop = $('pop'); let pt = 0, sum = 0;
/** öldürünce nişangâhın yanında biriken puan */
export function scorePop(n, head) { sum = pt > 0 ? sum + n : n; pt = 1.1; pop.textContent = '+' + sum; pop.className = head ? 'head' : ''; }
export const resetHud = () => { ht = 0; dirs.forEach(d => d.t = 0); };

/* aynı değer yeniden yazılmaz: tarayıcı boşuna yerleşim ve boya hesaplamaz */
const was = new Map(), put = (el, k, v) => { let m = was.get(el); if (!m) was.set(el, m = {}); if (m[k] !== v) { m[k] = v; if (k == 'textContent' || k == 'className') el[k] = v; else el.style[k] = v; } };
const [topE, hpE, ammoE, nadeE, crossE, hurtE, gunE] = ['top', 'hp', 'ammo', 'nade', 'cross', 'hurt', 'silah'].map($);
const gorevE = $('gorev'), isE = $('isaret'), isM = isE.lastElementChild, HV = new Vector3(); let gorevT = 0;
/** görev yazısı ve gidilecek yerin ekrandaki işareti (kadraj dışındaysa kenarda ok) */
function isaret(S) {
  const h = S?.hedef, on = !!h && G.state == 'play'; put(gorevE, 'opacity', on ? 1 : 0); put(isE, 'opacity', on ? 1 : 0); if (!on) return; put(gorevE, 'textContent', S.gorev); put(isE, 'className', h.renk || ''); HV.set(h.x, h.y, h.z); const d = HV.distanceTo(camera.position); HV.project(camera); const arka = HV.z > 1, w = innerWidth, k = innerHeight; let x = HV.x * (arka ? -1 : 1), y = HV.y * (arka ? -1 : 1); const dis = arka || Math.abs(x) > .9 || Math.abs(y) > .8;
  if (dis) { const m = Math.max(Math.abs(x) / .9, Math.abs(y) / .72, 1e-3); x /= m; y /= m; } put(isE, 'transform', `translate(${((x * .5 + .5) * w).toFixed(1)}px,${((.5 - y * .5) * k).toFixed(1)}px)`); put(isM, 'textContent', Math.round(h.m ?? d) + ' m');
}
const istE = $('istem'), istP = istE.firstElementChild, istY = istE.lastElementChild, sayE = $('sayac'), isleB = $('bIsle'); let istP0 = -1;
/** el sürülecek nesnenin yazısı ve ilerleme halkası, geri sayım, dokunmatikte TUT düğmesi */
function gorevUI(Z) {
  const t = G.state == 'play' ? Z?.istem : null, s = G.state == 'play' || G.state == 'pause' ? Z?.sayac ?? null : null; put(istE, 'opacity', t ? 1 : 0); put(isleB, 'display', t ? 'block' : 'none'); if (t) { put(istY, 'textContent', t.yazi); if (t.p != istP0) istP.style.setProperty('--p', (istP0 = t.p) * 100 + '%'); }
  put(sayE, 'opacity', s == null ? 0 : 1); if (s != null) { put(sayE, 'textContent', `${s / 60 | 0}:${String(Math.ceil(s) % 60).padStart(2, '0')}`.replace(/^(\d):00$/, (m, d) => Math.ceil(s) == 60 ? '1:00' : m)); put(sayE, 'className', s < 10 ? 'az' : ''); }
}
export function updateHud(dt) {
  const alive = G.enemies.filter(e => !e.dead), boss = alive.find(e => e.type == 'boss');
  if (G.story) { const S = G.story; put(topE, 'textContent', `Bölge ${S.sira + 1} / ${S.pay.length}: ${S.ad} · ` + (S.zincir ? `Görev ${Math.min(S.zincir.i + 1, S.zincir.n)} / ${S.zincir.n}` : `Kalan düşman ${S.squad.left} / ${S.squad.total}`) + (boss ? ` · Komutan %${Math.ceil(boss.hp / boss.max * 100)}` : '')); }
  else put(topE, 'textContent', `Bölüm ${G.level + 1} · Dalga ${Math.max(G.wave, 1)}/3 · Düşman ${G.queue.length + alive.length} · Skor ${G.score}` + (boss ? ` · Komutan %${Math.ceil(boss.hp / boss.max * 100)}` : ''));
  isaret(G.story); gorevUI(G.story?.zincir);
  put(hpE, 'width', P.hp + '%'); put(hpE, 'background', P.hp < 35 ? '#ff4d3d' : '#5fe07a');
  put(ammoE, 'textContent', P.reload > 0 && !GUNS[P.wp].tek ? '…' : `${P.ammo} / ${GUNS[P.wp].mag}`); put(ammoE, 'className', P.ammo <= (GUNS[P.wp].tek ? 1 : 6) && P.reload <= 0 ? 'low' : ''); put(gunE, 'textContent', GUNS[P.wp].name);

  put(nadeE, 'textContent', 'Bomba × ' + P.nades); put(nadeE, 'className', P.nades ? '' : 'none');

  /* nişangâh gerçek saçılmayı gösterir */
  const want = Math.max(3, Math.tan(spread()) / Math.tan(camera.fov * Math.PI / 360) * innerHeight / 2);
  gap += (want + P.kick * 3 - gap) * Math.min(1, dt * 22); put(crossE, 'opacity', P.aim && P.reload <= 0 ? 0 : 1); const gp = gap.toFixed(1), gm = (-gap - 8).toFixed(1);
  cross.forEach((n, i) => { put(n, i < 2 ? 'top' : 'left', (i & 1 ? gp : gm) + 'px'); });

  /* isabet işareti: dışarıdan içeri kapanır */
  ht = Math.max(0, ht - dt); const k = ht / hk.d; put(hit, 'opacity', Math.min(1, k * 2.2));
  if (ht) { const r = (9 + k * k * 9) * hk.s; ticks.forEach((n, i) => { n.style.transform = `rotate(${45 + i * 90}deg) translateY(${-r}px) scaleY(${hk.s})`; }); }

  pt = Math.max(0, pt - dt); put(pop, 'opacity', Math.min(1, pt * 3)); if (pt) pop.style.transform = `translate(26px,${-34 - (1.1 - pt) * 14}px) scale(${1 + Math.max(0, pt - .95) * 3})`;

  for (const d of dirs) {
    d.t = Math.max(0, d.t - dt); put(d.el, 'opacity', Math.min(.9, d.t * 1.4));
    if (d.t) { const a = Math.atan2(d.src.x - camera.position.x, d.src.z - camera.position.z) - P.yaw; d.el.style.transform = `rotate(${Math.PI - a}rad)`; }
  }
  P.hurt = Math.max(0, P.hurt - dt * 2); put(hurtE, 'opacity', Math.max(P.hurt * .8, P.hp < 30 ? .4 : 0));
  G.msgT -= dt; if (G.msgT <= 0 && msgE.style.opacity != 0) msgE.style.opacity = 0;
}
