/* Ekran göstergeleri */
import { $ } from './utils.js';
import { G, P } from './state.js';
import { camera } from './scene.js';
import { spread } from './recoil.js';

const cross = [...$('cross').children], hit = $('hit'), ticks = [...hit.children], dirs = [...$('dirs').children].map(el => ({ el, t: 0, src: null }));
const HIT = { body: { c: '#ffffff', d: .18, s: 1 }, head: { c: '#ffd23f', d: .26, s: 1.35 }, kill: { c: '#ff3b2f', d: .42, s: 1.6 } };
let ht = 0, hk = HIT.body, di = 0, gap = 8;
export function hitMarker(kind) { if (hk == HIT.kill && ht > .2 && kind != 'kill') return; hk = HIT[kind]; ht = hk.d; hit.style.color = hk.c; }
export function damageFrom(src) { const d = dirs[di = (di + 1) % dirs.length]; d.t = 1.1; d.src = { x: src.x, z: src.z }; }
const pop = $('pop'); let pt = 0, sum = 0;
/** öldürünce nişangâhın yanında biriken puan */
export function scorePop(n, head) { sum = pt > 0 ? sum + n : n; pt = 1.1; pop.textContent = '+' + sum; pop.className = head ? 'head' : ''; }
export const resetHud = () => { ht = 0; dirs.forEach(d => d.t = 0); };

export function updateHud(dt) {
  const alive = G.enemies.filter(e => !e.dead), boss = alive.find(e => e.type == 'boss');
  if (G.story) { const S = G.story, m = Math.max(0, Math.min(S.W.len, Math.round(S.s))); $('top').textContent = `${S.place.name} · ${m} / ${S.W.len} m · Kalan düşman ${S.squad.left} / ${S.squad.total}` + (boss ? ` · Komutan %${Math.ceil(boss.hp / boss.max * 100)}` : ''); }
  else $('top').textContent = `Bölüm ${G.level + 1} · Dalga ${Math.max(G.wave, 1)}/3 · Düşman ${G.queue.length + alive.length} · Skor ${G.score}` + (boss ? ` · Komutan %${Math.ceil(boss.hp / boss.max * 100)}` : '');
  $('hp').style.width = P.hp + '%'; $('hp').style.background = P.hp < 35 ? '#ff4d3d' : '#5fe07a';
  $('ammo').textContent = P.reload > 0 ? '…' : P.ammo + ' / ∞'; $('ammo').className = P.ammo <= 6 && P.reload <= 0 ? 'low' : '';

  $('nade').textContent = 'Bomba × ' + P.nades; $('nade').className = P.nades ? '' : 'none';

  /* nişangâh gerçek saçılmayı gösterir */
  const want = Math.max(3, Math.tan(spread()) / Math.tan(camera.fov * Math.PI / 360) * innerHeight / 2);
  gap += (want + P.kick * 3 - gap) * Math.min(1, dt * 22); $('cross').style.opacity = P.aim && P.reload <= 0 ? 0 : 1;
  cross.forEach((n, i) => { if (i < 2) n.style.top = (i ? gap : -gap - 8) + 'px'; else n.style.left = (i == 3 ? gap : -gap - 8) + 'px'; });

  /* isabet işareti: dışarıdan içeri kapanır */
  ht = Math.max(0, ht - dt); const k = ht / hk.d; hit.style.opacity = Math.min(1, k * 2.2);
  if (ht) { const r = (9 + k * k * 9) * hk.s; ticks.forEach((n, i) => { n.style.transform = `rotate(${45 + i * 90}deg) translateY(${-r}px) scaleY(${hk.s})`; }); }

  pt = Math.max(0, pt - dt); pop.style.opacity = Math.min(1, pt * 3); if (pt) pop.style.transform = `translate(26px,${-34 - (1.1 - pt) * 14}px) scale(${1 + Math.max(0, pt - .95) * 3})`;

  for (const d of dirs) {
    d.t = Math.max(0, d.t - dt); d.el.style.opacity = Math.min(.9, d.t * 1.4);
    if (d.t) { const a = Math.atan2(d.src.x - camera.position.x, d.src.z - camera.position.z) - P.yaw; d.el.style.transform = `rotate(${Math.PI - a}rad)`; }
  }
  P.hurt = Math.max(0, P.hurt - dt * 2); $('hurt').style.opacity = Math.max(P.hurt * .8, P.hp < 30 ? .4 : 0);
  G.msgT -= dt; if (G.msgT <= 0) $('msg').style.opacity = 0;
}
