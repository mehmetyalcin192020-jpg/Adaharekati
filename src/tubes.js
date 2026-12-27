/* Gaz tüpleri: vurulunca patlar, çevredekileri savurur, yakındaki tüpleri de ateşler */
import * as THREE from 'three';
import { rand } from './utils.js';
import { G, P } from './state.js';
import { camera, casting, shadowDirty } from './scene.js';
import { part } from './assets.js';
import { RC } from './recoil.js';
import { sfx } from './audio.js';
import { boom, puff, addFx } from './effects.js';
import { reactHit, canSee } from './enemies.js';
import { kill, hurt, msg } from './game.js';
import { hitMarker } from './hud.js';

const S = 1.45, RAD = 6.5, RAD_P = 5.5, CHAIN = 5.2; // model ölçeği; düşman, oyuncu ve zincir yarıçapı (m)
const HIDE = new THREE.Matrix4().makeScale(0, 0, 0), O = new THREE.Object3D(), A = new THREE.Vector3(), D = new THREE.Vector3(), C = new THREE.Vector3();
const hitG = new THREE.CylinderGeometry(.3, .3, .82, 10).translate(0, .41, 0); // isabet hacmi biraz bol
let world = null, list = [], im = null, burnt = null, combo = 0, comboT = 0;

export const nearTube = (x, z, d) => list.some(t => Math.hypot(t.x - x, t.z - z) < d);
/** @param free boş yer bulan işlev (min, max, aralık) */
export function buildTubes(free, spots = 11) {
  world = null; list = []; combo = comboT = 0; const add = (x, z) => list.push({ x, z, ry: rand(0, 6.283), live: false, fuse: 0, i: list.length });
  for (let k = 0; k < spots; k++) {
    const q = free(8, 38, 1.1); if (!q) continue; add(...q);
    if (Math.random() < .4) { const a = rand(0, 6.283); add(q[0] + Math.cos(a) * .58, q[1] + Math.sin(a) * .58); }
    G.colliders.push({ x: q[0], z: q[1], r: .3, spot: true }); // sonraki nesneler buraya konmasın
  }
  G.colliders = G.colliders.filter(c => !c.spot);
  const m = part('tup'); im = new THREE.InstancedMesh(m.geometry.clone(), m.material, list.length); casting(im).receiveShadow = true; // clone: bölüm değişince geometri atılıyor
  list.forEach(revive); im.computeBoundingSphere(); G.world.add(im);
}
/** hikâye mekânının tüpleri: @param at [{x, y, z, s}] */
export function placeTubes(at, W) {
  world = W; combo = comboT = 0; list = at.map((q, i) => ({ ...q, ry: rand(0, 6.283), live: false, fuse: 0, i })); im = null; if (!list.length) return;
  const m = part('tup'); im = new THREE.InstancedMesh(m.geometry.clone(), m.material, list.length); casting(im).receiveShadow = true; list.forEach(revive); im.computeBoundingSphere(); im.frustumCulled = false; W.group.add(im); W.sol.sort((a, b) => a.s - b.s);
}
function revive(t) {
  O.position.set(t.x, t.y ?? 0, t.z); O.rotation.set(0, t.ry, 0); O.scale.setScalar(S); O.updateMatrix(); im.setMatrixAt(t.i, O.matrix); im.instanceMatrix.needsUpdate = true; shadowDirty();
  const o = t.solid = new THREE.Mesh(hitG); o.matrixAutoUpdate = false; o.matrix.makeTranslation(t.x, t.y ?? 0, t.z); o.matrixWorld.copy(o.matrix); o.userData = { surf: 'metal', tube: t }; if (world) world.sol.push({ s: t.s, r: .6, o }); else G.solids.push(o);
  t.col = { x: t.x, z: t.z, r: .27, tall: .85, s: t.s }; if (!world) t.col.tall = undefined; (world ? world.col : G.colliders).push(t.col); t.live = true; t.fuse = 0;
}
/** yeni dalgada patlamış tüplerin yerine yenisi gelir (oyuncunun ve düşmanların dibine değil) */
export function refillTubes() { for (const t of list) if (!t.live && Math.hypot(t.x - camera.position.x, t.z - camera.position.z) > 12 && !G.enemies.some(e => Math.hypot(e.g.position.x - t.x, e.g.position.z - t.z) < 1.2)) revive(t); }

export function explode(t) {
  if (!t.live) return; t.live = false; im.setMatrixAt(t.i, HIDE); im.instanceMatrix.needsUpdate = true; shadowDirty();
  G.solids = G.solids.filter(o => o != t.solid); G.colliders = G.colliders.filter(c => c != t.col); if (world) { world.sol = world.sol.filter(e => e.o != t.solid); world.col = world.col.filter(c => c != t.col); }
  husk(t); blast(t.x, (t.y ?? 0) + .5, t.z);
}
/** Patlama: çevredeki düşmanları savurur ve parçalar, tüpleri ateşler, oyuncuyu yaralar. @param dmg merkezdeki hasar, rad düşman yarıçapı */
export function blast(x, y, z, dmg = 360, rad = RAD) {
  const t = { x, z }, at = new THREE.Vector3(x, y, z); A.copy(at); boom(A); sfx.boom(A);
  for (const c of G.fronds) { const d = Math.hypot(c.userData.x - t.x, c.userData.z - t.z); if (d < 12) c.userData.hit = Math.max(c.userData.hit, 1.3 * (1 - d / 12)); }
  let n = 0;
  for (const e of G.enemies) {
    if (e.dead) continue; const g = e.g.position, d = Math.max(0, Math.hypot(g.x - t.x, g.z - t.z, Math.max(0, y - g.y - 1.8 * e.s, g.y - y)) - .35 * e.s); if (d > rad) continue;
    const f = 1 - d / rad; D.set(g.x - t.x, 0, g.z - t.z); if (D.lengthSq() < .01) D.set(rand(-1, 1), 0, rand(-1, 1)); D.normalize(); D.y = .75; D.normalize();
    C.set(g.x, g.y + (1.1 - .4 * (e.duck ?? 0)) * e.s, g.z); const cover = canSee(A, C) ? 1 : .4; e.hp -= dmg * Math.pow(f, .8) * cover; reactHit(e, C, D, 'torso');
    e.kv.set(D.x, 0, D.z).multiplyScalar(9 * f / Math.sqrt(e.t.mass));
    if (e.hp <= 0) { kill(e, 'torso', D, (.5 + f) * cover, at); n++; }
  }
  if (n) { combo = comboT > 0 ? combo + n : n; comboT = .9; hitMarker('kill'); if (combo > 1) msg(`PATLAMA! ${combo} DÜŞMAN`, 1.2); }
  for (const o of list) if (o.live && !o.fuse) { const d = Math.hypot(o.x - t.x, o.z - t.z); if (d < CHAIN) o.fuse = .09 + d * .045 + rand(0, .06); }
  C.copy(camera.position); C.y -= .7; const d = C.distanceTo(A), far = Math.max(0, 1 - d / 32);
  P.shake = Math.max(P.shake, far * far * 1.1); RC.punch.kick(-far * far * 1.6); RC.tilt.kick(rand(-1, 1) * far * far); G.stop = Math.max(G.stop, .045);
  if (d < RAD_P) hurt(Math.round(8 + 38 * (1 - d / RAD_P)) * (canSee(at, camera.position) ? 1 : .35), at);
}
/** yanık tüp gövdesi havaya fırlar, dumanı peşinden gelir */
function husk(t) {
  const m = part('tup'); burnt ??= Object.assign(m.material.clone(), { color: new THREE.Color(.16, .13, .12), envMapIntensity: .5 });
  const o = new THREE.Mesh(m.geometry, burnt); o.position.set(t.x, (t.y ?? 0) + .3, t.z); o.scale.set(S, S * .8, S * .9); o.castShadow = true;
  const v = new THREE.Vector3(rand(-3.5, 3.5), rand(8, 13), rand(-3.5, 3.5)), r = new THREE.Vector3(rand(-9, 9), rand(-5, 5), rand(-9, 9)); let hits = 0, s = 0;
  addFx(o, 7, (f, dt) => {
    if ((s -= dt) < 0 && f.life > 3) { s = hits > 2 ? .16 : .035; puff(o.position, hits > 2); }
    if (hits > 2) { if (f.life < .8) o.position.y -= dt * .6; return; }
    v.y -= 12 * dt; o.position.addScaledVector(v, dt); o.rotation.x += r.x * dt; o.rotation.y += r.y * dt; o.rotation.z += r.z * dt;
    const gy = G.floorY(o.position.x, o.position.z, o.position.y) + .2; if (o.position.y < gy && v.y < 0) { o.position.y = gy; hits++; v.y *= -.35; v.x *= .5; v.z *= .5; r.multiplyScalar(.4); sfx.impact(o.position, 'metal'); if (hits > 2) { o.rotation.set(1.57, 0, o.rotation.y); o.position.y = gy + .02; } }
  });
}
export function updateTubes(dt) { comboT -= dt; for (const t of list) if (t.live && t.fuse > 0 && (t.fuse -= dt) <= 0) explode(t); }
