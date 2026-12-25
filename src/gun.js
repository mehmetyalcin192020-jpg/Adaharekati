/* Birinci şahıs silahı: model, duruş, geri tepme, şarjör değiştirme, namlu alevi */
import * as THREE from 'three';
import { models, part } from './assets.js';
import { camera } from './scene.js';
import { G, P } from './state.js';
import { Spring, rand, clamp } from './utils.js';
import { RC } from './recoil.js';
import { addFx, ejectShell, muzzleFx, particle, tracer } from './effects.js';
import { sfx } from './audio.js';
import { nadeMesh, TOSS, PULL, THROW } from './grenade.js';

export const RELOAD = 1.4;
export const gun = new THREE.Group(); camera.add(gun);     // duruş ve sallanma
const body = new THREE.Group(); gun.add(body);              // geri tepme (kabzanın çevresinde döner)
const muzzle = new THREE.Object3D(), port = new THREE.Object3D(); body.add(muzzle, port);
let mag, bolt, handL, nade;
const at = { hip: new THREE.Vector3(.135, -.15, -.36), aimZ: -.26, sightY: .0545, tilt: .0095 }; // tilt: gez ile arpacık aynı hatta gelsin
const PALM = new THREE.Vector3(-.03, -.045, -.27), HR = new THREE.Euler(), HV = new THREE.Vector3(); // sol avucun ortası: bomba burada durur, el bunun çevresinde döner
const MAG = new THREE.Vector3(0, -.03, -.15); // şarjör yuvası: şarjör bu noktanın çevresinde döner

/* ---------- model: AKM ve onu kavrayan eller ---------- */
export function loadGun() {
  const ak = models.akm, find = n => ak.getObjectByName(n), solid = o => o.traverse(m => { if (m.isMesh) { m.frustumCulled = false; m.receiveShadow = false; m.castShadow = false; } });
  const mt = part('akm').material; mt.envMapIntensity = 1.15; mt.roughness = .95;
  body.add(ak); solid(ak);
  mag = new THREE.Group(); mag.position.copy(MAG); const mm = find('sarjor'); mm.position.sub(MAG); mag.add(mm); ak.add(mag); bolt = find('surgu');
  const h = models.eller; solid(h); handL = new THREE.Group(); handL.add(h.getObjectByName('sol')); body.add(h.getObjectByName('sag'), handL);
  nade = nadeMesh(); solid(nade); nade.position.copy(PALM); nade.rotation.set(.2, .5, -.5); nade.visible = false; handL.add(nade);
  gun.position.copy(at.hip); muzzle.position.set(0, 0, -.66); port.position.set(.02, .025, -.11);
}

/* ---------- namlu alevi ---------- */
const starTex = Array.from({ length: 4 }, () => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.translate(64, 64);
  for (let i = 0; i < 13; i++) { // düzensiz alev dilleri
    x.save(); x.rotate(i / 11 * 6.283 + Math.random() * .4); const l = 26 + Math.random() * 36, g = x.createLinearGradient(0, 0, l, 0);
    g.addColorStop(0, 'rgba(255,240,200,.95)'); g.addColorStop(.4, 'rgba(255,170,60,.6)'); g.addColorStop(1, 'rgba(255,90,20,0)'); x.fillStyle = g;
    x.beginPath(); x.moveTo(0, -6); x.quadraticCurveTo(l * .5, -5, l, 0); x.quadraticCurveTo(l * .5, 5, 0, 6); x.fill(); x.restore();
  }
  const g = x.createRadialGradient(0, 0, 0, 0, 0, 30); g.addColorStop(0, 'rgba(255,255,240,1)'); g.addColorStop(.35, 'rgba(255,210,120,.8)'); g.addColorStop(1, 'rgba(255,130,40,0)'); x.fillStyle = g; x.fillRect(-64, -64, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
});
const flashMat = new THREE.MeshBasicMaterial({ map: starTex[0], color: new THREE.Color(3.2, 2.5, 1.7), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false });
const flash = new THREE.Group(); muzzle.add(flash); flash.visible = false; let flashT = 0;
const fp = (w, h) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flashMat); flash.add(f); return f; };
fp(.24, .24); const f1 = fp(.34, .12), f2 = fp(.34, .12); f1.rotation.y = f2.rotation.y = Math.PI / 2; f2.rotation.x = Math.PI / 2; f1.position.z = f2.position.z = -.09;
const light = new THREE.PointLight(0xffaa55, 0, 14, 1.8); light.position.set(0, .05, -1); camera.add(light);

/* ---------- ateş ---------- */
const A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3();
export function gunFired(end) {
  gun.updateWorldMatrix(true, true); muzzle.getWorldPosition(A); D.copy(end).sub(A).normalize();
  flashMat.map = starTex[Math.random() * 4 | 0]; flashT = .045; flash.rotation.z = rand(0, 6.28); flash.scale.setScalar(rand(1.3, 2) * (P.aim ? .6 : 1)); light.intensity = P.aim ? 7 : 15;
  tracer(A, end, 0xffd890); muzzleFx(A, D);
  port.getWorldPosition(B); D.set(rand(1.7, 2.7), rand(1.2, 2.1), rand(-.2, .7)).applyQuaternion(camera.quaternion); ejectShell(B, D);
  boltT = .06;
}
let wisp = 0, boltT = 0, prevRl = 0, lower = 0, bobA = 0, wall = 0; const swayX = new Spring(130, 15), swayY = new Spring(130, 15), dip = new Spring(120, 13);
export const land = v => dip.kick(-Math.min(1.6, v * .22));

function dropMag() { // boş şarjör yere düşer
  const c = mag.clone(true); mag.updateWorldMatrix(true, false); mag.matrixWorld.decompose(c.position, c.quaternion, c.scale);
  const v = new THREE.Vector3(-.3, -.9, 0).applyQuaternion(camera.quaternion); let hit = false;
  addFx(c, 5, (f, dt) => { if (hit) return; v.y -= 10 * dt; c.position.addScaledVector(v, dt); c.rotateX(5 * dt); if (c.position.y < .05) { c.position.y = .05; hit = true; } });
}
const seg = (t, a, b) => { const x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

/** @param look bu karedeki bakış değişimi (radyan) */
export function updateGun(dt, look, wallDist) {
  const k = 1 - Math.exp(-dt * 15), narrow = camera.aspect < 1 ? .55 : 1, aim = P.aim && P.reload <= 0 && P.toss <= 0;
  const speed = P.moving && P.y <= 1.71 ? (P.sprint ? 1 : .55) : 0; bobA += (speed - bobA) * Math.min(1, dt * 8);
  lower += ((P.sprint && !P.fire && P.reload <= 0 ? 1 : 0) - lower) * Math.min(1, dt * 10);
  wall += (clamp((1.05 - wallDist) / .7, 0, 1) - wall) * Math.min(1, dt * 12);
  const sx = swayX.update(dt, clamp(look.x * 5, -.06, .06)), sy = swayY.update(dt, clamp(look.y * 5, -.05, .05)), dp = dip.update(dt), m = aim ? .18 : 1;
  const bx = Math.sin(P.bob) * .014 * bobA * m, by = -Math.abs(Math.cos(P.bob)) * .015 * bobA * m, br = Math.sin(G.time * 1.3) * .0025 * m;

  /* şarjör değiştirme zaman çizelgesi: çıkar, düşür, tak, kur */
  const r = P.reload > 0 ? 1 - P.reload / RELOAD : 0, cross = t => prevRl < t && r >= t;
  if (r > 0) { if (cross(.16)) { sfx.magOut(); dropMag(); } if (cross(.55)) { sfx.magIn(); RC.up.kick(.9); dip.kick(.35); } if (cross(.78)) { sfx.bolt(); boltT = .14; RC.back.kick(.5); } }
  prevRl = r;
  const toss = P.toss > 0 ? seg(TOSS - P.toss, 0, .16) * seg(P.toss, 0, .22) : 0, tilt = r ? seg(r, 0, .16) * (1 - seg(r, .84, 1)) : toss * .55, out = r ? seg(r, .14, .26) * (1 - seg(r, .38, .55)) : 0, rack = r ? seg(r, .62, .72) * (1 - seg(r, .8, .9)) : 0;
  if (mag) { mag.position.set(MAG.x - out * .05, MAG.y - out * .26, MAG.z + out * .03); mag.rotation.x = -out * .5; mag.visible = !(r > .16 && r < .36); }
  if (handL) { const h = seg(r, .06, .14) * (1 - seg(r, .56, .64)); handL.position.set(-out * .05 + rack * .035, -h * .11 - out * .24 + rack * .052, h * .115 + out * .03 + rack * .15); handL.rotation.set(0, 0, 0);
    /* bomba: el aşağı iner, bombayla kalkar, geri kurulur ve ileri savrulur */
    const u = P.toss > 0 ? 1 - P.toss / TOSS : 0; nade.visible = u > .13 && P.toss > THROW; nade.children[1].visible = P.toss > PULL;
    if (u) {
      const T = 1 - THROW / TOSS, down = seg(u, 0, .13) * (1 - seg(u, .13, .27)), up = seg(u, .13, .27) * (1 - seg(u, .74, 1)), back = seg(u, .3, T - .07) * (1 - seg(u, T - .07, T + .05)), fwd = seg(u, T - .07, T + .06) * (1 - seg(u, .7, 1));
      HR.set(up * .15 + back * .6 - fwd * .75, up * .2, up * .35); handL.rotation.copy(HR);
      HV.copy(PALM).applyEuler(HR).negate().add(PALM); handL.position.add(HV); handL.position.x += -up * .2 - down * .05; handL.position.y += -down * .3 + up * .05 + back * .05 - fwd * .06; handL.position.z += up * .1 + back * .1 - fwd * .2;
    } }
  boltT -= dt; if (bolt) bolt.position.z += ((boltT > 0 ? .06 : 0) - bolt.position.z) * Math.min(1, dt * 60);

  gun.position.x += ((aim ? 0 : at.hip.x * narrow) - gun.position.x) * k; gun.position.y += ((aim ? -at.sightY : at.hip.y) - gun.position.y) * k; gun.position.z += ((aim ? at.aimZ : at.hip.z) - gun.position.z) * k;
  gun.rotation.x += ((aim ? at.tilt : 0) - gun.rotation.x) * k;
  const w = wall * (aim ? .3 : 1);
  body.position.set(-sx * .35 * m + bx + RC.side.x, sy * .3 * m + by + br + dp * .1 - tilt * .03 - lower * .04 - w * .06, Math.min(.12, RC.back.x) + w * .16 + tilt * .03);
  body.rotation.set(RC.up.x * (aim ? .35 : .8) - sy * m + tilt * .32 - lower * .28 + w * .55 + dp * .12, -sx * m + lower * .5 + tilt * .18 + RC.side.x * .5, RC.roll.x * .35 + sx * 1.1 * m - tilt * .42 + lower * .12 + (P.lean || 0) * .05);

  /* seri ateşten sonra namludan ince duman tüter */
  if (RC.heat > .25 && RC.idle > .07 && (wisp -= dt) <= 0) { wisp = .035; muzzle.getWorldPosition(A); particle(A, { color: 0xd6d1c8, size: .012, grow: .16, life: rand(.7, 1.2), a: .16 * RC.heat, vx: rand(-.05, .05), vy: rand(.22, .42), vz: rand(-.05, .05), drag: .6 }); }
  flashT -= dt; flash.visible = flashT > 0; light.intensity *= Math.exp(-dt * 38);
}
