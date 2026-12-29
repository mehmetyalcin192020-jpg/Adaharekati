/* İskeletli asker: hareket klipleri, silah tutuşu (ters kinematik) ve düşüş (ragdoll) */
import * as THREE from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { models, clips, part } from './assets.js';
import { ELDE, KILIK, onBirak } from './donem.js';
import { clamp, LOW } from './utils.js';
import { tenli, TEN } from './ten.js';
import { OFF, STAT } from './golge.js';
import { kademe, birak } from './lod.js';

/* Kemiklerin dinlenme dönüşü birim, dinlenme duruşu T: sol kol +x, sağ kol -x, bacaklar -y yönüne bakar. */
const V3 = THREE.Vector3, Q4 = THREE.Quaternion, V = (x, y, z) => new V3(x, y, z);
const NAMES = ['hips', 'spine', 'chest', 'neck', 'head', 'clavL', 'uaL', 'faL', 'handL', 'thL', 'shL', 'ftL', 'toeL', 'clavR', 'uaR', 'faR', 'handR', 'thR', 'shR', 'ftR', 'toeR'];
const PAR = { spine: 'hips', chest: 'spine', neck: 'chest', head: 'neck' }; for (const k of 'LR') Object.assign(PAR, { ['clav' + k]: 'chest', ['ua' + k]: 'clav' + k, ['fa' + k]: 'ua' + k, ['hand' + k]: 'fa' + k, ['th' + k]: 'hips', ['sh' + k]: 'th' + k, ['ft' + k]: 'sh' + k, ['toe' + k]: 'ft' + k });
const qa = new Q4(), qb = new Q4(), qc = new Q4(), qi = new Q4(), va = V(), vb = V(), vc = V(), vd = V(), K1 = V(), K2 = V(), K3 = V(), K4 = V(), K5 = V(), K6 = V(), m4 = new THREE.Matrix4(), AX = V(1, 0, 0), AY = V(0, 1, 0), AZ = V(0, 0, 1);

/** klipten bir kemiğin model uzayındaki dönüşü; phase 0..1 */
function sample(clip, name, phase, out) {
  const c = clips[clip], B = clips.bones.length, i = clips.bones.indexOf(name), f = clamp(phase, 0, 1) * (c.n - 1), a = Math.floor(f), b = Math.min(a + 1, c.n - 1), t = f - a, k = (a * B + i) * 4, l = (b * B + i) * 4, q = c.q;
  return out.set(q[k] * (1 - t) + q[l] * t, q[k + 1] * (1 - t) + q[l + 1] * t, q[k + 2] * (1 - t) + q[l + 2] * t, q[k + 3] * (1 - t) + q[l + 3] * t).normalize();
}
function hipShift(clip, phase, out) { const c = clips[clip], f = clamp(phase, 0, 1) * (c.n - 1), a = Math.floor(f), b = Math.min(a + 1, c.n - 1), t = f - a; return out.set(...[0, 1, 2].map(k => c.h[a * 3 + k] * (1 - t) + c.h[b * 3 + k] * t)); }
/** f: doğrultu, n: ikinci eksen -> dönüş çerçevesi */
const frame = (f, n, out) => { va.copy(f).normalize(); vb.copy(n).addScaledVector(va, -n.dot(va)).normalize(); vc.crossVectors(va, vb); return out.setFromRotationMatrix(m4.makeBasis(va, vb, vc)); };
const REST = { L: { dir: V(1, 0, 0), hinge: V(0, -1, 0) }, R: { dir: V(-1, 0, 0), hinge: V(0, 1, 0) } }, PALM = V(0, -1, 0);
for (const k of 'LR') { REST[k].arm = frame(REST[k].dir, REST[k].hinge, new Q4()).invert(); REST[k].hand = frame(REST[k].dir, PALM, new Q4()).invert(); }
/* Yaralar: mermi giriş yeri dinlenme duruşunda saklanır (xyz + kanın yayıldığı yarıçap), böylece hareket eden bedende yerinde kalır */
const WOUNDS = 6, NOLAMP = { c: new V3(), d: new THREE.Vector4(0, 1, 0, 1) };
function bleeding(mat, wound, lamp = NOLAMP) {
  mat.onBeforeCompile = s => {
    if (!LOW) tenli(s); s.uniforms.wound = { value: wound }; s.uniforms.lampC = { value: lamp.c }; s.uniforms.lampD = { value: lamp.d }; s.vertexShader = 'varying vec3 vBind;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvBind=position;');
    s.fragmentShader = `uniform vec4 wound[${WOUNDS}];uniform vec3 lampC;uniform vec4 lampD;varying vec3 vBind;float wet=0.;\n` + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
     ${LOW ? '' : TEN}
     for(int i=0;i<${WOUNDS};i++){vec4 w=wound[i];if(w.w<=0.)continue;vec3 q=vBind-w.xyz;q.y*=q.y<0.?.6:1.15; // kan aşağı süzülür
      vec3 b=vBind+.012*sin(vBind.yzx*83.+w.yzx*9.)+.02*sin(vBind.zxy*37.); // eğri büğrü örgü: düzenli desen seçilmesin
      float n=sin(b.x*95.+w.y*40.+b.z*31.)*sin(b.y*70.+b.z*83.)+.5*sin(b.x*211.+b.y*90.)*sin(b.y*187.+b.z*160.-b.x*70.),d=length(q);
      float k=smoothstep(w.w,w.w*.5,d+n*w.w*.17),c=smoothstep(.013,.007,length(vBind-w.xyz)+n*.0015);
      diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.42,.05,.05)+vec3(.045,.001,.001),k*.93);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.010,.002,.002),c);wet=max(wet,k);}${LOW ? '' : 'sacM*=1.-wet;'}diffuseColor.rgb*=lampD.w;`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nif(lampC.r+lampC.g+lampC.b>0.)reflectedLight.directDiffuse+=lampC*(max(dot((vec4(normal,0.)*viewMatrix).xyz,lampD.xyz),0.)*.85+.15)*material.diffuseColor*RECIPROCAL_PI;')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.3,wet*.75);');
  }; mat.customProgramCacheKey = () => 'kanayan'; return mat;
}
const SHADE = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); // gölge çizimi kemikli ve kemiksiz ağ arasında gidip gelirken program aramasın
const shellCache = {}; // tür -> yara yeri aramak için dinlenme duruşundaki köşeler
/* tüfek uzayında bilekler (namlu -z, sağ +x): birinci şahıs elleriyle aynı tutuş */
const GRIP = { R: { p: V(.03, -.06, .115), f: V(.05, -.24, -1), n: V(-1, 0, -.12), pole: V(-.75, -1, -.25) }, L: { p: V(-.062, -.082, -.215), f: V(.62, .03, -.78), n: V(.32, 1, .12), pole: V(.55, -1, .1) } };

const REACT = ['head', 'torso', 'back', 'arm0', 'arm1', 'leg0', 'leg1'], CLUTCH = { head: ['head', V(0, .08, .15)], torso: ['spine', V(.03, .08, .16)], arm0: ['uaR', V(-.14, .02, .07)], leg0: ['thR', V(.02, -.14, .11)], leg1: ['thL', V(0, -.14, .11)] };

/** kopabilecek bütün parçaları önceden, menüdeyken birer birer hazırlar: ilk patlamada takılma olmasın */
export function prepLimbs() {
  const list = [...new Set(Object.values(KILIK.model))].flatMap(t => ['uaL', 'uaR', 'faL', 'faR', 'thL', 'thR', 'shL', 'shR'].map(b => [t, b]));
  const next = () => { const [t, b] = list.shift(); if (!models[t]) return; const sk = models[t].getObjectByName('govde').skeleton; limb(t, b, sk.boneInverses[sk.bones.findIndex(o => o.name == b)]); if (list.length) setTimeout(next, 30); }; setTimeout(next, 300);
}

/* three.js iskeletli ağın çizim sırası için sınır küresi ister ve bunu bulmak için bütün köşeleri işlemcide büker: 35 bin köşe, asker sahneye her girdiğinde takılma.
   Asker kadraja zaten kendi hacmiyle sokulur; sıra için ağın duruş küresi yeter */
THREE.SkinnedMesh.prototype.computeBoundingSphere = function () { const g = this.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); this.boundingSphere = g.boundingSphere.clone(); };

export class Soldier {
  constructor(tur) {
    const type = KILIK.model[tur], el = KILIK.silah[tur]; this.uc = ELDE[el].uc; this.root = clone(models[type]); this.b = {}; this.D = {}; this.pos = {}; this.rest = {}; this.phase = Math.random(); this.move = 0; this.aim = 0; this.legYaw = 0; this.idle = Math.random();
    this.type = type; this.mesh = {}; this.mats = new Map(); this.wounds = Array.from({ length: WOUNDS }, () => new THREE.Vector4(0, 0, 0, 0)); this.wn = 0; this.soak = Array(WOUNDS).fill(0); this.last = null; this.lamp = { c: V(), d: new THREE.Vector4(0, 1, 0, 1) };
    this.re = Object.fromEntries(REACT.map(k => [k, { t: 0, w: 0, amp: 1, at: null, s: 1 }])); // vurulan yere göre tepki pozları
    this.root.traverse(o => {
      if (o.isBone) this.b[o.name] = o; if (!o.isSkinnedMesh) return;
      if (!this.mats.has(o.material)) this.mats.set(o.material, bleeding(o.material.clone(), this.wounds, this.lamp));
      o.material = this.mats.get(o.material); o.castShadow = o.receiveShadow = true; o.customDepthMaterial = SHADE; o.frustumCulled = false; this.mesh[o.name] = o; // govde, varsa bas ve migfer
    });
    for (const n of NAMES) { this.D[n] = new Q4(); this.pos[n] = V(); this.rest[n] = this.b[n].position.clone(); }
    this.hip = this.rest.hips.clone(); this.len = { ua: this.rest.faL.length(), fa: this.rest.handL.length() };
    this.gun = new THREE.Group(); models[el].traverse(m => { if (!m.isMesh) return; const o = new THREE.Mesh(m.geometry, m.material); o.castShadow = true; this.gun.add(o); }); this.root.add(this.gun); kademe(this.root);
    this.proxies(type);
  }
  /** görünmez isabet hacimleri, kemiklere bağlı */
  proxies(type) {
    this.parts = []; const mat = PROXY, add = (bone, geo, name, x, y, z, sx, sy, sz, rz = 0) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.scale.set(sx, sy, sz); o.rotation.z = rz; o.visible = false; o.userData.part = name; o.userData.head = name == 'head'; this.b[bone].add(o); this.parts.push(o); };
    add('head', sphere, 'head', 0, .1, .03, .15, .19, .17); add('neck', sphere, 'head', 0, .03, .01, .08, .08, .08);
    add('chest', box, 'torso', 0, .1, .02, .40, .40, .32); add('spine', box, 'torso', 0, .05, .02, .37, .28, .30); add('hips', box, 'torso', 0, -.02, 0, .36, .24, .27);
    for (const [k, s, i] of [['L', 1, 1], ['R', -1, 0]]) {
      add('ua' + k, tube, 'arm' + i, s * this.len.ua / 2, 0, 0, .075, this.len.ua, .075, Math.PI / 2); add('fa' + k, tube, 'arm' + i, s * (this.len.fa / 2 + .05), 0, 0, .06, this.len.fa + .14, .06, Math.PI / 2);
      const th = this.rest['sh' + k].length(), sh = this.rest['ft' + k].length(); add('th' + k, tube, 'leg' + i, 0, -th / 2, 0, .1, th, .1); add('sh' + k, tube, 'leg' + i, 0, -sh / 2 - .05, 0, .075, sh + .12, .075);
    }
  }
  /** D (model uzayı) -> kemiklerin yerel dönüşleri */
  write() { for (const n of NAMES) { const p = PAR[n]; if (p) this.b[n].quaternion.copy(this.D[p]).invert().multiply(this.D[n]); else { this.b[n].quaternion.copy(this.D[n]); this.b[n].position.copy(this.hip); } } }
  fk() { for (const n of NAMES) { const p = PAR[n]; if (p) this.pos[n].copy(this.rest[n]).applyQuaternion(this.D[p]).add(this.pos[p]); else this.pos[n].copy(this.hip); } }
  /** kemiği ve altındakileri model uzayında döndür */
  turn(n, axis, a) { if (Math.abs(a) < 1e-4) return; qi.setFromAxisAngle(axis, a); for (const c of SUB[n]) this.D[c].premultiply(qi); }
  arm(k, target, f, n, pole) {
    const S = this.pos['ua' + k], a = this.len.ua, b = this.len.fa, d = vd.copy(target).sub(S); let L = d.length(); const lim = (a + b) * .995; if (L > lim) { d.multiplyScalar(lim / L); L = lim; }
    const dir = K1.copy(d).normalize(), c = clamp((a * a + L * L - b * b) / (2 * a * L), -1, 1), pl = K2.copy(pole).addScaledVector(dir, -pole.dot(dir)).normalize(), elbow = K3.copy(dir).multiplyScalar(a * c).addScaledVector(pl, a * Math.sqrt(1 - c * c)), up = K4.copy(elbow).normalize(), fo = K5.copy(d).sub(elbow).normalize(), hinge = K6.crossVectors(up, fo).normalize();
    this.D['ua' + k].copy(frame(up, hinge, qa)).multiply(REST[k].arm); this.D['fa' + k].copy(frame(fo, hinge, qa)).multiply(REST[k].arm); this.D['hand' + k].copy(frame(f, n, qa)).multiply(REST[k].hand);
    /* önkol burulmasını bileğe yaklaştır */
    qb.copy(this.D['hand' + k]).multiply(qc.copy(this.D['fa' + k]).invert()); const pr = qb.x * fo.x + qb.y * fo.y + qb.z * fo.z; let tw = 2 * Math.atan2(pr, qb.w); if (tw > Math.PI) tw -= 2 * Math.PI; if (tw < -Math.PI) tw += 2 * Math.PI; this.D['fa' + k].premultiply(qb.setFromAxisAngle(fo, clamp(tw, -1.6, 1.6) * .5));
  }
  /**
   * @param o {speed: m/s (ölçeklenmiş), dirX, dirZ: yerel hareket yönü, aim: 0..1, pitch, S: yaylar, dt, sight: hedefte}
   */
  update(o) {
    const { dt, S } = o, D = this.D; this.move += ((o.speed > .1 ? 1 : 0) - this.move) * Math.min(1, dt * 9);
    const clip = o.speed < 2 ? 'walk' : o.speed < 4.1 ? 'jog' : 'sprint', stride = { walk: 1.45, jog: 3.0, sprint: 3.5 }[clip]; if (o.speed > .1) this.clip = clip; const lc = this.clip || 'walk';
    /* geri ya da yana giderken bacaklar harekete, gövde hedefe bakar */
    let ly = o.speed > .1 ? Math.atan2(o.dirX, o.dirZ) : 0, rev = 1; if (Math.abs(ly) > 1.9) { ly -= Math.sign(ly) * Math.PI; rev = -1; } this.legYaw += (clamp(ly, -1.35, 1.35) - this.legYaw) * Math.min(1, dt * 8);
    this.phase = (this.phase + rev * o.speed * dt / stride + 1) % 1; this.idle = (this.idle + dt / clips.idle.T) % 1; const mv = this.move * this.move * (3 - 2 * this.move);
    for (const n of NAMES) { sample('idle', n, this.idle, D[n]); if (mv > .01) D[n].slerp(sample(lc, n, this.phase, qa), mv); }
    hipShift('idle', this.idle, va); hipShift(lc, this.phase, vb); va.lerp(vb, mv); this.hip.copy(this.rest.hips); this.hip.y += va.y * .95; this.hip.x += va.x * .5;
    const y = this.legYaw * mv; this.turn('hips', AY, y); this.turn('spine', AY, -y);
    /* nişan duruşu: sol omuz öne */
    const R = this.re; let live = 0; for (const k of REACT) { const r = R[k]; r.t -= dt; r.w += ((r.t > 0 ? r.amp : 0) - r.w) * Math.min(1, dt * (r.t > 0 ? 16 : 4.5)); live = Math.max(live, r.w); } const duck = this.duck = (o.duck ?? 0) * (1 - mv); live = Math.max(live, duck);
    const drop = 1 - Math.min(1, Math.max(R.arm0.w * 1.1, R.arm1.w * .75, R.head.w * .9, R.torso.w * .7, R.back.w * .85, R.leg0.w * .75, R.leg1.w * .75, duck * .8)), A = o.aim * drop; { this.turn('spine', AY, -.3 - .22 * A); this.turn('neck', AY, .3 + .22 * A); this.turn('spine', AX, .06 + .1 * A); this.turn('neck', AX, -.08 * A); this.turn('chest', AX, -o.pitch * .35 * A); }
    /* isabet yayları */
    this.turn('spine', AX, S.x.x * .55); this.turn('chest', AX, S.x.x * .5); this.turn('spine', AZ, S.z.x * .55); this.turn('chest', AZ, S.z.x * .5); this.turn('spine', AY, S.y.x); this.turn('neck', AX, S.hx.x * .5); this.turn('head', AX, S.hx.x * .6); this.turn('neck', AZ, S.hz.x * .5); this.turn('head', AZ, S.hz.x * .6);
    for (const [k, i] of [['R', 0], ['L', 1]]) { const h = Math.max(0, S['l' + i].x); if (h > .001) { this.turn('th' + k, AX, -h * .45); this.turn('sh' + k, AX, h * 1.1); this.hip.y -= h * .07; } }
    if (live > .01) this.pose(y); else this.fk();
    {
      const G = this.gun, kick = S.kick.x, a0 = S.a0.x + S.a1.x, sh = this.pos.uaR; // dipçik omuz çukurunda
      G.rotation.set(0, 0, 0); qa.setFromAxisAngle(AY, Math.PI); qb.setFromAxisAngle(AX, -o.pitch * A + .62 * (1 - A) - kick * .22 + a0 * .22); qc.setFromAxisAngle(AY, .55 * (1 - A) + a0 * .1); G.quaternion.copy(qc).multiply(qb).multiply(qa);
      va.set(0, -.03, .318).applyQuaternion(G.quaternion); G.position.set(sh.x + .085 + .03 * (1 - A), sh.y - .015 - .1 * (1 - A) - R.arm0.w * .13 - kick * .01, sh.z + .085 - kick * .05).sub(va);
      for (const k of 'RL') { const g = GRIP[k], t = g.p.clone().applyQuaternion(G.quaternion).add(G.position), h = Math.max(0, S[k == 'R' ? 'a0' : 'a1'].x); t.y -= h * .12; this.arm(k, t, vd.copy(g.f).applyQuaternion(G.quaternion).clone(), g.n.clone().applyQuaternion(G.quaternion), g.pole); }
    }
    if (live > .01) this.clutch();
    this.write();
  }
  /** @param part vurulan bölge, lz merminin yerel z yönü (+: arkadan), amp 0..1 şiddet, hold saniye */
  react(part, lz, lx, amp, hold) { const k = part == 'torso' && lz > .3 ? 'back' : part, r = this.re[k]; Object.assign(r, { t: hold, amp, at: this.last, s: lx < 0 ? -1 : 1 }); }
  /** tepki pozları: karnına kapanma, geriye kavislenme, başın savrulması, kolun düşmesi, tek diz üstüne çökme. @param yaw bacakların yönü */
  pose(yaw) {
    const R = this.re, D = this.D, t = R.torso.w, b = R.back.w, h = R.head.w, p = this.pos; this.fk(); const foot = Math.min(p.toeL.y, p.toeR.y);
    this.turn('spine', AX, .52 * t - .3 * b - .2 * h + .16 * (R.arm0.w + R.arm1.w)); this.turn('chest', AX, .42 * t - .34 * b - .24 * h); this.turn('neck', AX, -.1 * t - .3 * b - .26 * h); this.turn('head', AX, .22 * t - .2 * b - .22 * h);
    this.turn('neck', AZ, -.3 * h * R.head.s); this.turn('spine', AZ, -.12 * h * R.head.s); this.turn('hips', AX, .12 * t);
    this.turn('spine', AY, .42 * R.arm1.w - .42 * R.arm0.w); this.turn('spine', AZ, .16 * R.arm0.w - .16 * R.arm1.w); this.turn('neck', AZ, .14 * R.arm0.w - .14 * R.arm1.w);
    const k0 = .62 * t + .4 * b + .22 * h; for (const k of 'LR') { this.turn('th' + k, AX, -k0); this.turn('sh' + k, AX, k0 * 1.9); this.turn('ft' + k, AX, -k0 * .9); }
    for (const [k, o, w, s] of [['R', 'L', Math.max(R.leg0.w, this.duck * (1 - R.leg1.w)), -1], ['L', 'R', R.leg1.w, 1]]) if (w > .005) { // vurulan diz yere iner, öteki ayak önde kalır
      const e = Math.min(1, w * 1.05), to = (n, a, z = 0) => D[n].slerp(qb.setFromAxisAngle(AY, yaw).multiply(qc.setFromAxisAngle(AX, a)).multiply(qi.setFromAxisAngle(AZ, z)), e);
      to('th' + k, .08, s * .1); to('sh' + k, 1.5); to('ft' + k, 1.0); to('toe' + k, .1); to('th' + o, -1.3, -s * .16); to('sh' + o, .06); to('ft' + o, 0); to('toe' + o, 0);
      this.turn('spine', AX, .3 * w); this.turn('chest', AX, .22 * w); this.turn('spine', AZ, -s * .16 * w); this.turn('neck', AX, -.2 * w);
    }
    this.fk(); this.hip.y += foot - Math.min(p.toeL.y, p.toeR.y, p.shL.y - .045, p.shR.y - .045); this.fk();
  }
  /** kolu hedefe w kadar uzat (öncekinden yumuşak geçiş) */
  reach(k, t, f, n, pole, w) { const N = ['ua' + k, 'fa' + k, 'hand' + k], old = N.map(i => this.D[i].clone()); this.arm(k, t, f, n, pole); N.forEach((i, j) => this.D[i].slerpQuaternions(old[j], this.D[i], w)); }
  /** sol el silahı bırakıp vurulan yeri tutar; vurulan kol boşa düşer */
  clutch() {
    const R = this.re, p = this.pos, L = (this.len.ua + this.len.fa) * .96; let k = null; for (const c in CLUTCH) if (R[c].w > .02 && (!k || R[c].w > R[k].w)) k = c;
    if (k) {
      const r = R[k], [bone, off] = r.at || CLUTCH[k], q = this.D[bone], out = V(off.x, k == 'head' ? off.y - .08 : 0, Math.max(off.z, .03)).normalize().applyQuaternion(q), f = V(out.z, 0, -out.x).negate(); if (f.x > 0) f.negate(); f.y += .4; f.normalize();
      const t = off.clone().applyQuaternion(q).add(p[bone]).addScaledVector(out, .05).addScaledVector(f, -.085); this.reach('L', t, f, out.clone().negate(), V(.8, -1, .15), Math.min(1, r.w * 1.25));
    }
    if (R.back.w > .02) this.reach('L', V(.42, .02, .16).add(p.uaL), V(.8, .3, .3), V(0, -1, .3), V(.3, -1, -.4), R.back.w * .8);
    if (R.arm1.w > .02) this.reach('L', V(.13, -L * .97, .05).add(p.uaL), V(.05, -1, .15), V(-1, 0, .1), V(.4, 0, -1), Math.min(1, R.arm1.w * 1.1));
  }
  /** hikâyede bulunduğu yerin pişmiş lamba ışığı (c renk, d yön) ve kapalı yer karartması (d.w) */
  light(W, p, s) { const { c, d } = this.lamp, k = W.dim(s); if (W.lampy) { const r = W.light(p.x, p.y + 1, p.z, s), n = Math.hypot(r[3], r[4], r[5]) || 1; c.set(r[0] + .3, r[1] + .33, r[2] + .36); d.set(r[3] / n, r[4] / n, r[5] / n, k); } else d.w = k; }
  muzzle(out) { return this.gun.localToWorld(out.set(...this.uc)); }

  /* ---------- düşüş ---------- */
  /** @param vel gövdenin hızı, imp vurulan bölgeye darbe (ikisi de model uzayında), part vurulan bölge */
  limp(vel, imp, part, buckle) {
    this.fk(); const P = {}; const add = (n, v, r, m = 1) => { P[n] = { p: v.clone(), o: v.clone(), r, im: 1 / m }; }, p = this.pos;
    add('hip', p.hips, .12, 2); add('neck', p.neck, .09, 1.5); add('head', va.set(0, .15, .03).applyQuaternion(this.D.head).add(p.head), .12, 1.2);
    for (const k of 'LR') { add('ua' + k, p['ua' + k], .1, 1.5); add('fa' + k, p['fa' + k], .055, .7); add('hand' + k, p['hand' + k], .045, .5); add('th' + k, p['th' + k], .11, 1.8); add('sh' + k, p['sh' + k], .07, 1); add('ft' + k, p['ft' + k], .07, .8); }
    const C = [], link = (a, b, k = 1, min = 0) => C.push({ a: P[a], b: P[b], d: P[a].p.distanceTo(P[b].p), k, min }), core = ['hip', 'thL', 'thR', 'neck', 'uaL', 'uaR'];
    core.forEach((a, i) => core.slice(i + 1).forEach(b => link(a, b, (a + b).includes('ua') && (a + b).includes('th') ? .55 : 1)));
    const arm = this.len.ua + this.len.fa; // min verilen bağ yalnızca en az uzaklığı korur (eklem sınırı)
    link('neck', 'head'); link('head', 'uaL', 1, .16); link('head', 'uaR', 1, .16); link('head', 'hip', 1, .78 * P.head.p.distanceTo(P.hip.p));
    for (const k of 'LR') { link('ua' + k, 'fa' + k); link('fa' + k, 'hand' + k); link('th' + k, 'sh' + k); link('sh' + k, 'ft' + k); link('ua' + k, 'hand' + k, 1, .3 * arm); link('th' + k, 'ft' + k, 1, .36); link('fa' + k, 'hip', 1, .14); }
    link('shL', 'shR', 1, .15); link('ftL', 'ftR', 1, .14);
    const h = 1 / 120, hitAt = { head: ['head', 'neck'], torso: ['neck', 'uaL', 'uaR', 'hip'], leg0: ['shR', 'thR'], leg1: ['shL', 'thL'], arm0: ['uaR', 'faR', 'neck'], arm1: ['uaL', 'faL', 'neck'] }[part] || ['neck'];
    for (const [n, q] of Object.entries(P)) { q.o.addScaledVector(vel, -h * (q.p.y / 1.2)); if (n[0] == 's' && n[1] == 'h') q.o.z -= buckle * h; }
    const f = 1 / hitAt.length * 2.2; hitAt.forEach(n => P[n].o.addScaledVector(imp, -h * f));
    this.rag = { P, C, all: Object.values(P), t: 0, acc: 0, hit: false, still: false, D0: Object.fromEntries(NAMES.map(n => [n, this.D[n].clone()])), hipOff: p.hips.clone().sub(P.hip.p) };
    const R = this.rag; R.core0 = this.coreFrame(new Q4()); const dir = (a, b) => P[b].p.clone().sub(P[a].p).normalize(); R.d0 = {}; for (const k of 'LR') { R.d0['ua' + k] = dir('ua' + k, 'fa' + k); R.d0['fa' + k] = dir('fa' + k, 'hand' + k); R.d0['th' + k] = dir('th' + k, 'sh' + k); R.d0['sh' + k] = dir('sh' + k, 'ft' + k); } R.d0.head = dir('neck', 'head');
  }
  coreFrame(out) { const P = this.rag.P; vd.copy(P.uaL.p).add(P.uaR.p).sub(P.thL.p).sub(P.thR.p); const x = V().copy(P.uaL.p).sub(P.uaR.p).add(P.thL.p).sub(P.thR.p); return frame(vd.clone(), x, out); }
  /** @param cols yakındaki engeller (model uzayında {x,z,r}) @returns yere ilk çarpma hızı ya da 0 */
  fall(dt, cols) {
    const R = this.rag; if (R.still) return 0; R.t += dt; R.acc = Math.min(R.acc + dt, .06); const h = 1 / 120; let slam = 0;
    while (R.acc >= h) {
      R.acc -= h; let mo = 0;
      for (const q of R.all) { const vx = (q.p.x - q.o.x) * .995, vy = (q.p.y - q.o.y) * .998, vz = (q.p.z - q.o.z) * .995; q.o.copy(q.p); q.p.x += vx; q.p.y += vy - 10.5 * h * h; q.p.z += vz; mo += Math.abs(vx) + Math.abs(vy) + Math.abs(vz); }
      for (let it = 0; it < 7; it++) {
        for (const c of R.C) { va.copy(c.b.p).sub(c.a.p); const l = va.length() || 1e-6, d = c.min || c.d; if (c.min && l >= d) continue; const w = c.a.im + c.b.im; va.multiplyScalar((l - d) / l * c.k / w); c.a.p.addScaledVector(va, c.a.im); c.b.p.addScaledVector(va, -c.b.im); }
        for (const q of R.all) if (q.p.y < q.r) { const v = q.o.y - q.p.y; if (it == 0 && !R.hit && (q == R.P.neck || q == R.P.head || q == R.P.uaL || q == R.P.uaR) && v > .008) { R.hit = true; slam = v / h; } q.p.y = q.r; q.o.x += (q.p.x - q.o.x) * .28; q.o.z += (q.p.z - q.o.z) * .28; q.o.y = Math.min(q.o.y, q.p.y + v * .12); }
      }
      if (cols) for (const c of cols) for (const q of R.all) { const x = q.p.x - c.x, z = q.p.z - c.z, d = Math.hypot(x, z), m = c.r * .88 + q.r * .5; if (d < m && d > 0) { q.p.x = c.x + x / d * m; q.p.z = c.z + z / d * m; } }
      if (R.t > 1.2 && mo < .006 || R.t > 3.2) { R.still = true; break; }
    }
    /* parçacıklardan kemik dönüşleri */
    const P = R.P, D = this.D, dc = this.coreFrame(new Q4()).multiply(qc.copy(R.core0).invert());
    for (const n of ['hips', 'spine', 'chest', 'clavL', 'clavR', 'neck']) D[n].copy(dc).multiply(R.D0[n]);
    const swing = (n, a, b, base) => { const from = R.d0[n].clone().applyQuaternion(base), to = vb.copy(P[b].p).sub(P[a].p).normalize(); const q = new Q4().setFromUnitVectors(from, to).multiply(base); D[n].copy(q).multiply(R.D0[n]); return q; };
    const hq = swing('head', 'neck', 'head', dc); D.neck.copy(dc).slerp(hq, .5).multiply(R.D0.neck);
    for (const k of 'LR') { const u = swing('ua' + k, 'ua' + k, 'fa' + k, dc), f = swing('fa' + k, 'fa' + k, 'hand' + k, u); D['hand' + k].copy(f).multiply(R.D0['hand' + k]); const t = swing('th' + k, 'th' + k, 'sh' + k, dc), s = swing('sh' + k, 'sh' + k, 'ft' + k, t); D['ft' + k].copy(s).multiply(R.D0['ft' + k]); D['toe' + k].copy(s).multiply(R.D0['toe' + k]); }
    /* kalça: gövde çerçevesinin ortalaması kemik uzunluklarını korusun */
    this.hip.copy(P.thL.p).add(P.thR.p).multiplyScalar(.5).sub(va.copy(this.rest.thL).add(this.rest.thR).multiplyScalar(.5).applyQuaternion(D.hips)); this.write(); return slam;
  }
  /** merminin girdiği yeri bulur ve kanatır @returns {'migfer'|'beden'} hangi parçaya değdi */
  wound(bone, point, dir, size) {
    const sk = this.mesh.govde.skeleton, i = sk.bones.findIndex(b => b.name == bone.name); if (i < 0) return 'beden';
    m4.copy(sk.boneInverses[i]).invert().multiply(mw.copy(bone.matrixWorld).invert()); const o = va.copy(point).applyMatrix4(m4), d = vb.copy(dir).transformDirection(m4);
    const S = shellCache[this.type] ??= Object.entries(this.mesh).map(([n, m]) => ({ n, a: m.geometry.attributes.position.array })); let best = 1e9, bt = 0, name = 'beden';
    for (const { n, a } of S) { if (n == 'migfer' && !this.mesh.migfer.visible) continue; for (let k = 0; k < a.length; k += 3) { const x = a[k] - o.x, y = a[k + 1] - o.y, z = a[k + 2] - o.z, t = x * d.x + y * d.y + z * d.z; if (t < -.25 || t > .45) continue; const p = Math.sqrt(Math.max(0, x * x + y * y + z * z - t * t)), c = t + p * 7; if (c < best) { best = c; bt = t; name = n == 'migfer' ? n : 'beden'; } } }
    if (name == 'migfer' && this.mesh.migfer.userData.kumas) name = 'beden'; if (name == 'beden' && best < 1e8) { const w = this.wounds[this.wn]; w.set(o.x + d.x * bt, o.y + d.y * bt, o.z + d.z * bt, .018); this.soak[this.wn] = size; this.wn = (this.wn + 1) % WOUNDS; this.last = [bone.name, V(w.x, w.y, w.z).applyMatrix4(sk.boneInverses[i])]; }
    return name;
  }
  /** kan kumaşa yavaşça yayılır */
  bleed(dt) { for (let i = 0; i < WOUNDS; i++) { const w = this.wounds[i]; if (w.w > 0 && w.w < this.soak[i]) w.w += (this.soak[i] - w.w) * Math.min(1, dt * 2.2); } }
  /** miğferi baştan ayırır; fırlatılacak bağımsız nesneyi döndürür */
  popHelmet() {
    const h = this.mesh.migfer; if (!h?.visible) return null; h.visible = false; const sk = h.skeleton, b = this.b.head, i = sk.bones.indexOf(b), g = helmGeo[this.type] ??= (() => { const q = h.geometry.clone(); q.deleteAttribute('skinIndex'); q.deleteAttribute('skinWeight'); q.computeBoundingBox(); const c = q.boundingBox.getCenter(V()); q.translate(-c.x, -c.y, -c.z); q.userData.c = c; return q; })();
    const o = new THREE.Mesh(g, helmMat[this.type] ??= models[this.type].getObjectByName('migfer').material); o.castShadow = true; m4.copy(b.matrixWorld).multiply(sk.boneInverses[i]).multiply(mw.makeTranslation(g.userData.c)).decompose(o.position, o.quaternion, o.scale); return o;
  }
  /** uzvu koparır: gövdede kemiği eklemde sıfırlar, kopan parçayı bağımsız nesne olarak döndürür */
  sever(bone) {
    const b = this.b[bone], sk = this.mesh.govde.skeleton, i = sk.bones.indexOf(b), L = limb(this.type, bone, sk.boneInverses[i]), o = new THREE.Group();
    for (const { g, m } of L.parts) { const q = new THREE.Mesh(g, m); q.position.copy(L.c).negate(); q.castShadow = true; o.add(q); }
    const cap = new THREE.Mesh(...goreCap()), r = STUMP[bone.slice(0, 2)]; cap.scale.setScalar(r); cap.position.copy(L.j).sub(L.c).addScaledVector(L.dir, r * .15); cap.quaternion.setFromUnitVectors(AY, va.copy(L.dir).negate()); o.add(cap);
    m4.copy(b.matrixWorld).multiply(sk.boneInverses[i]).multiply(mw.makeTranslation(L.c)).decompose(o.position, o.quaternion, o.scale); o.userData.axis = L.dir; o.userData.end = cap;
    const st = new THREE.Mesh(...goreCap()); st.scale.setScalar(r * 1.05); st.position.copy(this.rest[bone]).addScaledVector(L.dir, -r * .35); st.quaternion.setFromUnitVectors(AY, L.dir); st.castShadow = true; this.b[PAR[bone]].add(st);
    b.scale.setScalar(1e-4); const w = this.wounds[this.wn]; w.set(L.j.x, L.j.y, L.j.z, r * 1.5); this.soak[this.wn] = r * 2.6; this.wn = (this.wn + 1) % WOUNDS; return { o, stump: st };
  }
  /** kadraj dışındaki asker çizilmez; gölgesi görünen alana düşüyorsa yalnızca gölgesi çizilir */
  offscreen(off, shade) { if (off != this.off) { this.off = off; for (const o of Object.values(this.mesh)) { o.layers.set(off ? OFF : 0); o.layers.enable(STAT); } } if (off && shade) for (const o of Object.values(this.mesh)) if (o.visible) o.skeleton.update(); }
  flash(v) { for (const m of this.mats.values()) m.emissive.setRGB(v, v * .55, v * .45); }
  dispose() { birak(this.root); for (const m of this.mats.values()) m.dispose(); for (const o of Object.values(this.mesh)) o.skeleton.dispose(); }
}
onBirak(p => { for (const C of [shellCache, helmGeo, helmMat]) for (const k in C) if (k.startsWith(p)) { C[k].dispose?.(); delete C[k]; } for (const k in limbs) if (k.startsWith(p)) { limbs[k].parts.forEach(q => { q.g.dispose(); q.m.dispose(); }); delete limbs[k]; } });
const helmGeo = {}, helmMat = {}, mw = new THREE.Matrix4();
const SUB = {}; for (const n of NAMES) SUB[n] = NAMES.filter(c => { for (let p = c; p; p = PAR[p]) if (p == n) return true; });
/* ---------- kopan uzuvlar ---------- */
const STUMP = { ua: .066, fa: .05, th: .092, sh: .062 }, limbs = {}; let capG, capM;
/** ıslak et kesiti ve ortasında kemik; +y dışarı bakar, yarıçap 1 */
function goreCap() {
  if (!capG) {
    const paint = (g, f) => { const p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.set(f(p.getX(i), p.getY(i), p.getZ(i)), i * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.deleteAttribute('uv'); return g; };
    const m = new THREE.SphereGeometry(1, 22, 14), p = m.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + .13 * Math.sin(x * 9 + 1) * Math.sin(z * 8) + .07 * Math.sin(y * 13 + x * 17); p.setXYZ(i, x * k, y * k * (y > 0 ? .38 : .9), z * k); } m.computeVertexNormals();
    const bone = new THREE.CylinderGeometry(.21, .24, .5, 9).translate(.08, .42, -.05); paint(m, (x, y, z) => { const f = .5 + .5 * Math.sin(x * 15 + z * 6) * Math.sin(z * 14); return y > .1 ? [.2 + .16 * f, .012 + .02 * f, .012 + .015 * f] : [.09, .008, .008]; }); paint(bone, (x, y, z) => y > .6 && Math.hypot(x - .08, z + .05) < .1 ? [.25, .03, .02] : [.62, .5, .38]);
    capG = mergeGeometries([m.toNonIndexed(), bone.toNonIndexed()]); capM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .26 });
  } return [capG, capM];
}
/** kemiğe bağlı üçgenler dinlenme duruşunda, dirsek/diz hafif bükülü. @returns {parts, j eklem, c merkez, dir uzvun yönü} */
function limb(type, bone, inv) {
  return limbs[type + bone] ??= (() => {
    const set = SUB[bone], kid = { ua: 'fa', th: 'sh' }[bone.slice(0, 2)], k = bone.at(-1), leg = bone[0] == 't' || bone[0] == 's', dir = leg ? V(0, -1, 0) : V(k == 'L' ? 1 : -1, 0, 0), j = V().setFromMatrixPosition(inv.clone().invert()), parts = [], bb = new THREE.Box3();
    models[type].traverse(s => {
      if (!s.isSkinnedMesh || s.name == 'migfer') return; const g = s.geometry, A = g.attributes, B = s.skeleton.bones, bent = kid ? SUB[kid + k] : [], jk = kid ? V().setFromMatrixPosition(s.skeleton.boneInverses[B.findIndex(b => b.name == kid + k)].clone().invert()) : null, q = new Q4().setFromAxisAngle(leg ? AX : REST[k].hinge, leg ? .75 : .6);
      const own = new Uint8Array(A.position.count), bi = new Set(set.map(n => B.findIndex(b => b.name == n))), si = A.skinIndex, sw = A.skinWeight; for (let i = 0; i < own.length; i++) { let t = 0; for (let c = 0; c < 4; c++) if (bi.has(si.getComponent(i, c))) t += sw.getComponent(i, c); own[i] = t >= .5; }
      const w = (i, names) => { let t = 0; for (let c = 0; c < 4; c++) if (names.includes(B[A.skinIndex.getComponent(i, c)]?.name)) t += A.skinWeight.getComponent(i, c); return t; }, map = new Map(), P = [], N = [], U = [], I = [], ix = g.index;
      for (let t = 0; t < ix.count; t += 3) {
        const T = [ix.getX(t), ix.getX(t + 1), ix.getX(t + 2)]; if (!(own[T[0]] && own[T[1]] && own[T[2]])) continue;
        for (const i of T) { if (!map.has(i)) { map.set(i, map.size); const p = V().fromBufferAttribute(A.position, i), n = V().fromBufferAttribute(A.normal, i), b = kid ? w(i, bent) : 0; if (b > 0) { const r = new Q4().slerp(q, b); p.sub(jk).applyQuaternion(r).add(jk); n.applyQuaternion(r); } bb.expandByPoint(p); P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); U.push(A.uv.getX(i), A.uv.getY(i)); } I.push(map.get(i)); }
      }
      if (!I.length) return; const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); o.setIndex(I);
      const wounds = Array.from({ length: WOUNDS }, () => new THREE.Vector4(0, 0, 0, 0)); wounds[0].set(j.x, j.y, j.z, STUMP[bone.slice(0, 2)] * 2.6); parts.push({ g: o, m: bleeding(s.material.clone(), wounds) });
    });
    return { parts, j, dir, c: bb.getCenter(V()) };
  })();
}
const PROXY = new THREE.MeshBasicMaterial(), box = new THREE.BoxGeometry(1, 1, 1), sphere = new THREE.SphereGeometry(1, 12, 9), tube = new THREE.CylinderGeometry(1, 1, 1, 8);
