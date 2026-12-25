/* El bombası: pimi çek, savur, seker, fitil bitince patlar. Eldeki hareketi gun.js çizer (P.toss) */
import * as THREE from 'three';
import { rand } from './utils.js';
import { G, P } from './state.js';
import { camera } from './scene.js';
import { part } from './assets.js';
import { sfx } from './audio.js';
import { addFx, particle } from './effects.js';
import { blast } from './tubes.js';

export const TOSS = .95, PULL = .7, THROW = .46; // hareketin süresi; pimin çekildiği ve elden çıktığı an (kalan sn)
const FUSE = 2.1, RAD = 7, S = 1.25, ray = new THREE.Raycaster(), D = new THREE.Vector3(), Q = new THREE.Vector3(), N = new THREE.Vector3();

/** bomba ağı; pin: pimi ve halkası üstünde mi */
export function nadeMesh(pin = true) { const g = new THREE.Group(); for (const n of pin ? ['bomba', 'pim'] : ['bomba']) { const m = part('bomba', n), o = new THREE.Mesh(m.geometry, m.material); o.name = n; g.add(o); } return g; }
export function throwNade() {
  if (G.state != 'play' || P.toss > 0 || P.reload > 0) return; if (P.nades <= 0) { sfx.dry(); return; }
  P.nades--; P.toss = TOSS;
}
function launch() {
  const o = nadeMesh(false); o.scale.setScalar(S); o.children[0].castShadow = true; camera.getWorldDirection(D);
  o.position.set(-.2, -.02, -.45).applyQuaternion(camera.quaternion); ray.set(camera.position, Q.copy(o.position).normalize()); ray.far = .65; if (ray.intersectObjects(G.solids, false).length) o.position.set(0, 0, 0); o.position.add(camera.position); // duvarın içinden atma
  const v = D.clone().multiplyScalar(16.5); v.y += 3.2; const r = new THREE.Vector3(rand(-9, -5), rand(-4, 4), rand(-6, 6)); let t = FUSE, smoke = 0, wait = 0; sfx.toss(); G.nades.push(o);
  const bounce = (n, k) => { const d = v.dot(n); if (d < -1 && wait <= 0) { sfx.nade(o.position, Math.min(1, -d / 7)); wait = .06; } v.addScaledVector(n, -(1 + k) * d); v.multiplyScalar(.68); r.multiplyScalar(.6); };
  addFx(o, 9, (f, dt) => {
    if (G.state != 'play') return; wait -= dt; v.y -= 12 * dt; const step = v.length() * dt;
    if (step > 1e-4) {
      ray.set(o.position, Q.copy(v).normalize()); ray.far = step + .06; const h = ray.intersectObjects(G.solids, false).find(h => !h.object.userData.crown && h.object.userData.surf != 'sand' && !h.object.userData.ground);
      if (h) { N.copy(h.face.normal).transformDirection(h.object.matrixWorld); if (N.dot(v) > 0) N.negate(); o.position.copy(h.point).addScaledVector(N, .06); bounce(N, .35); } else o.position.addScaledVector(v, dt);
    }
    const gy = G.floorY(o.position.x, o.position.z) + .06; if (o.position.y < gy) { o.position.y = gy; if (v.y < 0) bounce(N.set(0, 1, 0), .32); if (Math.abs(v.y) < .5) { v.y = 0; v.multiplyScalar(Math.exp(-dt * 3)); r.multiplyScalar(Math.exp(-dt * 4)); } }
    for (const e of G.enemies) if (!e.dead && Math.abs(o.position.y - e.g.position.y - .9 * e.s) < .9 * e.s) { const x = o.position.x - e.g.position.x, z = o.position.z - e.g.position.z, d = Math.hypot(x, z); if (d < .38 * e.s && d > 0 && v.x * x + v.z * z < 0) bounce(N.set(x / d, 0, z / d), .15); }
    o.rotation.x += r.x * dt; o.rotation.y += r.y * dt; o.rotation.z += r.z * dt;
    if ((smoke -= dt) < 0) { smoke = .05; particle(o.position, { color: 0xb8b2a8, size: .05, grow: .35, life: .5, a: .3, vy: .35, drag: 2 }); }
    if ((t -= dt) <= 0) { f.life = 0; G.nades = G.nades.filter(n => n != o); blast(o.position.x, Math.max(gy + .34, o.position.y + .3), o.position.z, 380, RAD); }
  });
}
export function updateNade(dt) {
  if (P.toss <= 0) return; const a = P.toss; P.toss -= dt; const at = t => a > t && P.toss <= t;
  if (at(PULL)) sfx.pin(); if (at(THROW)) launch();
}
