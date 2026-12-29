/* Birinci şahıs silahı: model, duruş, geri tepme, şarjör değiştirme, namlu alevi */
import * as THREE from 'three';
import { ORDER } from './uzakmal.js';
import { kademe, birak } from './lod.js';
import { models, part } from './assets.js';
import { camera } from './scene.js';
import { G, GUNS, P, SILAH, SWAP } from './state.js';
import { Spring, rand, clamp, LOW } from './utils.js';
import { kolTeni } from './ten.js';
import { RC } from './recoil.js';
import { addFx, ejectShell, ejectHull, muzzleFx, blastFx, particle, tracer } from './effects.js';
import { sfx } from './audio.js';
import { nadeMesh, TOSS, PULL, THROW } from './grenade.js';

export const gun = new THREE.Group(); camera.add(gun);     // duruş ve sallanma
const body = new THREE.Group(); gun.add(body);              // geri tepme (kabzanın çevresinde döner)
const muzzle = new THREE.Object3D(), port = new THREE.Object3D(); body.add(muzzle, port);
let handL, handR, nade, rig;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
/* duruş (hip, aimZ, sightY: gez-arpacık hattı, tilt: ikisi aynı hatta gelsin), namlu ucu, kovan penceresi; at: şarjör yuvası, yon: şarjörün çıktığı yön; sag: sağ elin [dönüş x, yer]i, tabanca kabzasız kundakta bileği kavrar; ny: sürgünün ekseni, kol: sürgü kolunun yeri */
const KUNDAK = [-.245, V3(0, .012, .030)], HOLD = {
  akm: { hip: V3(.135, -.15, -.36), aimZ: -.26, sightY: .0545, tilt: .0095, uc: V3(0, 0, -.66), port: V3(.02, .025, -.11), at: V3(0, -.03, -.15), yon: V3(-.05, -.26, .03), geri: .06 },
  pompali: { hip: V3(.13, -.158, -.35), aimZ: -.215, sightY: .0594, tilt: .0044, uc: V3(0, .0215, -.668), port: V3(.022, .014, -.09), geri: .052 },
  thompson: { hip: V3(.135, -.15, -.35), aimZ: -.235, sightY: .0545, tilt: 0, uc: V3(0, .018, -.49), port: V3(.018, .02, -.12), at: V3(0, -.03, -.113), yon: V3(-.03, -.26, .03), geri: .055 },
  sten: { hip: V3(.135, -.145, -.35), aimZ: -.25, sightY: .0438, tilt: 0, uc: V3(0, .012, -.425), port: V3(.02, .016, -.147), at: V3(-.06, .012, -.17), yon: V3(-.27, -.05, .02), geri: .05 },
  ppsh: { hip: V3(.135, -.15, -.36), aimZ: -.25, sightY: .0560, tilt: 0, uc: V3(0, .02, -.505), port: V3(0, .04, -.145), at: V3(0, -.01, -.137), yon: V3(-.06, -.27, .02), geri: .055, sag: KUNDAK },
  m1897: { hip: V3(.13, -.158, -.35), aimZ: -.215, sightY: .0472, tilt: 0, uc: V3(0, .0215, -.665), port: V3(.022, .014, -.09), geri: .052, sag: KUNDAK },
  enfield: { hip: V3(.125, -.145, -.35), aimZ: -.20, sightY: .0540, tilt: 0, uc: V3(0, .018, -.765), port: V3(.014, .03, -.07), sag: KUNDAK, kol: V3(.055, -.012, .02) },
  mosin: { hip: V3(.125, -.145, -.35), aimZ: -.21, sightY: .0520, tilt: 0, uc: V3(0, .018, -.835), port: V3(.014, .03, -.07), sag: KUNDAK, kol: V3(.060, .010, -.03) },
}, RIG = {};
const STROKE = .07, PUMP = .46, NY = .018; // pompanın yolu (m) ve süresi (sn); sürgülü tüfeğin namlu ekseni
const TARAK = V3(0, .075, -.085), KAVRA = new THREE.Euler(.1, .1, -.6), SURGU_EL = new THREE.Euler(.25, .1, .55), T0 = V3(0, 0, 0); // tarağın yuvası, tarağı tutan sol elin ve sürgüyü çeken sağ elin dönüşü
let pumpT = 0, pumpD = PUMP, feed = 0, hand = -1, open = 0; const HL = new THREE.Vector3(), GR = V3(.018, -.055, .010);
const PALM = new THREE.Vector3(-.03, -.045, -.27), HR = new THREE.Euler(), HV = new THREE.Vector3(); // sol avucun ortası: bomba burada durur, el bunun çevresinde döner

/* ---------- modeller: silahlar ve onları kavrayan eller ---------- */
const YAKIN = .2; // elin ve silahın göze en yakın durduğu yer (m): sade ağ bu uzaklıkta bile ayırt edilmez
const solid = o => o.traverse(m => { if (m.isMesh) { m.frustumCulled = false; m.receiveShadow = false; m.castShadow = false; if (!m.material.transparent) m.renderOrder = ORDER.gun; } });
/** silahı hareketli parçalarıyla kurar */
function mount(ad, root = models[ad]) {
  if (RIG[ad]?.root == root) return RIG[ad]; unmount(ad); body.add(root); if (root.userData.rig) return RIG[ad] = root.userData.rig; const H = HOLD[ad], find = n => root.getObjectByName(n), q = RIG[ad] = root.userData.rig = { ad, root, H, g: SILAH[ad] }; solid(root); kademe(root, YAKIN); root.visible = false;
  root.traverse(m => { if (m.isMesh) { m.material.envMapIntensity = 1.15; if (ad == 'akm') m.material.roughness = .95; } });
  const pivot = (o, at) => { const g = new THREE.Group(); g.position.copy(at); o.position.sub(at); g.add(o); root.add(g); return g; };
  if (find('sarjor')) q.mag = pivot(find('sarjor'), H.at); q.breech = find('surgu'); if (find('pompa')) q.slide = q.g.surgu ? pivot(find('pompa'), V3(0, NY, 0)) : find('pompa');
  const f = find('fisek') ?? (q.g.tek ? models.pompali.userData.rig.round.clone() : null); if (f) { f.position.set(-.008, -.010, -.305); if (q.g.tarak) f.quaternion.setFromEuler(KAVRA).invert(); else f.rotation.set(-.25, .1, .1); f.visible = false; q.round = f; f.traverse(m => { if (m.isMesh) m.renderOrder = ORDER.gun; }); }
  return q;
}
function unmount(ad) { const q = RIG[ad]; if (!q) return; birak(q.root); q.root.removeFromParent(); q.round?.removeFromParent(); delete RIG[ad]; if (rig == q) { rig = null; hand = -1; } }
function hands(h) { for (const c of handR?.children ?? []) birak(c); handR?.clear(); if (kol) { birak(kol); kol.removeFromParent(); } kol = h.getObjectByName('sol') ?? h.userData.sol; h.userData.sol = kol; const r = h.userData.sag ??= h.getObjectByName('sag'); solid(r); solid(kol); kademe(r, YAKIN); kademe(kol, YAKIN); handR.add(r); handL.add(kol); if (!LOW) for (const o of [r, kol]) o.traverse(m => { if (m.isMesh && m.material.name == 'kol') kolTeni(m.material); }); }
let kol, mk = '';
export function loadGun() {
  handL = new THREE.Group(); handR = new THREE.Group(); body.add(handL, handR); hands(models.eller); mk = 'eller';
  nade = nadeMesh(); solid(nade); nade.position.copy(PALM); nade.rotation.set(.2, .5, -.5); nade.visible = false; handL.add(nade);
  mount('akm'); mount('pompali'); gun.traverse(o => { if (o.isMesh && !o.material.transparent) o.renderOrder = ORDER.gun; }); equip(0); gun.position.copy(rig.H.hip);
}
/** mekânın silahlarını ve kollarını eline alır; eskiler sahneden çıkar */
export function takeGuns(low) {
  const p = low ? '_p' : '', want = GUNS.map(g => g.ad), ww = want[0] != 'akm', el = ww ? models['kollar' + p] : models.eller; for (const ad in RIG) if (!want.includes(ad)) unmount(ad);
  for (const ad of want) mount(ad, models[/^(akm|pompali)$/.test(ad) ? ad : ad + p]); if (mk != el) { mk = el; hands(el); } equip(P.wp = 0);
}
/** eldeki silahın ağını gösterir */
function equip(w) { hand = w; rig = RIG[GUNS[w].ad]; for (const q of Object.values(RIG)) { q.root.visible = q == rig; if (q.round) { if (q == rig) handL.add(q.round); q.round.visible = false; } } muzzle.position.copy(rig.H.uc); port.position.copy(rig.H.port); const e = rig.H.sag; handR.rotation.set(e ? e[0] : 0, 0, 0); at0.set(0, 0, 0); if (e) at0.copy(EL).sub(HV.copy(EL).applyEuler(handR.rotation)).add(e[1]); handR.position.copy(at0); }
const at0 = V3(), EL = V3(0, -.045, .012); // sağ elin duruş yeri ve döndüğü nokta
/** pompa geri çekilip sürülür ya da sürgü çevrilir: boş kovan geride atılır. @param wait başlamadan önceki süre */
export function pumpGun(wait = .2) { pumpD = GUNS[P.wp].surgu ? .68 : PUMP; if (GUNS[P.wp].surgu && !wait) { pumpT = pumpD * .52; ejected = true; return; } pumpT = pumpD + wait; ejected = wait < .1; }
let ejected = true;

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
/** @param ends pompalıda saçmaların vardığı noktalar */
export function gunFired(end, ends) {
  const G_ = GUNS[P.wp], w = G_.pellets, big = G_.tek ? 1.8 : 1; if (hand != P.wp || rig?.g != G_) equip(P.wp);
  gun.updateWorldMatrix(true, true); muzzle.getWorldPosition(A); D.copy(end).sub(A).normalize();
  flashMat.map = starTex[Math.random() * 4 | 0]; flashT = .045; flash.rotation.z = rand(0, 6.28); flash.scale.setScalar(rand(1.3, 2) * (P.aim ? .6 : 1) * (w ? 1.15 : 1)); light.intensity = (P.aim ? 7 : 15) * big;
  if (w) { flashT = .06; for (let i = 0; i < ends.length; i += 2) tracer(A, ends[i], 0xffd890, 240, 3.2, .012); blastFx(A, D, P.aim ? .6 : 1); return; }
  tracer(A, end, 0xffd890); muzzleFx(A, D);
  port.getWorldPosition(B); D.set(rand(1.7, 2.7), rand(1.2, 2.1), rand(-.2, .7)).applyQuaternion(camera.quaternion); if (!G_.surgu) ejectShell(B, D);
  if (!G_.surgu) boltT = .06;
}
let pushed = false, wisp = 0, boltT = 0, prevRl = 0, lower = 0, bobA = 0, wall = 0; const swayX = new Spring(130, 15), swayY = new Spring(130, 15), dip = new Spring(120, 13);
export const land = v => dip.kick(-Math.min(1.6, v * .22));

function dropHull() { gun.updateWorldMatrix(true, true); port.getWorldPosition(B); D.set(rand(2, 2.8), rand(1.3, 2), rand(-.1, .8)).applyQuaternion(camera.quaternion); GUNS[P.wp].surgu ? ejectShell(B, D) : ejectHull(B, D); }
function dropMag() { // boş şarjör yere düşer
  const mag = rig.mag, c = mag.clone(true); mag.updateWorldMatrix(true, false); mag.matrixWorld.decompose(c.position, c.quaternion, c.scale);
  const v = new THREE.Vector3(-.3, -.9, 0).applyQuaternion(camera.quaternion); let hit = false;
  addFx(c, 5, (f, dt) => { if (hit) return; v.y -= 10 * dt; c.position.addScaledVector(v, dt); c.rotateX(5 * dt); if (c.position.y < .05) { c.position.y = .05; hit = true; } });
}
const HE = new THREE.Euler(), HG = new THREE.Euler(), ROUND = V3(-.008, -.010, -.305), ZZ = V3(0, 0, 1), GR2 = V3();
const seg = (t, a, b) => { const x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

/** @param look bu karedeki bakış değişimi (radyan) */
export function updateGun(dt, look, wallDist) {
  const gn = GUNS[P.wp]; if (hand != P.wp || rig?.g != gn) equip(P.wp); const wp = gn.tek, at = rig.H, { mag, slide, breech, round } = rig, clip = gn.surgu; const k = 1 - Math.exp(-dt * 15), narrow = camera.aspect < 1 ? .55 : 1, aim = P.aim && P.reload <= 0 && P.toss <= 0 && P.swap <= 0;
  const speed = P.moving && P.y <= 1.71 ? (P.sprint ? 1 : .55) : 0; bobA += (speed - bobA) * Math.min(1, dt * 8);
  lower += ((P.sprint && !P.fire && P.reload <= 0 ? 1 : 0) - lower) * Math.min(1, dt * 10);
  wall += (clamp((1.05 - wallDist) / .7, 0, 1) - wall) * Math.min(1, dt * 12);
  const sx = swayX.update(dt, clamp(look.x * 5, -.06, .06)), sy = swayY.update(dt, clamp(look.y * 5, -.05, .05)), dp = dip.update(dt), m = aim ? .18 : 1;
  const bx = Math.sin(P.bob) * .014 * bobA * m, by = -Math.abs(Math.cos(P.bob)) * .015 * bobA * m, br = Math.sin(G.time * 1.3) * .0025 * m;

  /* şarjör değiştirme zaman çizelgesi: çıkar, düşür, tak, kur */
  const r = !wp && P.reload > 0 ? 1 - P.reload / gn.load : 0, cross = t => prevRl < t && r >= t;
  if (r > 0) { if (cross(.16)) { sfx.magOut(); dropMag(); } if (cross(.55)) { sfx.magIn(); RC.up.kick(.9); dip.kick(.35); } if (cross(.78)) { sfx.bolt(); boltT = .14; RC.back.kick(.5); } }
  prevRl = r;
  const toss = P.toss > 0 ? seg(TOSS - P.toss, 0, .16) * seg(P.toss, 0, .22) : 0, tilt = r ? seg(r, 0, .16) * (1 - seg(r, .84, 1)) : Math.max(toss * .55, feed * .8), out = r ? seg(r, .14, .26) * (1 - seg(r, .38, .55)) : 0, rack = r ? seg(r, .62, .72) * (1 - seg(r, .8, .9)) : 0;
  if (mag) { mag.position.copy(at.at).addScaledVector(at.yon, out); mag.rotation.x = -out * .5; mag.visible = !(r > .16 && r < .36); }
  /* pompalı: her fişek için el aşağı iner, fişekle yükleme ağzına çıkar ve iter */
  const fill = wp && P.reload > 0 && P.reload <= gn.load, u1 = fill ? 1 - P.reload / gn.load : 0; feed += ((fill ? 1 : 0) - feed) * Math.min(1, dt * 11); HE.set(0, 0, 0);
  if (fill) { const push = seg(u1, .62, .86); if (clip) { const k = seg(u1, .1, .5) * (1 - seg(u1, .9, 1)); HE.set(KAVRA.x * k, KAVRA.y * k, KAVRA.z * k); HV.copy(ROUND).applyEuler(HE).negate().add(TARAK); HV.y += (1 - seg(u1, .45, .62)) * .05 - push * .045; HV.multiplyScalar(k); if (u1 < .45) { HV.x -= .10 * (1 - k) * seg(u1, 0, .1); HV.y -= .16 * (1 - k) * seg(u1, 0, .1); } } else if (u1 < .42) HV.set(-.03, -.21, .15); else HV.set(.01, -.062, .2 - push * .045);
    if (!pushed && u1 > .8) { pushed = true; sfx.shellIn(); if (clip) sfx.magIn(); RC.up.kick(.45); } if (u1 < .5) pushed = false; round.visible = u1 > .22 && u1 < (clip ? .88 : .84); } else { HV.set(0, 0, 0); if (round) round.visible = false; pushed = false; }
  HL.lerp(HV, 1 - Math.exp(-dt * (fill ? clip ? 26 : 17 : 13))); if (clip) { const q = 1 - Math.exp(-dt * 26); HG.x += (HE.x - HG.x) * q; HG.y += (HE.y - HG.y) * q; HG.z += (HE.z - HG.z) * q; } else HG.set(0, 0, 0);
  let pull = 0, lift = 0; open += ((fill && clip ? 1 : 0) - open) * Math.min(1, dt * 14);
  if (pumpT > 0) {
    const a = pumpT; pumpT -= dt; const u = clamp(1 - pumpT / pumpD, 0, 1), was = 1 - a / pumpD, [p0, p1, p2, p3] = clip ? [.18, .45, .5, .78] : [.02, .42, .52, .92];
    if (u > 0) { pull = seg(u, p0, p1) * (1 - seg(u, p2, p3)); lift = seg(u, .02, .2) * (1 - seg(u, .78, .97)); if (was <= .02 && u > .02 || was < .48 && was > .4 && ejected && u >= .48 && clip) { sfx.pump(); RC.back.kick(.5); } if (!ejected && u > .38) { ejected = true; dropHull(); dip.kick(.3); } if (was < .85 && u >= .85) RC.back.kick(-.6); }
  }
  if (clip) { pull = Math.max(pull, open); lift = Math.max(lift, open); slide.position.z = pull * .078; slide.rotation.z = lift * 1.15; }
  else if (slide) { slide.position.z = pull * STROKE; breech.position.z = pull * at.geri; }
  /* sağ el sürgü koluna gider, çevirir, çeker, iter ve kabzaya döner */
  if (clip) { const go = lift, a = lift * 1.15; HV.set(at.kol.x, at.kol.y - NY, 0).applyAxisAngle(ZZ, a); HV.y += NY; HV.z = at.kol.z + pull * .078; HV.sub(GR2.copy(GR).applyEuler(HE.set(at.sag[0] + SURGU_EL.x, SURGU_EL.y, SURGU_EL.z))); const w = pumpT > 0 && pumpT < pumpD ? seg(1 - pumpT / pumpD, 0, .1) * (1 - seg(1 - pumpT / pumpD, .9, 1)) : Math.min(open, 1) * (fill ? 1 - seg(u1, .1, .3) * (1 - seg(u1, .85, 1)) * .9 : 1); handR.position.lerpVectors(at0, HV, w); handR.rotation.set(at.sag[0] + SURGU_EL.x * w, SURGU_EL.y * w, SURGU_EL.z * w); }
  const sw = P.swap > 0 ? 1 - P.swap / SWAP : 0, down = sw ? (sw < .5 ? seg(sw, 0, .46) : 1 - seg(sw, .52, 1)) : 0;
  if (handL) { const h = seg(r, .06, .14) * (1 - seg(r, .56, .64)); if (mag) handL.position.set(h * (at.at.x * 1.2) + at.yon.x * out + rack * .035, -h * (.11 + Math.min(0, -at.at.y - .03) * 1.6) + at.yon.y * out * .92 + rack * .052, h * (.265 + at.at.z) + at.yon.z * out + rack * .15); handL.rotation.set(0, 0, 0); if (wp) { handL.position.copy(HL); if (clip) handL.rotation.copy(HG); else { handL.position.z += pull * STROKE; handL.rotation.x = HL.y * .8; } }
    /* bomba: el aşağı iner, bombayla kalkar, geri kurulur ve ileri savrulur */
    const u = P.toss > 0 ? 1 - P.toss / TOSS : 0; nade.visible = u > .13 && P.toss > THROW; nade.children[1].visible = P.toss > PULL;
    if (u) {
      const T = 1 - THROW / TOSS, down = seg(u, 0, .13) * (1 - seg(u, .13, .27)), up = seg(u, .13, .27) * (1 - seg(u, .74, 1)), back = seg(u, .3, T - .07) * (1 - seg(u, T - .07, T + .05)), fwd = seg(u, T - .07, T + .06) * (1 - seg(u, .7, 1));
      HR.set(up * .15 + back * .6 - fwd * .75, up * .2, up * .35); handL.rotation.copy(HR);
      HV.copy(PALM).applyEuler(HR).negate().add(PALM); handL.position.add(HV); handL.position.x += -up * .2 - down * .05; handL.position.y += -down * .3 + up * .05 + back * .05 - fwd * .06; handL.position.z += up * .1 + back * .1 - fwd * .2;
    } }
  boltT -= dt; if (mag && breech) breech.position.z += ((boltT > 0 ? at.geri : 0) - breech.position.z) * Math.min(1, dt * 60);

  gun.position.x += ((aim ? 0 : at.hip.x * narrow) - gun.position.x) * k; gun.position.y += ((aim ? -at.sightY : at.hip.y) - gun.position.y) * k; gun.position.z += ((aim ? at.aimZ : at.hip.z) - gun.position.z) * k;
  gun.rotation.x += ((aim ? at.tilt : 0) - gun.rotation.x) * k;
  const w = wall * (aim ? .3 : 1);
  body.position.set(-sx * .35 * m + bx + RC.side.x, sy * .3 * m + by + br + dp * .1 - tilt * .03 - lower * .04 - w * .06 - down * .34 - feed * .012, Math.min(.12, RC.back.x) + w * .16 + tilt * .03);
  body.rotation.set(RC.up.x * (aim ? .35 : .8) - sy * m + tilt * .32 - lower * .28 + w * .55 + dp * .12 - down * .85 + feed * .1 + pull * .035, -sx * m + lower * .5 + tilt * .18 + RC.side.x * .5, RC.roll.x * .35 + sx * 1.1 * m - tilt * .42 + lower * .12 + down * .5 - pull * (clip ? .03 : .07) + (P.lean || 0) * .05);

  /* seri ateşten sonra namludan ince duman tüter */
  if (RC.heat > .25 && RC.idle > .07 && (wisp -= dt) <= 0) { wisp = .035; muzzle.getWorldPosition(A); particle(A, { color: 0xd6d1c8, size: .012, grow: .16, life: rand(.7, 1.2), a: .16 * RC.heat, vx: rand(-.05, .05), vy: rand(.22, .42), vz: rand(-.05, .05), drag: .6 }); }
  flashT -= dt; flash.visible = flashT > 0; light.intensity *= Math.exp(-dt * 38);
}
