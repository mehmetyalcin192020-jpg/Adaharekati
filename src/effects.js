/* Parçacıklar, mermi izleri, kovanlar ve mermi delikleri. Hepsi havuzdan çalışır: ateş ederken nesne yaratılmaz. */
import * as THREE from 'three';
import { rand } from './utils.js';
import { PARLA } from './yansima.js';
import { G } from './state.js';
import { scene, camera, LOW, sisler, derin, derinP } from './scene.js';
import { sfx } from './audio.js';

const V = new THREE.Vector3(), Q = new THREE.Quaternion(), O = new THREE.Object3D(), Z = new THREE.Vector3(0, 0, 1);
const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
/** duman, toz ve kanın sahne ışığına göre rengi */
const lit = [1, 1, 1]; export const setLit = c => { for (let i = 0; i < 3; i++) lit[i] = c[i]; };

function canvasTex(size, draw) {
  const c = document.createElement('canvas'); c.width = c.height = size; draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/* ---------- yumuşak parçacıklar (duman, toz, kan, kıvılcım): tek çizim çağrısı ---------- */
const N = LOW ? 1000 : 1800;
const parts = Array.from({ length: N }, () => ({ life: 0 }));
let head = 0;
const pg = new THREE.BufferGeometry();
const aPos = new THREE.BufferAttribute(new Float32Array(N * 3), 3), aCol = new THREE.BufferAttribute(new Float32Array(N * 4), 4), aInfo = new THREE.BufferAttribute(new Float32Array(N * 3), 3);
for (const [n, a] of [['position', aPos], ['col', aCol], ['info', aInfo]]) { a.setUsage(THREE.DynamicDrawUsage); pg.setAttribute(n, a); }
const smokeTex = canvasTex(128, (c, s) => {
  for (let i = 0; i < 26; i++) {
    const a = Math.random() * 6.28, d = Math.random() * s * .24, r = s * (.1 + Math.random() * .16), x = s / 2 + Math.cos(a) * d, y = s / 2 + Math.sin(a) * d;
    const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(255,255,255,.3)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, s, s);
  }
});
const pMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  uniforms: { map: { value: smokeTex }, h: { value: 600 }, ...LOW ? {} : { tDepth: derin, proj: derinP, yum: { value: 0 } } },
  vertexShader: `attribute vec4 col;attribute vec3 info;uniform float h;varying vec4 vC;varying vec2 vI,vZ;
    void main(){vC=col;vI=info.yz;vec4 m=modelViewMatrix*vec4(position,1.);vZ=vec2(-m.z,info.x);gl_Position=projectionMatrix*m;
    gl_PointSize=info.x<=0.?0.:min(info.x*h*projectionMatrix[1][1]/max(.05,-m.z),h*1.2);if(info.x<=0.)gl_Position=vec4(2.,2.,2.,1.);}`,
  fragmentShader: `uniform sampler2D map;varying vec4 vC;varying vec2 vI,vZ;${LOW ? '' : 'uniform sampler2D tDepth;uniform vec4 proj;uniform float yum;'}
    void main(){vec2 p=gl_PointCoord-.5;float s=sin(vI.y),c=cos(vI.y);p=mat2(c,-s,s,c)*p;
    float a=vI.x>.5?smoothstep(.5,.1,length(p)):texture2D(map,p+.5).a;a*=vC.a;${LOW ? '' : `if(yum>.5){float d=texelFetch(tDepth,ivec2(gl_FragCoord.xy),0).x,z=proj.z*proj.w/(proj.w-d*(proj.w-proj.z))-vZ.x;a*=vI.x>.5?step(0.,z+.02):clamp(z/(vZ.y*.35+.02),0.,1.);}`}if(a<.004)discard; // duman duvara ve yere girerken kesilmez, yumuşakça söner
   
    gl_FragColor=vec4(vC.rgb,1.);
    #include <colorspace_fragment>
    gl_FragColor=vec4(gl_FragColor.rgb*a,vI.x>1.5?0.:a);}`, // tür 0 duman, 1 damla, 2 parlayan kıvılcım
});
const points = new THREE.Points(pg, pMat); points.frustumCulled = false; points.renderOrder = 5; scene.add(points); sisler(points); if (!LOW) points.onBeforeRender = (r, s, c) => { pMat.uniforms.yum.value = c == camera ? 1 : 0; };
const C = new THREE.Color();
export function particle(pos, o) {
  const p = parts[head]; head = (head + 1) % N;
  C.set(o.color ?? 0xffffff); if (!o.hdr && o.kind != 2) { C.r *= lit[0]; C.g *= lit[1]; C.b *= lit[2]; }
  Object.assign(p, { x: pos.x, y: pos.y, z: pos.z, vx: 0, vy: 0, vz: 0, g: 0, drag: 0, size: .1, grow: 0, a: 1, kind: 0, floor: false, stain: 0, fy: undefined, fn: 0, rot: rand(0, 6), spin: rand(-1, 1) }, o, { r: C.r * (o.hdr ?? 1), gr: C.g * (o.hdr ?? 1), b: C.b * (o.hdr ?? 1) }); // hdr > 1: bloom'da parlar
  p.max = p.life = o.life ?? .5;
}
let busy = 0; // canlı parçacık yoksa ekran kartına veri gönderilmez
/** Parçacığın altındaki zemin. Duranın zemini değişmez; havada, yerden uzak olanınki dört karede bir sorulur (o arada zemine yetişemez) */
function altim(o, x, y, z, v) { if (x === o.fx && z === o.fz && o.fy !== undefined) return o.fy; if (o.fy !== undefined && y > o.fy + .4 + v * .07 && ++o.fn & 3) return -99; o.fn = 0; o.fx = x; o.fz = z; return o.fy = G.floorY(x, z, y); }
function updateParticles(dt) {
  let live = 0;
  for (let i = 0; i < N; i++) {
    const p = parts[i];
    if (p.life <= 0) { if (aInfo.array[i * 3]) aInfo.array[i * 3] = 0; continue; }
    live++; p.life -= dt; const k = Math.exp(-p.drag * dt);
    p.vx *= k; p.vy = p.vy * k - p.g * dt; p.vz *= k;
    p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.size += p.grow * dt; p.rot += p.spin * dt;
    const gy = p.floor ? altim(p, p.x, p.y, p.z, Math.abs(p.vx) + Math.abs(p.vy) + Math.abs(p.vz)) : 0; if (p.floor && p.y < gy + .02) { if (p.stain) { V.set(p.vx, 0, p.vz); drops.add(n0.set(p.x, gy, p.z), UP, p.stain * rand(.6, 1.4), V.lengthSq() > 1 ? V : null); p.life = 0; } p.y = gy + .02; p.vx = p.vy = p.vz = 0; }
    const f = Math.max(0, p.life / p.max);
    aPos.setXYZ(i, p.x, p.y, p.z); aCol.setXYZW(i, p.r, p.gr, p.b, p.a * Math.min(1, f * 1.6)); aInfo.setXYZ(i, p.life > 0 ? p.size : 0, p.kind, p.rot);
  }
  if (live || busy) aPos.needsUpdate = aCol.needsUpdate = aInfo.needsUpdate = true; busy = live;
}
/** Bir yönde saçılan parçacıklar */
export function spray(pos, dir, n, spread, speed, o) {
  for (let i = 0; i < n; i++) {
    V.set(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(spread).add(dir).multiplyScalar(speed * rand(.35, 1));
    particle(pos, { ...o, vx: V.x, vy: V.y, vz: V.z, size: (o.size ?? .1) * rand(.6, 1.3), life: (o.life ?? .5) * rand(.6, 1.2) });
  }
}

/* ---------- katı parçalar: kovan, taş ve tahta kırığı ---------- */
class Debris {
  constructor(geo, mat, n, sound) {
    this.m = new THREE.InstancedMesh(geo, mat, n); this.m.frustumCulled = false; this.m.castShadow = false; this.sound = sound;
    this.items = Array.from({ length: n }, () => ({ life: 0, p: new THREE.Vector3(), v: new THREE.Vector3(), r: new THREE.Euler(), w: new THREE.Vector3(), s: new THREE.Vector3() }));
    this.i = 0; for (let i = 0; i < n; i++) { this.m.setMatrixAt(i, HIDE); this.m.setColorAt(i, C.set(0xffffff)); } scene.add(this.m);
  }
  add(pos, vel, scale, life, color) {
    const k = this.i, e = this.items[k]; this.i = (k + 1) % this.items.length;
    e.p.copy(pos); e.v.copy(vel); e.r.set(rand(0, 6), rand(0, 6), rand(0, 6)); e.w.set(rand(-20, 20), rand(-20, 20), rand(-20, 20)); e.s.copy(scale); e.life = life; e.hits = 0; e.fy = undefined; e.fn = 0;
    if (color !== undefined) { this.m.setColorAt(k, C.set(color)); this.m.instanceColor.needsUpdate = true; }
  }
  update(dt) {
    let any = false;
    this.items.forEach((e, i) => {
      if (e.life <= 0) return; any = true; e.life -= dt; e.v.y -= 11 * dt; e.p.addScaledVector(e.v, dt);
      const gy = altim(e, e.p.x, e.p.y, e.p.z, Math.abs(e.v.x) + Math.abs(e.v.y) + Math.abs(e.v.z)) + .015; if (e.p.y < gy && e.v.y < 0) {
        e.p.y = gy; e.hits++; if (this.sound && e.hits == 1) this.sound(e.p);
        if (e.v.y > -.8) { e.v.set(0, 0, 0); e.w.set(0, 0, 0); } else { e.v.y *= -.35; e.v.x *= .5; e.v.z *= .5; e.w.multiplyScalar(.5); }
      }
      e.r.x += e.w.x * dt; e.r.y += e.w.y * dt; e.r.z += e.w.z * dt;
      if (e.life <= 0) this.m.setMatrixAt(i, HIDE);
      else { O.position.copy(e.p); O.rotation.copy(e.r); O.scale.copy(e.s).multiplyScalar(Math.min(1, e.life * 4)); O.updateMatrix(); this.m.setMatrixAt(i, O.matrix); }
    });
    if (any) this.m.instanceMatrix.needsUpdate = true;
  }
}
/* 7.62x39 kovanı: dip tırnağı, konik gövde, omuz ve boyun (birim: metre) */
const caseG = new THREE.LatheGeometry([[0, 0], [.0056, 0], [.0056, .0012], [.0049, .0016], [.0049, .0026], [.0056, .003], [.0052, .030], [.0043, .0335], [.0043, .0385], [.0037, .0385], [.0036, .03], [0, .03]].map(([x, y]) => new THREE.Vector2(x, y - .019)), 12);
const shells = new Debris(caseG, new THREE.MeshStandardMaterial({ color: 0xc99a45, metalness: .95, roughness: .28, side: THREE.DoubleSide }), LOW ? 30 : 60, p => sfx.shell(p));
const chips = new Debris(new THREE.TetrahedronGeometry(1), new THREE.MeshStandardMaterial({ roughness: .9 }), 90);
/* patlamada saçılan doku parçaları; düştüğü yeri lekeler */
const gibG = new THREE.SphereGeometry(1, 9, 7); { const p = gibG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + .3 * Math.sin(x * 4 + 1) * Math.sin(z * 5) + .24 * Math.sin(y * 6 + x * 3); p.setXYZ(i, x * k, y * k * .5, z * k * 1.25); } gibG.computeVertexNormals(); }
const gibs = new Debris(gibG, new THREE.MeshStandardMaterial({ color: 0x4a0806, roughness: .5, envMapIntensity: .4 }), LOW ? 30 : 70, p => drops.add(p.clone().setY(G.floorY(p.x, p.z, p.y)), UP, rand(.12, .3)));
const SH = new THREE.Vector3(1.15, 1.15, 1.15);
/* 12 kalibre boş kovan: pirinç dip, ağzı açılmış kırmızı plastik gövde */
const hullG = new THREE.LatheGeometry([[0, 0], [.0109, 0], [.0109, .0014], [.0099, .0017], [.0100, .015], [.0098, .0152], [.0097, .064], [.0088, .0655], [.0085, .062], [.0084, .02], [0, .02]].map(([x, y]) => new THREE.Vector2(x, y - .032)), 18);
{ const p = hullG.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) c.set(p.getY(i) < -.0169 ? [.62, .4, .15] : [.42, .02, .014], i * 3); hullG.setAttribute('color', new THREE.BufferAttribute(c, 3)); }
const hulls = new Debris(hullG, new THREE.MeshStandardMaterial({ vertexColors: true, metalness: .25, roughness: .36, side: THREE.DoubleSide }), LOW ? 10 : 24, p => sfx.hull(p));
export const ejectHull = (pos, vel) => { hulls.add(pos, vel, SH, LOW ? 5 : 16); particle(pos, { color: 0xcfc8bd, size: .035, grow: .3, life: .4, a: .22, vx: vel.x * .25, vy: vel.y * .25, vz: vel.z * .25, drag: 4 }); };
export const ejectShell = (pos, vel) => { shells.add(pos, vel, SH, LOW ? 4 : 14); particle(pos, { color: 0xcfc8bd, size: .02, grow: .22, life: .28, a: .16, vx: vel.x * .25, vy: vel.y * .25, vz: vel.z * .25, drag: 4 }); };

/* ---------- mermi izi: namludan hedefe uçan parlak çizgi ---------- */
const TR = 24, tg = new THREE.BoxGeometry(1, 1, 1);
const tracers = Array.from({ length: TR }, () => {
  const o = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({ transparent: true, ...PARLA, depthWrite: false, fog: false }));
  o.visible = false; o.frustumCulled = false; scene.add(o); return { o, a: new THREE.Vector3(), d: new THREE.Vector3(), t: 0, len: 0 };
});
let ti = 0;
export function tracer(a, b, color, speed = 260, streak = 7, width = .02) {
  const t = tracers[ti]; ti = (ti + 1) % TR;
  t.a.copy(a); t.d.copy(b).sub(a); t.len = t.d.length(); t.d.normalize(); Object.assign(t, { t: 0, speed, streak, width, on: true });
  t.o.material.color.set(color); t.o.quaternion.setFromUnitVectors(Z, t.d); t.o.visible = false;
}
function updateTracers(dt) {
  for (const t of tracers) {
    if (!t.on) continue;
    const h = Math.min(t.len, t.t + t.speed * dt), s = Math.max(0, h - t.streak); t.t += t.speed * dt;
    if (t.t - t.streak > t.len) { t.on = false; t.o.visible = false; continue; }
    t.o.visible = true; t.o.position.copy(t.a).addScaledVector(t.d, (h + s) / 2); /* göze çok yakın geçen iz ışın gibi görünmesin */ const near = Math.min(1, t.o.position.distanceTo(camera.position) / 6); t.o.scale.set(t.width * near, t.width * near, Math.max(.05, h - s)); t.o.material.opacity = .85;
  }
}

/* ---------- mermi delikleri ve yer lekeleri ---------- */
class Decals {
  constructor(tex, n, order, roughness = 1) {
    const g = new THREE.PlaneGeometry(1, 1); this.grow = [];
    this.m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ map: tex, transparent: true, depthWrite: false, roughness, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), n);
    this.m.frustumCulled = false; this.m.renderOrder = order; this.m.receiveShadow = true; this.n = n; this.i = 0; this.clear(); scene.add(this.m);
  }
  /** @param along lekenin uzadığı yön  @param grow süre (sn): leke sıfırdan bu sürede yayılır */
  add(pos, normal, size, along = null, grow = 0) {
    O.quaternion.setFromUnitVectors(Z, normal); let r = rand(0, 6.28); if (along) { V.copy(along).applyQuaternion(Q.copy(O.quaternion).invert()); r = Math.atan2(-V.x, V.y); }
    O.position.copy(pos).addScaledVector(normal, .012 + this.i % 7 * .0006); O.quaternion.multiply(Q.setFromAxisAngle(Z, r)); O.scale.setScalar(size); O.updateMatrix();
    this.grow = this.grow.filter(e => e.i != this.i); if (grow) { this.grow.push({ i: this.i, m: O.matrix.clone(), t: 0, T: grow }); O.scale.setScalar(size * .15); O.updateMatrix(); }
    this.m.setMatrixAt(this.i, O.matrix); this.i = (this.i + 1) % this.n; this.m.instanceMatrix.needsUpdate = true;
  }
  update(dt) {
    if (!this.grow.length) return;
    for (const e of this.grow) { e.t = Math.min(e.T, e.t + dt); const k = .15 + .85 * (1 - (1 - e.t / e.T) ** 2.2); GM.copy(e.m).scale(n0.set(k, k, 1)); this.m.setMatrixAt(e.i, GM); } this.grow = this.grow.filter(e => e.t < e.T); this.m.instanceMatrix.needsUpdate = true;
  }
  clear() { this.grow.length = 0; for (let i = 0; i < this.n; i++) this.m.setMatrixAt(i, HIDE); this.m.instanceMatrix.needsUpdate = true; }
}
const GM = new THREE.Matrix4();
const holes = new Decals(canvasTex(64, (c, s) => {
  let g = c.createRadialGradient(s / 2, s / 2, 2, s / 2, s / 2, s / 2); g.addColorStop(0, 'rgba(8,6,4,1)'); g.addColorStop(.22, 'rgba(14,10,7,.95)'); g.addColorStop(.3, 'rgba(60,48,36,.6)'); g.addColorStop(1, 'rgba(40,32,24,0)');
  c.fillStyle = g; c.fillRect(0, 0, s, s); c.strokeStyle = 'rgba(15,10,8,.55)';
  for (let i = 0; i < 9; i++) { const a = Math.random() * 6.28, r = s * (.2 + Math.random() * .24); c.lineWidth = 1 + Math.random(); c.beginPath(); c.moveTo(s / 2 + Math.cos(a) * 6, s / 2 + Math.sin(a) * 6); c.lineTo(s / 2 + Math.cos(a + .2) * r, s / 2 + Math.sin(a + .2) * r); c.stroke(); }
}), 70, 2);
/* kumda çukur: koyu dip, güneş alan savrulmuş kenar */
const craters = new Decals(canvasTex(128, (c, s) => {
  const h = s / 2; let g = c.createRadialGradient(h, h, 0, h, h, h); g.addColorStop(0, 'rgba(46,34,20,.9)'); g.addColorStop(.2, 'rgba(66,50,30,.75)'); g.addColorStop(.34, 'rgba(120,96,62,.3)'); g.addColorStop(.46, 'rgba(236,212,164,.5)'); g.addColorStop(.7, 'rgba(214,188,140,.16)'); g.addColorStop(1, 'rgba(214,188,140,0)'); c.fillStyle = g; c.fillRect(0, 0, s, s);
  for (let i = 0; i < 90; i++) { const a = Math.random() * 6.28, d = s * (.16 + Math.random() ** 1.5 * .32), r = Math.random() * 1.7 + .4; c.fillStyle = Math.random() < .5 ? 'rgba(80,60,36,.5)' : 'rgba(240,220,178,.5)'; c.beginPath(); c.arc(h + Math.cos(a) * d, h + Math.sin(a) * d, r, 0, 7); c.fill(); }
}), 60, 2);
/* tahtada kıymık: lif boyunca yarılmış açık renk odun */
const splinters = new Decals(canvasTex(128, (c, s) => {
  const h = s / 2; for (let i = 0; i < 26; i++) { const x = h + (Math.random() - .5) * s * .26, l = s * (.1 + Math.random() * .34), w = 1 + Math.random() * 3.4; c.fillStyle = Math.random() < .6 ? 'rgba(222,184,128,.85)' : 'rgba(58,36,18,.8)'; c.beginPath(); c.moveTo(x, h - l * Math.random()); c.lineTo(x + w, h); c.lineTo(x, h + l * Math.random()); c.lineTo(x - w, h); c.fill(); }
  const g = c.createRadialGradient(h, h, 0, h, h, s * .15); g.addColorStop(0, 'rgba(8,5,3,1)'); g.addColorStop(.6, 'rgba(20,12,7,.95)'); g.addColorStop(1, 'rgba(40,24,12,0)'); c.fillStyle = g; c.fillRect(0, 0, s, s);
}), 50, 2);
const BLOOD = 'rgba(104,12,2,.95)', drop = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
/* kan birikintisi: girintili çıkıntılı tek leke ve çevresinde damlalar */
const stains = new Decals(canvasTex(256, (c, s) => {
  const h = s / 2; c.fillStyle = BLOOD; c.beginPath(); const ph = [1, 2, 3, 4].map(() => Math.random() * 6.28); for (let i = 0; i <= 90; i++) { const a = i / 90 * 6.2832, r = s * (.27 + .045 * Math.sin(a * 2 + ph[0]) + .035 * Math.sin(a * 3 + ph[1]) + .022 * Math.sin(a * 7 + ph[2]) + .012 * Math.sin(a * 13 + ph[3])); c[i ? 'lineTo' : 'moveTo'](h + Math.cos(a) * r, h + Math.sin(a) * r); } c.fill();
  for (let i = 0; i < 70; i++) { const a = Math.random() * 6.28, d = s * (.26 + Math.random() ** 2 * .22); drop(c, h + Math.cos(a) * d, h + Math.sin(a) * d, 1 + (1 - d / h) * 9 * Math.random()); }
}), LOW ? 26 : 44, 1, .42);
/* sıçrama: +y yönünde açılan uzun damlalar */
const splats = new Decals(canvasTex(256, (c, s) => {
  c.fillStyle = BLOOD; for (let i = 0; i < 150; i++) {
    const t = Math.random() ** 1.25, a = (Math.random() - .5) * 1.5 * (.35 + .65 * Math.random()), y = s * (.12 + t * .84), x = s / 2 + Math.sin(a) * t * s * .52, r = (1 - t * .8) * 5.5 * Math.random() + .7, l = r * (1.4 + t * 5 * Math.random());
    c.save(); c.translate(x, s - y); c.rotate(a * .8); c.beginPath(); c.ellipse(0, 0, r, l, 0, 0, 7); c.fill(); c.restore();
  } for (let i = 0; i < 16; i++) drop(c, s / 2 + (Math.random() - .5) * 34, s * (.84 + (Math.random() - .5) * .16), 4 + Math.random() * 11);
}), LOW ? 50 : 110, 1, .5);
/* yere düşen tek damla: düzensiz kenar, hareket yönünde uzayan birkaç küçük damla */
const drops = new Decals(canvasTex(64, (c, s) => {
  const h = s / 2; c.fillStyle = BLOOD; c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832, r = s * (.25 + .035 * Math.sin(a * 2 + 1) + .022 * Math.sin(a * 3 + 2) + .012 * Math.sin(a * 11)); c[i ? 'lineTo' : 'moveTo'](h + Math.cos(a) * r, h * 1.15 + Math.sin(a) * r * 1.25); } c.fill();
  for (let i = 0; i < 12; i++) { const a = -1.57 + (Math.random() - .5) * 2.2, d = s * (.27 + Math.random() * .2); drop(c, h + Math.cos(a) * d, h * 1.1 + Math.sin(a) * d, .7 + Math.random() * 2); }
}), LOW ? 110 : 280, 1, .5);

const scorch = new Decals(canvasTex(128, (c, s) => {
  for (let i = 0; i < 60; i++) { const a = Math.random() * 6.28, d = Math.random() ** 1.3 * s * .3, r = s * (.06 + Math.random() * .16) * (1 - d / s), x = s / 2 + Math.cos(a) * d, y = s / 2 + Math.sin(a) * d, g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, 'rgba(12,9,7,.34)'); g.addColorStop(1, 'rgba(12,9,7,0)'); c.fillStyle = g; c.fillRect(0, 0, s, s); }
}), 16, 1);

/* ---------- hazır efektler ---------- */
for (const d of [stains, splats, drops]) d.m.material.envMapIntensity = .3; // gökyüzü yansıması kanı mora çevirmesin
const UP = new THREE.Vector3(0, 1, 0), n0 = new THREE.Vector3();
const SURF = {
  sand: { dust: 0xb0915c, chip: 0x9a7d4c, n: 9, up: 4.6, hole: .3, d: craters },
  wood: { dust: 0xb08a5a, chip: 0xc79a5e, n: 5, up: 2.4, hole: .17, d: splinters },
  rock: { dust: 0xb5b1a8, chip: 0x8b877e, n: 7, up: 3, hole: .13, spark: 7, d: holes },
  metal: { dust: 0x8a8a88, chip: 0x5c5f63, n: 2, up: 2, hole: .08, spark: 16, d: holes },
};
/** Merminin zemine, tahtaya ya da kayaya çarpması */
export function impact(point, normal, surf) {
  const s = SURF[surf] || SURF.sand, sand = s == SURF.sand;
  spray(point, normal, s.n, .4, s.up, { color: s.dust, size: .13, grow: 1.0, life: .8, a: .55, drag: 4.5, g: sand ? 3 : .6 });
  if (sand) { spray(point, normal, 16, .28, 6.2, { color: s.chip, size: .022, life: .8, a: .95, kind: 1, g: 11, floor: true }); spray(point, normal, 3, .12, 3.4, { color: s.dust, size: .16, grow: .5, life: 1.3, a: .3, drag: 2.4 }); } // fışkıran kum sütunu ve havada kalan toz
  else spray(point, normal, 2, .3, .7, { color: s.dust, size: .12, grow: .5, life: 1.4, a: .22, drag: 2 });
  if (s.spark) { spray(point, normal, s.spark, .8, 9, { color: 0xffc978, hdr: 2.6, size: .026, life: .3, kind: 2, g: 9 }); particle(point, { color: 0xffd9a0, hdr: 2.5, size: .22, life: .05, a: .8, kind: 2 }); }
  for (let i = 0; i < (surf == 'wood' ? 7 : 4); i++) { V.set(rand(-1, 1), rand(-1, 1), rand(-1, 1)).multiplyScalar(.7).add(normal).multiplyScalar(rand(1.5, 3.9)); const k = rand(.01, .032); chips.add(point, V, surf == 'wood' ? n0.set(k * .35, k * 2.4, k * .35) : n0.setScalar(k), rand(.8, 1.8), s.chip); }
  s.d.add(point, normal, s.hole * rand(.8, 1.2), surf == 'wood' ? UP : null);
}
/** Düşmana isabet: ateş edene doğru fışkıran sis, arkadan çıkan kan bulutu ve düştüğü yeri lekeleyen damlalar. Uzaktaki isabet de seçilsin diye uzaklıkla büyür */
export function blood(point, dir, head) {
  n0.copy(dir).negate(); const far = Math.min(2.4, Math.max(1, point.distanceTo(camera.position) / 8)), k = head ? 1.35 : 1, n = v => Math.round(v * (LOW ? .6 : 1));
  spray(point, n0, n(head ? 9 : 7), .7, 1.9, { color: 0x8c0d0f, size: .1 * far * k, grow: 1.1 * far, life: .34, a: .72, drag: 6 });
  spray(point, dir, n(head ? 12 : 8), .4, 3.4 * k, { color: 0x740a0c, size: .15 * far * k, grow: 1.7 * far, life: .5, a: .66, drag: 4.5 });
  spray(point, dir, n(head ? 26 : 16), .5, 5.2 * k, { color: 0x6a0608, size: .03 * far, life: 1.3, a: .98, kind: 1, g: 11, floor: true });
  n0.y += .35; spray(point, n0, n(7), .8, 2.4, { color: 0x6a0608, size: .034 * far, life: 1.4, a: .98, kind: 1, g: 11, floor: true, stain: .19 });
  spray(point, dir, n(head ? 12 : 7), .45, 4.2, { color: 0x6a0608, size: .034 * far, life: 1.4, a: .98, kind: 1, g: 11, floor: true, stain: .24 });
}
/** Pompalı isabeti: kan bulutu, uzun damla yağmuru ve et parçaları. @param k yakınlık 0..1 */
export function shotBlood(point, dir, k) {
  const n = v => Math.round(v * k * (LOW ? .5 : 1)); n0.copy(dir).negate();
  spray(point, dir, n(16), .55, 5.5, { color: 0x780a0c, size: .22, grow: 2.3, life: .62, a: .5, drag: 4 }); spray(point, n0, n(8), .8, 2.4, { color: 0x8c0d0f, size: .16, grow: 1.5, life: .4, a: .68, drag: 5.5 });
  spray(point, dir, n(34), .6, 8, { color: 0x6a0608, size: .042, life: 1.5, a: .98, kind: 1, g: 11, floor: true, stain: .26 }); n0.y += .5; spray(point, n0, n(16), .9, 3.4, { color: 0x6a0608, size: .038, life: 1.5, a: .98, kind: 1, g: 11, floor: true, stain: .22 });
  for (let i = 0; i < n(7); i++) { V.set(rand(-.6, .6), rand(-.1, .9), rand(-.6, .6)).add(dir).multiplyScalar(rand(2.5, 6)); const r = rand(.012, .03); gibs.add(point, V, n0.set(r, r * rand(.6, 1.4), r * rand(.8, 1.8)), rand(4, 7)); }
}
/** Vurulan düşmanın arkasında, merminin yönünde yere serpilen kan */
export function groundBlood(x, z, dir, size) {
  const l = Math.hypot(dir.x, dir.z) || 1, dx = dir.x / l, dz = dir.z / l, d = .15 + size * .45; splats.add(n0.set(x + dx * d, G.floorY(x + dx * d, z + dz * d), z + dz * d), UP, size, new THREE.Vector3(dx, 0, dz), .3);
}
/** Yaralının ardında bıraktığı damla */
export const drip = (x, z, s = .16) => drops.add(V.set(x, G.floorY(x, z), z), UP, s);
/** Kopan yerden fışkıran kan @param k şiddet 0..1 */
export function gush(pos, dir, k) {
  spray(pos, dir, LOW ? 1 : 2, .3, 3.2 * k + .6, { color: 0x740708, size: .04, life: 1.3, a: .98, kind: 1, g: 10, floor: true, stain: .16 }); if (Math.random() < .5) spray(pos, dir, 1, .4, 1.6 * k, { color: 0x7a0a0c, size: .09, grow: .7, life: .35, a: .5, drag: 4 });
}
/** Patlamada parçalanma: kan bulutu ve çevreye saçılan parçalar */
export function gore(pos, dir, k) {
  const n = v => Math.round(v * k * (LOW ? .5 : 1));
  spray(pos, dir, n(16), .9, 5, { color: 0x7a0a0c, size: .3, grow: 2.4, life: .6, a: .7, drag: 4 }); spray(pos, dir, n(26), 1, 7, { color: 0x6a0608, size: .045, life: 1.5, a: .98, kind: 1, g: 11, floor: true, stain: .22 });
  for (let i = 0; i < n(12); i++) { V.set(rand(-1, 1), rand(.1, 1.2), rand(-1, 1)).add(dir).multiplyScalar(rand(2, 5.5)); const r = rand(.014, .038); gibs.add(pos, V, n0.set(r, r * rand(.6, 1.4), r * rand(.8, 1.8)), rand(4, 7)); }
}
/** Miğfer ya da zırhtan seken mermi */
export function armorSpark(point, dir) {
  n0.copy(dir).negate(); spray(point, n0, 14, .9, 8.5, { color: 0xffc070, hdr: 3, size: .024, life: .26, kind: 2, g: 9 }); particle(point, { color: 0xffe0b0, hdr: 3, size: .3, life: .05, a: .85, kind: 2 }); spray(point, n0, 3, .6, 1.2, { color: 0x9a978f, size: .08, grow: .7, life: .4, a: .35, drag: 4 });
}
/** Cesedin altında yayılan kan */
export const pool = (x, z, size) => stains.add(V.set(x, G.floorY(x, z), z), UP, size, null, 5);
/** Merminin arkadaki yüzeye taşıdığı kan */
export const splat = (point, normal, dir, size) => splats.add(point, normal, size, new THREE.Vector3().copy(dir));
export const dustRing = (x, z, n = 10, s = 1) => { for (let i = 0; i < n; i++) { const a = i / n * 6.28 + rand(-.2, .2); particle(V.set(x + Math.cos(a) * .3 * s, G.floorY(x, z) + .1, z + Math.sin(a) * .3 * s), { color: 0xd8c08a, vx: Math.cos(a) * rand(.8, 1.8) * s, vy: rand(.3, .9), vz: Math.sin(a) * rand(.8, 1.8) * s, size: .22 * s, grow: .7, life: rand(.5, .9), a: .45, drag: 3 }); } };
/* patlama ışığı hep sahnede durur: ışık sayısı değişirse bütün shader'lar yeniden derlenir. Telefonda hiç yok. */
const boomL = LOW ? null : new THREE.PointLight(0xff8a3a, 0, 30, 1.7); if (boomL) scene.add(boomL);
export function boom(pos) {
  const k = LOW ? .55 : 1, n = v => Math.round(v * k);
  spray(pos, UP, n(20), .75, 2.6, { color: 0x6a625a, size: 1.3, grow: 1.6, life: 2.4, a: .34, drag: 1.1, g: -.5 });
  spray(pos, UP, n(12), 1.1, 8, { color: 0x9a7d4c, size: .5, grow: 2, life: .9, a: .6, drag: 3, g: 6 });
  spray(pos, UP, n(24), 1, 6.5, { color: 0xff6a18, hdr: 5, size: .95, grow: 3.6, life: .42, a: .8, drag: 5 });
  spray(pos, UP, n(8), .9, 3, { color: 0xffc060, hdr: 8, size: .9, grow: 4, life: .2, a: .9, drag: 5 });
  spray(pos, UP, n(46), 1.3, 17, { color: 0xffa040, hdr: 4, size: .07, life: .8, kind: 2, g: 11, drag: .7 });
  particle(pos, { color: 0xffd9a0, hdr: 3, size: 6, life: .1, a: .9, kind: 2 });
  spray(pos, UP, n(18), 1.1, 3.6, { color: 0xff7a28, hdr: 3, size: .03, life: 3.2, kind: 2, g: -.35, drag: .9 }); // havada süzülüp sönen közler
  dustRing(pos.x, pos.z, n(26), 3.6);
  for (let i = 0; i < n(22); i++) { V.set(rand(-1, 1), rand(.3, 1.5), rand(-1, 1)).multiplyScalar(rand(4, 11)); chips.add(pos, V, n0.setScalar(rand(.03, .09)), rand(1.2, 2.4), Math.random() < .5 ? 0x8c1f18 : 0x2a2624); }
  const gy = G.floorY(pos.x, pos.z, pos.y); if (pos.y < gy + 1.2) scorch.add(V.set(pos.x, gy, pos.z), UP, rand(3.6, 4.6)); if (boomL) { boomL.position.copy(pos).y += .9; boomL.intensity = 420; }
}
export const puff = (pos, calm) => particle(pos, { color: 0x3a3430, size: calm ? .25 : .32, grow: .9, life: calm ? 1.3 : .9, a: .4, vy: calm ? 1 : .3, drag: 1 });
/** Jetpack alevi ve dumanı: iki çıkış, aşağı doğru */
export function jetFx(x, y, z, yaw, power) {
  for (const s of [-1, 1]) {
    n0.set(x + Math.cos(yaw) * .22 * s + Math.sin(yaw) * .1, y, z - Math.sin(yaw) * .22 * s + Math.cos(yaw) * .1);
    particle(n0, { color: 0xff8a30, hdr: 3.5 * power, size: .2 * power, grow: -.4, life: .13, a: .9, kind: 2, vy: -7, vx: rand(-.5, .5), vz: rand(-.5, .5) });
    if (Math.random() < .6 * power) particle(n0, { color: 0xc9c2b8, size: .22, grow: 1.3, life: rand(.5, .9), a: .28 * power, vy: -5, vx: rand(-.7, .7), vz: rand(-.7, .7), drag: 2.5 });
  }
}
/** Namlu dumanı ve kıvılcımı */
export function muzzleFx(pos, dir, big = 1) {
  spray(pos, dir, 3, .18, 2.6 * big, { color: 0xcfc8bd, size: .06 * big, grow: .55, life: .4, a: .16, drag: 5 });
  spray(pos, dir, 4, .35, 9, { color: 0xffb45a, size: .018 * big, life: .09, kind: 2 });
}
/** Pompalının ağız alevi: ileri fışkıran ateş topu, kıvılcım ve kalın duman */
export function blastFx(pos, dir, k = 1) {
  spray(pos, dir, 7, .16, 7, { color: 0xff7a20, hdr: 4, size: .11 * k, grow: 2.2 * k, life: .075, a: .75, drag: 6 }); spray(pos, dir, 3, .1, 4, { color: 0xffd080, hdr: 7, size: .09 * k, grow: 1.6 * k, life: .05, a: .9, drag: 5 });
  spray(pos, dir, LOW ? 8 : 18, .3, 15, { color: 0xffa040, hdr: 3, size: .014, life: .22, kind: 2, g: 5, drag: 3 }); spray(pos, dir, LOW ? 4 : 8, .22, 4.6, { color: 0xbdb6ab, size: .1 * k, grow: .75, life: .95, a: .17 * k, drag: 4 });
}
export const muzzleGlow = (pos, s = .5) => particle(pos, { color: 0xffb04a, size: s, life: .05, a: .9, kind: 2 });

export function resetEffects() { parts.forEach(p => p.life = 0); for (const d of [holes, craters, splinters, stains, splats, drops, scorch]) d.clear(); if (boomL) boomL.intensity = 0; [shells, hulls, chips, gibs].forEach(d => d.items.forEach(e => { if (e.life > 0) e.life = 1e-4; })); tracers.forEach(t => { t.on = false; t.o.visible = false; }); }
export function updateEffects(dt, height) {
  if (boomL) boomL.intensity = boomL.intensity > .5 ? boomL.intensity * Math.exp(-dt * 8) : 0;
  pMat.uniforms.h.value = height / 2; updateParticles(dt); shells.update(dt); hulls.update(dt); chips.update(dt); updateTracers(dt); stains.update(dt); splats.update(dt); gibs.update(dt);
  G.fx = G.fx.filter(f => { f.life -= dt; f.update(f, dt); if (f.life <= 0) { f.o.removeFromParent(); return false; } return true; });
}
/** Kendi güncellemesi olan tek nesneler (düşen şarjör, düşen silah) */
export function addFx(o, life, update) { scene.add(o); G.fx.push({ o, life, max: life, update }); }
