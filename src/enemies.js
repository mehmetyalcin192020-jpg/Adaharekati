/* Düşmanlar: yapay zekâ, isabet tepkisi ve düşme */
import * as THREE from 'three';
import { rand, clamp, Spring } from './utils.js';
import { EASE, G, P, R } from './state.js';
import { scene, camera, LOW, shadowDirty } from './scene.js';
import { Soldier } from './character.js';
import { tracer, muzzleFx, muzzleGlow, dustRing, pool, addFx, drip, gush, gore } from './effects.js';
import { sfx } from './audio.js';
import { hurt } from './game.js';
import { blocked } from './bvh.js';
import { ELDE, KILIK } from './donem.js';
import { ROLE, brain, think } from './tactics.js';

export const TYPES = {
  rusher: { hp: 60, speed: 4.4, dmg: 3, score: 100, mass: .85 },
  gunner: { hp: 100, speed: 2.6, dmg: 4, score: 150, mass: 1 },
  heavy: { hp: 280, speed: 1.9, dmg: 3.5, score: 300, mass: 2.2 },
  boss: { hp: 1800, speed: 2, dmg: 5, score: 2000, mass: 5 },
};
const OUT = { x: 0, z: 0 }, Y = new THREE.Vector3(0, 1, 0), T1 = new THREE.Vector3(), T2 = new THREE.Vector3();

/** @param at hikâyede doğma yeri {x, y, z, s, l}; adada kıyıdan rastgele gelir */
export function spawn(type, diff, at, nav) {
  const w = ELDE[KILIK.silah[type]], t = { ...TYPES[type], ...w.t }, g = new THREE.Group(), body = new Soldier(type); g.add(body.root); g.userData.body = body; // g: konum ve yön
  const s = type == 'heavy' ? at ? 1.09 : 1.2 : type == 'boss' ? at ? 1.12 : 1.6 : rand(.97, 1.04); g.scale.setScalar(s);
  let x = at?.x, z = at?.z, n = 0; if (!at) do { const a = rand(0, 6.283), d = rand(R - 16, R - 4); x = Math.cos(a) * d; z = Math.sin(a) * d; n++; }
  while (n < 40 && (Math.hypot(x - camera.position.x, z - camera.position.z) < 22 || G.colliders.some(c => Math.hypot(c.x - x, c.z - z) < c.r + .8)));
  g.position.set(x, at?.y ?? 0, z); g.rotation.y = Math.atan2(camera.position.x - x, camera.position.z - z); scene.add(g);
  const e = { type, t, ses: w.ses, rol: { ...ROLE[type], ...w.r }, g, body, parts: body.parts, weapon: body.gun, s, hp: t.hp * (type == 'boss' ? 1 : diff), diff, cool: rand(.8, 2), flinch: 0, flashT: 0, dead: false, deadT: 0, lame: 0, stun: 0, drip: 0, cry: 0, sees: false, seeT: rand(0, .15), aim: 0, pitch: 0,
    vel: new THREE.Vector3(), // o anki yürüyüş hızı
    kv: new THREE.Vector3(),  // isabetin ittiği hız
    sp: { x: new Spring(150, 11), z: new Spring(150, 11), y: new Spring(130, 12), hx: new Spring(210, 11), hz: new Spring(210, 11), l0: new Spring(150, 12), l1: new Spring(150, 12), a0: new Spring(130, 9), a1: new Spring(130, 9), kick: new Spring(260, 18) } };
  e.max = e.hp; e.nav = nav; brain(e, at && Math.min(48, G.story.W.L.fog[1] * .38)); if (at) nav.init(e, at); e.parts.forEach(p => p.userData.enemy = e); G.enemies.push(e);
  body.update({ dt: 0, speed: 0, dirX: 0, dirZ: 1, aim: 0, pitch: 0, duck: e.duck, S: e.sp }); at ? nav.isikla(e) : dustRing(x, z, 12, s);
}

/** Miğfer fırlar, yerde seker ve durana dek yuvarlanır */
function dropHelmet(e, dir, power) {
  const o = e.body.popHelmet(); if (!o) return false; const v = new THREE.Vector3(dir.x * 3.2 + rand(-1, 1), 3.4 + rand(0, 1.4), dir.z * 3.2 + rand(-1, 1)).multiplyScalar(power), r = new THREE.Vector3(rand(-14, 14), rand(-6, 6), rand(-14, 14)); let hits = 0;
  addFx(o, CORPSE + 1.5, (f, dt) => {
    if (hits > 3) { lie(o, f, dt); return; } v.y -= 11 * dt; o.position.addScaledVector(v, dt); o.rotateX(r.x * dt); o.rotateY(r.y * dt); o.rotateZ(r.z * dt);
    const gy = G.floorY(o.position.x, o.position.z, o.position.y) + .1; if (o.position.y < gy && v.y < 0) { o.position.y = gy; hits++; v.y *= -.42; v.x *= .55; v.z *= .55; r.multiplyScalar(.45); if (hits < 3) sfx.helmDrop(o.position, 1 / hits); }
  }); return true;
}
/** İsabet tepkisi: gövde merminin yönüne savrulur, vurulan uzuv ayrıca tepki verir. @param bone vurulan hacmin kemiği (patlamada yok) @returns miğfere mi değdi */
export function reactHit(e, point, dir, part, bone) {
  const S = e.sp, f = 1 / Math.sqrt(e.t.mass), a = -e.g.rotation.y, c = Math.cos(a), s = Math.sin(a);
  const lx = dir.x * c + dir.z * s, lz = -dir.x * s + dir.z * c; // yerel yön
  const side = (point.x - e.g.position.x) * Math.cos(e.g.rotation.y) - (point.z - e.g.position.z) * Math.sin(e.g.rotation.y);
  e.flashT = .07; e.flinch = e.type == 'boss' ? 0 : e.type == 'heavy' ? .04 : .14;
  e.kv.x += dir.x * 2.1 * f * f; e.kv.z += dir.z * 2.1 * f * f; e.kv.clampLength(0, 3.2);
  const metal = !!bone && e.body.wound(bone, point, dir, e.type == 'heavy' || e.type == 'boss' ? .045 : part == 'torso' ? rand(.085, .12) : rand(.05, .075)) == 'migfer'; if (part == 'head') dropHelmet(e, dir, metal ? 1 : .7);
  e.aim *= e.type == 'boss' ? .97 : 1 - .6 * f * (part[0] == 'a' ? 1.4 : .8); // nişanı bozulur, toparlaması zaman alır
  if (part[0] == 'l') e.lame = Math.max(e.lame, 2.2 * f); if (e.hp > 0 && e.cry <= 0 && e.type != 'boss' && Math.random() < .7) { e.cry = rand(.7, 1.3); sfx.pain(e.g.position, e.s); }
  if (part == 'head') { S.hx.kick(lz * 15 * f); S.hz.kick(-lx * 15 * f); S.x.kick(lz * 3.2 * f); S.z.kick(-lx * 3 * f); }
  else if (part[0] == 'l') { S['l' + part[3]].kick(9 * f); S.x.kick(2.2 * f); S.z.kick((part[3] == '0' ? 1.8 : -1.8) * f); }
  else { S.x.kick(lz * 3.6 * f); S.z.kick(-lx * 3.6 * f); S.hx.kick(-lz * 5 * f); S.y.kick(clamp(side * 3, -1, 1) * lz * -5 * f); if (part[0] == 'a') S['a' + part[3]].kick(13 * f); else { S.a0.kick(rand(1, 4) * f); S.a1.kick(rand(1, 4) * f); if (e.t.mass < 1.5) S['l' + (Math.random() * 2 | 0)].kick(rand(2, 5)); } } // gövdeden vurulan bir adım sendeler
  /* bölgeye özgü poz: iri düşmanda hafif, komutanda belli belirsiz */
  const amp = e.type == 'boss' ? .2 : e.type == 'heavy' ? .5 : 1, hold = (part == 'head' ? .5 : part[0] == 'l' ? .85 : part[0] == 'a' ? .6 : .45) * (amp < 1 ? .65 : 1);
  if (!metal || amp == 1) { if (!bone) e.body.last = null; e.body.react(part, lz, lx, amp, hold); if (e.type != 'boss') { e.stun = Math.max(e.stun, hold * (amp < 1 ? .5 : 1)); e.kneel = part[0] == 'l'; } }
  return metal;
}

/** Ölüm: gövde bırakılır, mermi darbesi vurulan yerden iter; düşüş her seferinde fizikle hesaplanır */
/** @param blast patlama gücü (0: mermi), src patlamanın ya da saçmanın değdiği yer, shot pompalının yakınlık gücü 0..1 */
export function die(e, dir, part, blast = 0, src = null, shot = 0) {
  e.dead = true; e.sp.kick.set(0); e.sees = false;
  if (blast) dropHelmet(e, dir, 1.6); sfx.death(e.g.position, e.s, part == 'head');
  const inv = -e.g.rotation.y, head = part == 'head', k = 1 / Math.sqrt(e.t.mass), run = e.vel.length() > 2.5;
  const loc = v => v.applyAxisAngle(Y, inv).divideScalar(e.s);
  const vel = loc(T1.copy(e.vel).multiplyScalar(run ? .9 : .6).add(e.kv)).clone(), imp = loc(T2.set(dir.x, clamp(dir.y, -.3, .3) + (head ? .25 : .1), dir.z).multiplyScalar((head ? 5.2 : 4) * k * rand(.85, 1.25))).clone();
  if (run && !head && Math.random() < .6) vel.multiplyScalar(1.35); // koşarken kapaklanır
  if (blast) { vel.add(loc(T1.set(dir.x * 6.5, 5.2, dir.z * 6.5).multiplyScalar(blast * k))); imp.multiplyScalar(1.2); }
  if (shot) { vel.add(loc(T1.set(dir.x * 4.6, 1.5 + shot * .9, dir.z * 4.6).multiplyScalar(shot * k))); imp.multiplyScalar(1 + shot * .6); if (head || shot > .7) dropHelmet(e, dir, 1.4); }
  vel.x += rand(-.35, .35); vel.z += rand(-.35, .35); e.body.limp(vel, imp, part, part[0] == 'l' ? 1.6 : rand(-.4, 1)); e.kv.set(0, 0, 0);
  const cols = G.colliders.filter(c => Math.hypot(c.x - e.g.position.x, c.z - e.g.position.z) < c.r + (blast ? 9 : 3.2) * e.s); e.cols = cols.map(c => { const v = loc(T1.set(c.x - e.g.position.x, 0, c.z - e.g.position.z)); return { x: v.x, z: v.z, r: c.r / e.s }; });
  /* silah elden fırlar */
  const w = e.weapon; scene.attach(w);
  const v = new THREE.Vector3(dir.x * 1.5 + rand(-1.3, 1.3), rand(1.6, 2.8) + blast * 3 + shot * 1.4, dir.z * 1.5 + rand(-1.3, 1.3)), r = new THREE.Vector3(rand(-7, 7), rand(-5, 5), rand(-4, 4)); let hits = 0;
  addFx(w, CORPSE + 1.5, (f, dt) => {
    if (hits > 2) { lie(w, f, dt); return; }
    v.y -= 11 * dt; w.position.addScaledVector(v, dt); w.rotation.x += r.x * dt; w.rotation.y += r.y * dt; w.rotation.z += r.z * dt;
    const gy = G.floorY(w.position.x, w.position.z, w.position.y); if (w.position.y < gy + .05 && v.y < 0) { w.position.y = gy + .05; hits++; v.y *= -.3; v.x *= .45; v.z *= .45; r.multiplyScalar(.35); if (hits == 1) sfx.fall(w.position); if (hits > 2) { w.rotation.set(0, w.rotation.y, 1.57); w.position.y = gy + .035; } }
  });
  if (blast) dismember(e, dir, blast, src); else if (shot > .12) dismember(e, dir, .55 + shot * .6, src, shot, part);
}
/** Uzuv kopması. Patlamada güce göre 0-3 uzuv, önce patlamaya yakın olanlar; yakından pompalıda 1-4 uzuv, önce vurulan */
function dismember(e, dir, power, src, shot = 0, part = '') {
  const big = e.type == 'boss' || e.type == 'heavy', n = Math.max(0, (power > 1.2 ? 2 + (Math.random() < .5) : power > .9 ? 1 + (Math.random() < .5) : power > .6 ? 1 : +(Math.random() < .3)) - (e.type == 'boss')), m = shot ? Math.max(1, (shot > .8 ? 2 + (Math.random() * 3 | 0) : shot > .45 ? 1 + (Math.random() * 2 | 0) : 1) - (e.type == 'boss')) : n; e.g.updateMatrixWorld(true);
  const list = ['L', 'R'].flatMap(k => [['ua', 'fa'], ['th', 'sh']].map(([a, b]) => { const bone = (Math.random() < (big ? .15 : .45) && !(big && a == 'th') ? a : b) + k, at = e.body.b[bone].getWorldPosition(new THREE.Vector3()); return { bone, at, d: (src ? at.distanceTo(src) : 0) + rand(0, shot ? .45 : 1.1) - (part && part[0] == (a == 'ua' ? 'a' : 'l') && part[3] == (k == 'L' ? '1' : '0') ? 2 : 0) }; })).sort((a, b) => a.d - b.d).slice(0, m);
  e.stumps = []; T1.copy(e.g.position); T1.y += e.s; gore(T1, T2.set(dir.x * .6, .5, dir.z * .6), .5 + m * .3);
  for (const { bone, at } of list) {
    const { o, stump } = e.body.sever(bone), v = shot ? dir.clone() : new THREE.Vector3(at.x - (src?.x ?? at.x), 0, at.z - (src?.z ?? at.z)); if (v.lengthSq() < .01) v.copy(dir); v.setY(0).normalize().multiplyScalar(rand(2.5, 5.5) * power); v.x += rand(-1.4, 1.4); v.z += rand(-1.4, 1.4); v.y = rand(4.5, 7.5) * Math.min(1.2, .5 + power * .5);
    e.stumps.push({ o: stump, t: rand(1.6, 2.4), T: 2.4 }); fling(o, v, e.s);
  }
}
function fling(o, v, s) {
  const r = new THREE.Vector3(rand(-1, 1), rand(-1, 1), rand(-1, 1)).normalize(), ax = o.userData.axis, end = o.userData.end, A = new THREE.Vector3(), B = new THREE.Vector3(), q = new THREE.Quaternion(), rad = .075 * s; let w = rand(8, 15), hits = 0, t = 0;
  addFx(o, CORPSE + 1.5, (f, dt) => {
    t += dt; if (t < 1.8) { end.updateWorldMatrix(true, false); end.getWorldPosition(A); gush(A, B.copy(Y).transformDirection(end.matrixWorld), 1 - t / 1.8); }
    if (hits > 2) { if (!lie(o, f, dt)) { A.copy(ax).applyQuaternion(o.quaternion); B.copy(A).setY(0).normalize(); o.quaternion.premultiply(q.setFromUnitVectors(A, B).slerp(ID, Math.exp(-dt * 12))); } return; } // yere yatar
    v.y -= 11 * dt; o.position.addScaledVector(v, dt); o.quaternion.premultiply(q.setFromAxisAngle(r, w * dt));
    const gy = G.floorY(o.position.x, o.position.z, o.position.y); if (o.position.y < gy + rad * 1.6 && v.y < 0) { o.position.y = gy + rad * 1.3; hits++; drip(o.position.x, o.position.z, rand(.35, .6)); if (hits == 1) sfx.fall(o.position); if (hits == 3) { o.position.y = gy + rad; pool(o.position.x, o.position.z, rand(.45, .7) * s); } v.y *= -.32; v.x *= .5; v.z *= .5; w *= .45; }
  });
}
const ID = new THREE.Quaternion();
/** Ceset, kopan uzuv, silah ve miğfer ölümden 30 sn sonra silinir: son 1,6 saniyede toprağa gömülür */
const CORPSE = 28.4;
/** Yere yatıp duran nesnenin gölgesi her karede yeniden çizilmez, durağan gölgeye katılır (golge.js) */
const wake = o => { if (!o.userData.still) return; o.userData.still = false; shadowDirty(); };
/** @returns true: silinme zamanı, gömülüyor */
function lie(o, f, dt) { if (f.life < .9) { wake(o); o.position.y -= dt * .3; return true; } if ((f.lie = (f.lie ?? 0) + dt) > 1) o.userData.still = true; return false; }
export const gone = e => e.deadT > CORPSE + 1.6;
function updateDead(e, dt) {
  e.deadT += dt; e.flashT -= dt; e.body.bleed(dt * .8); e.body.flash(e.flashT > 0 ? .05 : 0);
  if (e.stumps) for (const s of e.stumps) if ((s.t -= dt) > 0) { s.o.updateWorldMatrix(true, false); s.o.getWorldPosition(T1); gush(T1, T2.copy(Y).transformDirection(s.o.matrixWorld), s.t / s.T); }
  const v = e.body.fall(dt, e.cols);
  if (v) {
    const p = e.body.rag.P.neck.p; T1.copy(p).applyAxisAngle(Y, e.g.rotation.y).multiplyScalar(e.s).add(e.g.position);
    sfx.fall(e.g.position, e.s > 1.1); dustRing(T1.x, T1.z, 14, e.s); pool(T1.x, T1.z, rand(1.3, 1.9) * e.s); e.stumps?.forEach(s => { s.o.updateWorldMatrix(true, false); s.o.getWorldPosition(T1); pool(T1.x, T1.z, rand(.8, 1.2) * e.s); }); if (e.s > 1.1) P.shake = Math.max(P.shake, e.s > 1.5 ? .3 : .1);
  }
  if (e.deadT > CORPSE) wake(e.g); else if (e.body.rag.still && e.deadT > 4) e.g.userData.still = true;
  if (e.deadT > CORPSE) e.g.position.y -= dt * .4 * e.s;
}

export const ray = new THREE.Raycaster();
export const canSee = (from, to) => !blocked(G.solids, from, to);
/** yönlü kutu engel: daireyi en yakın kenardan dışarı iter */
function pushBox(c, pos, rad, maxPush) {
  const dx = pos.x - c.x, dz = pos.z - c.z, x = dx * c.c - dz * c.n, z = dx * c.n + dz * c.c, qx = clamp(x, -c.hx, c.hx), qz = clamp(z, -c.hz, c.hz); let ox = x - qx, oz = z - qz, d = Math.sqrt(ox * ox + oz * oz), p;
  if (d >= rad) return; if (d > 1e-5) { p = Math.min(rad - d, maxPush) / d; ox *= p; oz *= p; } else { const ax = c.hx - Math.abs(x), az = c.hz - Math.abs(z); if (ax < az) { ox = Math.sign(x || 1) * Math.min(ax + rad, maxPush); oz = 0; } else { oz = Math.sign(z || 1) * Math.min(az + rad, maxPush); ox = 0; } }
  pos.x += ox * c.c + oz * c.n; pos.z += -ox * c.n + oz * c.c;
}
/** @param feet ayak yüksekliği (hikâyede mutlak): alçakta kalan ve baş üstündeki engeller sayılmaz; maxPush: bir karede en çok itiş; e: hikâyede asker */
export function collide(pos, rad, feet = 0, maxPush = 9, e) {
  const l = G.colliders; for (let i = 0; i < l.length; i++) { const c = l[i], dx = pos.x - c.x, dz = pos.z - c.z, d2 = dx * dx + dz * dz; if (c.y1 != null ? c.y1 < feet + .06 || c.y0 > feet + 1.65 : feet > .3 && !(c.tall > feet)) continue; if (c.hx) { const m = c.hx + c.hz + rad; if (d2 < m * m) pushBox(c, pos, rad, maxPush); continue; } const m = c.r + rad; if (d2 < m * m && d2 > 0) { const d = Math.sqrt(d2), n = Math.min(m, d + maxPush); pos.x = c.x + dx / d * n; pos.z = c.z + dz / d * n; } }
  if (G.story) { e ? e.nav.clamp(pos, rad, e.at.s) : G.story.clamp(pos, rad); return; }
  const d = Math.hypot(pos.x, pos.z); if (d > R) { pos.x *= R / d; pos.z *= R / d; }
}
export function updateEnemy(e, dt) {
  if (e.dead) return updateDead(e, dt);
  const g = e.g, S = e.sp, py = g.position.y;
  const dx = camera.position.x - g.position.x, dz = camera.position.z - g.position.z, d = Math.hypot(dx, dz);
  e.flinch = Math.max(0, e.flinch - dt); e.flashT -= dt; e.cool -= dt; e.lame -= dt; e.stun -= dt; e.cry -= dt; e.body.bleed(dt); e.body.flash(e.flashT > 0 ? .05 : 0);
  if ((e.seeT -= dt) <= 0) { e.seeT = .12; e.sees = !e.squad?.baris && d < e.reach + 8 && canSee(new THREE.Vector3(g.position.x, py + 1.5 * e.s, g.position.z), camera.position); }
  const sees = e.sees; think(e, dt, dx, dz, d, sees, OUT); const mx = OUT.x, mz = OUT.z;
  const go = e.flinch <= 0 && (mx || mz), sp = go ? e.t.speed * (1 + (e.diff - 1) * .25) * (e.lame > 0 ? .45 : 1) * (e.stun > 0 ? e.kneel ? 0 : .3 : 1) : 0; e.vel.lerp(T1.set(mx * sp, 0, mz * sp), Math.min(1, dt * 12)); g.position.addScaledVector(T1.set(mx * sp, 0, mz * sp), dt);
  if (e.kv.lengthSq() > .01) { g.position.addScaledVector(e.kv, dt); e.kv.multiplyScalar(Math.exp(-dt * 9)); }
  for (const o of G.enemies) if (o != e && !o.dead) { const x = g.position.x - o.g.position.x, z = g.position.z - o.g.position.z, q = Math.sqrt(x * x + z * z), m = .5 * (e.s + o.s); if (q < m && q > .001) { const k = (m - q) * Math.min(1, dt * 6) / q; g.position.x += x * k; g.position.z += z * k; } } // iç içe girmesinler
  if (e.nav) { collide(g.position, .43, py, 9, e); e.nav.settle(e, dt); } else collide(g.position, .45 * e.s);
  if (e.hp < e.max * .7 && (e.drip -= dt * (.6 + e.vel.length())) < 0) { e.drip = rand(.5, 1.1); drip(g.position.x + rand(-.18, .18), g.position.z + rand(-.18, .18), rand(.1, .24)); } // yaralı, ardında kan izi bırakır

  /* koşarken gittiği yere, siperde ve ateşte oyuncuya bakar */
  const want = e.run && e.vel.lengthSq() > 1 ? Math.atan2(e.vel.x, e.vel.z) : Math.atan2(dx, dz), turn = Math.atan2(Math.sin(want - g.rotation.y), Math.cos(want - g.rotation.y)); g.rotation.y += turn * Math.min(1, dt * 9);
  /* duruş = hareket klibi + nişan + isabet yayları */
  if (e.lame > 0 && go) S.l0.kick(Math.max(0, Math.sin(e.body.phase * 6.283)) * dt * 26); // topallama
  for (const k in S) S[k].update(dt);
  e.aim += ((sees && !e.run && d < e.reach + 6 && !(e.duck > .3) ? 1 : 0) - e.aim) * Math.min(1, dt * 6); e.pitch += (clamp(Math.atan2(camera.position.y - .15 - py - 1.42 * e.s, d), -.7, 1.05) - e.pitch) * Math.min(1, dt * 8);
  const sn = Math.sin(-g.rotation.y), cs = Math.cos(-g.rotation.y), v = e.vel.length();
  e.body.update({ dt, speed: v / e.s, dirX: v > .1 ? (e.vel.x * cs + e.vel.z * sn) / v : 0, dirZ: v > .1 ? (-e.vel.x * sn + e.vel.z * cs) / v : 1, aim: e.aim, pitch: e.pitch, duck: e.duck, S });

  if (e.cool <= 0 && sees && d <= e.reach + .2 && !(e.duck > .3) && e.flinch <= 0 && e.stun <= 0 && e.gun && e.aim > .8 && Math.abs(turn) < .3) {
    e.cool = e.rol.gap / (1 + (e.diff - 1) * .2) * rand(.85, 1.3); e.tac.fired++;
    const dmg = e.t.dmg * (1 + (e.diff - 1) * .35);
    g.updateMatrixWorld(true); const from = e.body.muzzle(T2).clone();
    const chance = EASE.aim * clamp((.75 - d / 80) * (P.moving || P.air ? .65 : 1) * (P.low ? .8 : 1) + (e.diff - 1) * .1, .12, .7) * (e.vel.lengthSq() > 1 ? .5 : 1);
    const hit = Math.random() < chance, to = camera.position.clone(); to.y -= .3;
    if (!hit) { to.x += rand(-1.6, 1.6); to.y += rand(-.5, 1); to.z += rand(-1.6, 1.6); sfx.whiz(to); to.addScaledVector(T1.copy(to).sub(from).normalize(), 12); }
    S.kick.kick(9); tracer(from, hit ? T1.copy(to).lerp(from, Math.min(.5, 1.2 / d)) : to, 0xff6a45, 170, 3.5, .02); muzzleGlow(from, .7 * e.s); muzzleFx(from, T1.copy(to).sub(from).normalize(), 1.6); sfx.enemyShot(g.position, e.ses);
    if (hit) hurt(dmg, g.position);
  }
}
