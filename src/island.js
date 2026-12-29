/* Adalar: bölüm ayarları, arazi, bitkiler, kayalar, yapılar */
import * as THREE from 'three';
import { MAXTEX, rand, clamp } from './utils.js';
import { G, R } from './state.js';
import { scene, camera, look, setMood, shadowDirty, LOW } from './scene.js';
import { seen, spheres, view } from './gorus.js';
import { STAT } from './golge.js';
import { prime } from './bvh.js';
import { SEA_Y, setSea } from './sea.js';
import { tex, part, models, gokyuzu } from './assets.js';
import { buildTubes, nearTube } from './tubes.js';
import { setLit } from './effects.js';
import { foliageKit } from './foliage.js';
import { UFAK, aynaKopya } from './yansima.js';
import { simple, faded, ahead, basamaklar, kac, yaricap } from './lod.js';
import { lite, near, ORDER, GRASS, GRASS_AT, TREE } from './uzakmal.js';

/* az/el: güneşin yönü ve yüksekliği (derece) · skySun: gökyüzü fotoğrafında güneşin yatay yeri · haze: ufuk ve sis rengi (doğrusal)
   hemiC: gölgelere dolan gök ışığının rengi · lift/gain/sat/con/vig: renk düzeni · dust: havadaki toz ve dumanın aldığı ışık · cloud: bulut gölgesinin koyuluğu · rays: güneş huzmesi · veg: bitki örtüsü · sand/soil: zemin renkleri */
export const LEVELS = [
  { name: 'Mercan Sahili', az: 27, el: 46, skySun: .595, skyGain: 2.5, skyTint: [.92, 1.02, 1.08], haze: [.62, .78, .92], sun: 0xfff0d6, disc: 1, int: 3.7, hemi: 1.05, env: 1.15, bounce: 1.1, sand: 0xe9d3a6, soil: 0x5a6340, ground: 'cim', veg: .42, seaA: 0x27b5ad, seaB: 0x0b4a72, spark: 1, waves: 1,
    palms: 46, trees: 12, herbs: 46, shrubs: 18, shrubC: [.95, 1, .72], coast: 5, rocks: 12, huts: 2, grass: 2300, tuft: [.70, .80, .29], ferns: 70, rockC: 0xd8cbb8, fog: [90, 640], hemiC: [.55, .74, 1], exp: 1.02, lift: [0, .004, .012], gain: [1.03, 1, .97], sat: 1.1, con: 1.09, vig: .28, bloom: .13, dust: [1, 1, 1], cloud: .5, rays: .5, far: 0x4d7048 },
  { name: 'Yeşil Cehennem', az: 135, el: 44, skySun: .5815, skyGain: .62, skyTint: [.95, 1.02, .98], haze: [.44, .52, .47], sun: 0xf0ffd9, disc: 0, int: 3.1, hemi: .8, env: 1.5, bounce: .8, sand: 0xa09676, soil: 0x4a4430, ground: 'orman', veg: 1, seaA: 0x3b8f7a, seaB: 0x11433f, spark: .35, waves: .7,
    palms: 88, trees: 34, herbs: 130, shrubs: 26, shrubC: [.6, .8, .5], coast: 5, rocks: 24, huts: 4, grass: 4300, tuft: [.52, .64, .24], ferns: 420, rockC: 0x9aa088, fog: [14, 170], hemiC: [.62, .74, .72], exp: 1.42, lift: [0, .012, .008], gain: [1, 1.01, .97], sat: 1.05, con: 1.10, vig: .4, bloom: .16, dust: [.6, .66, .56], cloud: .25, rays: .32, far: 0x3c5a48 },
  { name: 'Kızıl Gün Batımı', az: -146, el: 13, skySun: .6047, skyGain: .72, skyTint: [1.05, .95, .84], haze: [.53, .36, .235], sun: 0xffc284, disc: 0, int: 6.6, hemi: .75, env: 1.0, bounce: .6, sand: 0xc2ad88, soil: 0x6d5c40, ground: 'cim', veg: .3, seaA: 0x5d6d74, seaB: 0x23304a, spark: 1.2, waves: 1.25,
    palms: 36, trees: 0, herbs: 0, shrubs: 70, shrubC: [1.25, .95, .62], coast: 9, rocks: 36, huts: 5, grass: 1700, tuft: [.92, .70, .42], ferns: 0, rockC: 0xc9b8ac, fog: [60, 520], hemiC: [.50, .52, .74], exp: 1.32, lift: [.012, .002, .02], gain: [1.01, 1, 1], sat: 1.0, con: 1.13, vig: .4, bloom: .2, dust: [.9, .66, .46], cloud: .35, rays: .75, far: 0x5a3b3a },
];

/* ---------- arazi ---------- */
let seed = 1; const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7 + seed * 74.7) * 43758.5453; return s - Math.floor(s); };
function noise(x, y) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; }
const fbm = (x, y) => noise(x, y) * .55 + noise(x * 2.1 + 5, y * 2.1) * .3 + noise(x * 4.3, y * 4.3 + 9) * .15;
const shore = a => R + .2 + 4.6 * noise(Math.cos(a) * 2.2 + 7, Math.sin(a) * 2.2 + 3); // kıyı eğiminin başladığı yarıçap: girintili çıkıntılı
/** zemin yüksekliği; yürünen alan (r<R) düz kabul edilir */
export function height(x, z) {
  const d = Math.hypot(x, z), b = (fbm(x * .35, z * .35) - .5) * .05; if (d < R) return b;
  const q = d - shore(Math.atan2(z, x)); return q < 0 ? b * (1 + q / 8 * 0) : Math.max(-11, b - q * .125 - q * q * .006);
}
let vegAmt = .5;
const vegAt = (x, z) => { const d = Math.hypot(x, z); return clamp((fbm(x * .09 + 3, z * .09) - .62 + vegAmt * .42 - Math.max(0, d - R + 9) * .06) * 4.5, 0, 1); };

/* ---------- gökyüzü açıklığı: nesnelerin dibinde ve ağaç altlarında ortam ışığını kısan üstten görünüm haritası ---------- */
const OS = LOW ? 512 : 1024, OW = 104, oc = document.createElement('canvas'); oc.width = oc.height = OS; const ox = oc.getContext('2d'), occT = new THREE.CanvasTexture(oc); occT.flipY = false; occT.colorSpace = THREE.NoColorSpace;
function shade(x, z, r, k) { const u = (x / OW + .5) * OS, v = (z / OW + .5) * OS, q = r / OW * OS, g = ox.createRadialGradient(u, v, 0, u, v, q); g.addColorStop(0, `rgba(0,0,0,${k})`); g.addColorStop(.45, `rgba(0,0,0,${k * .62})`); g.addColorStop(.75, `rgba(0,0,0,${k * .2})`); g.addColorStop(1, 'rgba(0,0,0,0)'); ox.fillStyle = g; ox.fillRect(u - q, v - q, q * 2, q * 2); }
function shadeAll() {
  ox.fillStyle = '#fff'; ox.fillRect(0, 0, OS, OS); const K = foliageKit(), m = new THREE.Matrix4(), each = (g, r, k) => { for (const e of bag.get(g.uuid)?.list || []) { const a = e.m.elements, s = Math.hypot(a[0], a[1], a[2]); shade(a[12], a[14], r * s, k); } };
  for (const c of G.colliders) { shade(c.x, c.z, c.r * 1.45 + .35, c.r > 2 ? .8 : .72); if (c.tall) shade(c.x, c.z, 3.4, .30); }
  for (const g of K.grassG) each(g, .75, .30); for (const g of K.ferns) each(g, .55, .4); for (const [l, r, k] of [[K.trees, 1.5, .42], [K.herbs, .75, .5], [K.shrubs, .9, .32]]) for (const p of l) each(p[0].g, r, k);
  occT.needsUpdate = true;
}
const gU = { occ: { value: occT }, grass: { value: null }, grassN: { value: null }, ayT: { value: null }, sandT: { value: new THREE.Color() }, soilT: { value: new THREE.Color() }, seaY: { value: SEA_Y } };
let gMat;
function groundMat() {
  if (gMat) return gMat; gMat = new THREE.MeshStandardMaterial({ map: tex.kum_renk, normalMap: tex.kum_normal, roughness: 1 });
  gMat.onBeforeCompile = s => {
    Object.assign(s.uniforms, gU); s.vertexShader = 'attribute float aVeg;varying float vVeg;varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvVeg=aVeg;vW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = `uniform sampler2D grass,grassN,occ${LOW ? '' : ',ayT'};uniform vec3 sandT,soilT;uniform float seaY;varying float vVeg;varying vec3 vW;float gVeg,gWet;${LOW ? '' : 'vec2 ayK=vec2(0.),ayI=vec2(0.);'}
     vec2 rot(vec2 p){return mat2(.8,-.6,.6,.8)*p;}\n` + s.fragmentShader
      .replace('#include <map_fragment>', `vec2 p=vW.xz;float dd=length(vViewPosition),fr=smoothstep(6.,38.,dd);
       vec3 a1=texture2D(map,p*.31).rgb,a2=texture2D(map,rot(p)*.083+.3).rgb,ma=texture2D(map,p*.021).rgb;
       vec3 sc=mix(a1,a2,.35+.45*fr);sc*=(.72+.75*ma.g);float sl=dot(sc,vec3(.333));
       vec3 b1=texture2D(grass,p*.27).rgb,b2=texture2D(grass,rot(p)*.071).rgb;vec3 gc=mix(b1,b2,.3+.5*fr)*(.7+.8*ma.r);
       gVeg=smoothstep(.22,.78,vVeg+(b1.g-a1.g)*1.1+(ma.g-.35)*.8);
       vec3 col=mix(sc/.40*sandT,gc/.235*soilT,gVeg);
       ${LOW ? '' : `{float yk=1.-smoothstep(5.,16.,dd);if(yk>0.){vec2 q=mat2(.6,-.8,.8,.6)*p,qa=q*1.02,qb=q*.89;vec3 L3=vec3(.333);float a=dot(texture2D(map,qa).rgb,L3)/max(dot(textureLod(map,qa,5.5).rgb,L3),.02),b=dot(texture2D(grass,qb).rgb,L3)/max(dot(textureLod(grass,qb,5.5).rgb,L3),.02);col*=mix(1.,clamp(mix(a,b,gVeg),.45,1.8),yk*.7);
        vec2 na=texture2D(normalMap,qa).xy*2.-1.,nb=texture2D(grassN,qb).xy*2.-1.;ayK=mix(na,nb,gVeg)*mat2(.6,-.8,.8,.6)*yk*.7;}
        vec2 q=p*2.9,qx=dFdx(q),qy=dFdy(q);yk=1.-smoothstep(1.6,6.5,dd);if(yk>.004){vec3 z=(textureGrad(ayT,q,qx,qy).xyz-.5)*yk;ayI=z.xy;col*=1.+z.z*.75;}}`}
       gWet=1.-smoothstep(seaY+.03,seaY+.30+ma.g*.12,vW.y); // ıslak kum
       col*=mix(vec3(1.),vec3(.50,.46,.42),gWet);col*=mix(1.,.6,gWet*smoothstep(seaY,seaY-2.,vW.y));
       diffuseColor.rgb*=col;`)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
{float o=texture2D(occ,vW.xz/${OW.toFixed(1)}+.5).r;reflectedLight.indirectDiffuse*=mix(o*o,1.,.06);reflectedLight.indirectSpecular*=o;reflectedLight.directDiffuse*=mix(1.,o,.35);}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.96,1.,gVeg),.24,gWet);')
      .replace('#include <normal_fragment_maps>', `{vec3 t1=texture2D(normalMap,p*.31).xyz*2.-1.,t2=texture2D(normalMap,rot(p)*.083+.3).xyz*2.-1.;t2.xy=t2.xy*mat2(.8,-.6,.6,.8);vec3 t3=texture2D(grassN,p*.27).xyz*2.-1.;
       vec2 t=mix(t1.xy*(1.-fr*.7)+t2.xy*.8,t3.xy*1.5*(1.-fr*.6),gVeg)*mix(1.05,.12,gWet);${LOW ? '' : 't+=(ayK+ayI)*(1.-gWet*.9);'}
       /* rüzgârın kumda bıraktığı kırışıklar */
       float rp=sin((p.x*.8+p.y*.55+t2.x*.5+sin(p.y*.7)*.35)*15.);t+=vec2(.8,.55)*rp*.13*(1.-gVeg)*(1.-gWet)*(1.-fr);
       vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz+vec3(t.x,0.,-t.y)*.85);normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`);
  }; return gMat;
}
function ground() {
  const A = LOW ? 128 : 180, rs = [0]; for (let r = 1.2; r < R - 1; r += 1.5) rs.push(r); for (let r = R - 1; r < R + 26; r += .8) rs.push(r); for (let r = R + 27; r < HM; r += 6) rs.push(r);
  const p = [], v = [], ix = [], uv = []; rs.forEach((r, j) => { for (let i = 0; i <= A; i++) { const a = i / A * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r; p.push(x, height(x, z), z); uv.push(x, z); v.push(vegAt(x, z)); if (j && i) { const c = j * (A + 1) + i, d = c - A - 1; ix.push(d - 1, d, c - 1, d, c, c - 1); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aVeg', new THREE.Float32BufferAttribute(v, 1)); g.setIndex(ix); g.computeVertexNormals();
  const m = new THREE.Mesh(g, groundMat()); m.receiveShadow = true; m.renderOrder = ORDER.land; G.world.add(m);
  /* mermi çarpması için basit zemin */
  const q = new THREE.RingGeometry(.01, R + 24, 48, 16).rotateX(-Math.PI / 2), P = q.attributes.position; for (let i = 0; i < P.count; i++) P.setY(i, Math.hypot(P.getX(i), P.getZ(i)) < R ? 0 : height(P.getX(i), P.getZ(i))); solid(q, new THREE.Matrix4(), 'sand');
}
const HM = 120;

/* ---------- yerleştirme ---------- */
/** görünmez çarpışma ağı: mermiler ve görüş çizgisi bunlara bakar */
function solid(geo, matrix, surf, crown = null) { const o = new THREE.Mesh(geo); o.matrixAutoUpdate = false; o.matrix.copy(matrix); o.matrixWorld.copy(matrix); o.userData.surf = surf; o.userData.crown = crown; G.solids.push(o); return o; }
const bag = new Map(); // geometri -> örnek listesi
const inst = (geo, mat, matrix, color, o = {}) => { const k = geo.uuid; if (!bag.has(k)) bag.set(k, { geo, mat, o, list: [] }); const l = bag.get(k).list; l.push({ m: matrix.clone(), c: color, crown: o.crown }); };
const tiers = [];
/** Aynı nesnenin adadaki bütün örnekleri. Yalnızca kadraja girenler çizilir. Ayrıntılı bitkiler yakında tam ağdır, uzaklaştıkça noktasal geçişle seyrelen kopyaya döner; birden değişmez */
class Tier {
  constructor(geo, mat, list, o) {
    const T = geo.index.count / 3, n = list.length, H = this.bas = o.crown || basamaklar(geo).length < 2 ? null : basamaklar(geo), many = !LOW && !H && !o.crown && T * 3 > 2000, I = k => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * k), k); a.setUsage(THREE.DynamicDrawUsage); return a; }; geo.boundingSphere ?? geo.computeBoundingSphere(); this.list = list; this.crown = !!o.crown; const R = geo.boundingSphere.radius * 1.6; if (many) faded(mat); this.R = H ? yaricap(geo) : 0;
    for (const e of list) { const a = e.m = Float32Array.from(e.m.elements); e.k = Math.hypot(a[0], a[1], a[2]); e.c ??= new THREE.Color(1, 1, 1); } this.B = spheres([geo], list.map(e => e.m));
    const D = MAXTEX < 4096 ? .7 : 1; const grass = many && foliageKit().grass == mat; this.sw = grass ? GRASS_AT.map(d => d * D) : many ? [Math.max(T > 5000 ? 8 : 5.5, R * 3) * D, Math.max(T > 5000 ? 18 : 13, R * 7.5) * D] : []; this.at = new Uint16Array(n); this.ord = Uint16Array.from(list, (e, i) => i); this.dst = new Float32Array(n);
    this.V = (H ? H.map((q, i) => i) : grass ? GRASS : many ? T > 5000 ? [1, .22, .05] : [1, .32, .07] : [1]).map((f, i) => {
      const s = H ? geo : f < 1 ? simple(geo, f) : geo, g = new THREE.BufferGeometry(); g.index = H && i ? new THREE.BufferAttribute(H[i].g.index.array, 1) : s.index; g.boundingSphere = s.boundingSphere; for (const k in s.attributes) g.attributes[k] = s.attributes[k]; if (many) g.setAttribute('aF', I(1)); if (g.attributes.aSway) g.setAttribute('aHit', I(1));
      const plant = g.attributes.aSway, m = new THREE.InstancedMesh(g, plant ? i ? lite(mat) : near(mat) : mat, 0); if (plant) { m.renderOrder = ORDER.leaf(i); if (o.cast === false) m.layers.set(UFAK); } m.instanceMatrix = I(16); m.instanceColor = I(3); m.receiveShadow = true; m.frustumCulled = false; G.world.add(m); return m;
    });
    if (!LOW && o.cast !== false) for (const c of aynaKopya(this.V, 2)) G.world.add(c);
    if (o.cast ?? true) this.S = this.V.map(v => { const g = new THREE.BufferGeometry(); g.index = v.geometry.index; for (const k of ['position', 'normal', 'uv']) if (v.geometry.attributes[k]) g.attributes[k] = v.geometry.attributes[k]; const m = new THREE.InstancedMesh(g, mat, 0); m.instanceMatrix = I(16); m.castShadow = true; m.frustumCulled = false; m.layers.set(STAT); G.world.add(m); return m; });
  }
  /** yakından uzağa: öndeki yaprak arkadakini örter. Sıra bir öncekine çok yakın olduğundan araya yerleştirme yeter */
  sort(x, z) { const O = this.ord, D = this.dst, L = this.list; for (let i = 0; i < L.length; i++) { const a = L[i].m; D[i] = (a[12] - x) ** 2 + (a[14] - z) ** 2; } if (!this.sorted) { this.sorted = true; O.sort((a, b) => D[a] - D[b]); return; } for (let i = 1; i < O.length; i++) { const o = O[i], d = D[o]; let j = i - 1; while (j >= 0 && D[O[j]] > d) { O[j + 1] = O[j]; j--; } O[j + 1] = o; } }
  /** @param V doldurulacak basamaklar, ok: küre sınaması */
  put(V, ok, x, z, shade) {
    for (const v of V) v.count = 0; const S = this.sw, B = this.B, L = this.list, O = this.ord; if (!shade) this.sort(x, z);
    for (let o = 0; o < L.length; o++) {
      const q = O[o], b = q * 4; if (!ok(B[b], B[b + 1], B[b + 2], B[b + 3])) continue; const e = L[q], a = e.m, d = Math.hypot(a[12] - x, a[14] - z);
      let i = 0, w = 1; if (this.bas) { i = kac(this.bas, (Math.hypot(B[b] - x, B[b + 1] - view.y, B[b + 2] - z) / e.k - this.R * .8) / view.px); if (shade) i = Math.max(i, kac(this.bas, view.st / e.k)); } else for (let j = 0; j < S.length; j++) { const r = S[j] * Math.max(.6, e.k); if (d < r) break; if (d < r * 1.2) { i = j; w = 1 - (d - r) / (r * .2); break; } i = j + 1; }
      if (shade) w = 1;
      for (let t = 0; t < (w < 1 ? 2 : 1); t++) { const v = V[i + t], n = v.count++; v.instanceMatrix.array.set(a, n * 16); if (shade) continue; const C = v.instanceColor.array; C[n * 3] = e.c.r; C[n * 3 + 1] = e.c.g; C[n * 3 + 2] = e.c.b; if (S.length) v.geometry.attributes.aF.array[n] = w < 1 ? t ? -w : w : 0; if (this.crown) this.at[n] = q; }
    }
    for (const v of V) { v.visible = v.count > 0; if (!v.count) continue; sent(v.instanceMatrix, v.count); if (shade) continue; sent(v.instanceColor, v.count); if (S.length) sent(v.geometry.attributes.aF, v.count); } if (this.crown && !shade) this.shake();
  }
  /** vurulan palmiyenin titremesi */
  shake() { const v = this.V[0], h = v.geometry.attributes.aHit; if (!h || !v.count) return; for (let i = 0; i < v.count; i++) h.array[i] = this.list[this.at[i]].crown.userData.hit; sent(h, v.count); }
}
const sent = (a, n) => { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; };
export function updateTiers(cam, force) { if (tiers.length && look(cam, force)) for (const t of tiers) t.put(t.V, seen, view.x, view.z); }
G.casters = inside => { for (const t of tiers) if (t.S) t.put(t.S, inside, camera.position.x, camera.position.z, true); };
function flush() { tiers.length = 0; for (const { geo, mat, o, list } of bag.values()) { if (!geo.index) geo.setIndex([...Array(geo.attributes.position.count).keys()]); tiers.push(new Tier(geo, mat, list, o)); } bag.clear(); view.x = 1e9; shadowDirty(); }
const D = new THREE.Object3D(), mtx = (x, y, z, ry = 0, s = 1, rx = 0, rz = 0) => { D.position.set(x, y, z); D.rotation.set(rx, ry, rz); typeof s == 'number' ? D.scale.setScalar(s) : D.scale.set(...s); D.updateMatrix(); return D.matrix; };
const mul = (c, a, b = a) => { const k = rand(a, b); return new THREE.Color(c).multiplyScalar(k); };

function palm(x, z) {
  const K = foliageKit(), p = K.palms[Math.random() * K.palms.length | 0], s = rand(.82, 1.18), m = mtx(x, 0, z, rand(0, 6.283), s).clone(), crown = { userData: { hit: 0, x, z } }; G.fronds.push(crown);
  const c = new THREE.Color().setHSL(rand(.2, .29), rand(.1, .35), rand(.78, .95)); c.multiplyScalar(1.05);
  inst(p.trunk, K.bark, m, mul(0xffffff, .82, 1.08), { crown }); inst(p.live, K.leaf, m, c, { crown }); inst(p.dead, K.dry, m, mul(0xffffff, .7, 1), { crown });
  solid(p.trunk, m, 'wood', crown); p.trunk.boundingBox ?? p.trunk.computeBoundingBox(); G.colliders.push({ x, z, r: .42, tall: p.trunk.boundingBox.max.y * s });
  dress(x, z, .5, 1.5, 3);
}
/** nesnelerin dibine ot ve eğrelti */
function dress(x, z, a, b, n) { for (let i = 0; i < n; i++) { const t = rand(0, 6.283), d = rand(a, b), X = x + Math.cos(t) * d, Z = z + Math.sin(t) * d; if (vegAt(X, Z) > .12 || Math.random() < .25) tuft(X, Z); } }
let tuftC;
function tuft(x, z) { if (Math.hypot(x, z) > R + 1 || nearTube(x, z, .75)) return; const K = foliageKit(); inst(K.grassG[Math.random() * 4 | 0], K.grass, mtx(x, -.03, z, rand(0, 6.28), rand(.55, 1.2)), tuftC.clone().multiplyScalar(rand(.72, 1.15)), { cast: false }); }
function fern(x, z) { const K = foliageKit(); inst(K.ferns[Math.random() * 3 | 0], K.fern, mtx(x, .0, z, rand(0, 6.28), rand(.9, 1.9)), mul(0xffffff, .75, 1.1), { cast: !LOW }); }

const plant = (l, m, c, cast = true) => { for (const p of l) inst(p.g, p.m, m, p.wood ? null : c, { cast }); };
/** geniş yapraklı ağaççık */
function tree(x, z) {
  const K = foliageKit(), i = Math.random() * 3 | 0, s = rand(.85, 1.3), m = mtx(x, -.03, z, rand(0, 6.28), s).clone(), c = new THREE.Color().setHSL(rand(.2, .3), rand(.05, .3), rand(.8, 1)); plant(K.trees[i], m, c); solid(K.trees[i][0].g, m, 'wood'); G.colliders.push({ x, z, r: .24 }); dress(x, z, .3, 1.1, 3);
  if (!LOW && Math.random() < .6) { const t = rand(0, 6.28), d = rand(.7, 1.2); plant(K.trees[1 + (Math.random() * 2 | 0)], mtx(x + Math.cos(t) * d, -.03, z + Math.sin(t) * d, rand(0, 6.28), rand(.45, .75)), c, false); }
}
function herb(x, z) { if (nearTube(x, z, .9)) return; const K = foliageKit(); plant(K.herbs[Math.random() * 3 | 0], mtx(x, -.01, z, rand(0, 6.28), rand(.7, 1.25)), mul(0xffffff, .8, 1.15), false); }
function shrub(x, z, L) { if (nearTube(x, z, 1.1)) return; const K = foliageKit(); plant(K.shrubs[Math.random() * 3 | 0], mtx(x, -.02, z, rand(0, 6.28), rand(.6, 1.15)), new THREE.Color().setRGB(...L.shrubC).multiplyScalar(rand(.75, 1.15)), false); }
/** kıyıdaki geniş kaya düzlüğü (taramadan pişirilmiş) */
function coast(x, z, L) { const m0 = part('kiyi'), s = rand(1, 1.7), m = mtx(x, height(x, z) - .02 * s, z, rand(0, 6.28), s).clone(); inst(m0.geometry, m0.material, m, mul(L.rockC, .85, 1.1)); solid(m0.geometry, m, 'rock'); G.colliders.push({ x, z, r: 1.55 * s }); }

const norm = {}; // kaya geometrisi: merkezlenmiş, yatay yarıçapı 1
function rockGeo(n) { if (norm[n]) return norm[n]; const m = part(n), g = m.geometry.clone(), H = g.userData.bas; g.computeBoundingBox(); const b = g.boundingBox, s = 2 / ((b.max.x - b.min.x + b.max.z - b.min.z) / 2); g.userData = H ? { bas: { ...H, L: H.L.map(([e, a]) => [e * s, a]) } } : {}; /* hazır basamakların ölçüsü de ağla birlikte büyür */ g.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2).scale(s, s, s); const f = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < f.length; i++)f[i] = g.attributes.position.array[i]; g.setAttribute('position', new THREE.BufferAttribute(f, 3)); g.computeBoundingSphere(); g.computeBoundingBox(); return norm[n] = { g, mat: m.material }; }
function rock(x, z, L) {
  const s = rand(.8, 2.2), k = Math.random() < .55 ? rockGeo('kaya1') : rockGeo('kaya2'), h = rand(.85, 1.25), m = mtx(x, -.27 * s, z, rand(0, 6.28), [s, s * h, s * rand(.85, 1.05)], rand(-.08, .08), rand(-.08, .08)).clone();
  inst(k.g, k.mat, m, mul(L.rockC, .8, 1.1)); solid(k.g, m, 'rock'); G.colliders.push({ x, z, r: s * .92 }); dress(x, z, s * .95, s * 1.35, 4);
  if (Math.random() < .6) { const t = rand(0, 6.28), q = rand(.2, .4) * s; inst(k.g, k.mat, mtx(x + Math.cos(t) * s * 1.15, -.05, z + Math.sin(t) * s * 1.15, rand(0, 6), q), mul(L.rockC, .75, 1.05)); }
}
/** model yüklendiği an: adada kullanılacak uzak kopyaları yardımcı iş parçacıklarında hazırlatır */
export function early(n) { if (LOW) return; if (n == 'kaya1' || n == 'kaya2') ahead(rockGeo(n).g, [.22, .05]); else if (n == 'dal' || n == 'cakil') for (const b of bit(n)) ahead(b.g, [.32, .07]); }
/** oyun açıldıktan sonra, boşta: hikâye mekânlarının bitki kopyaları (oranlar world.js finish ile aynı) */
export function later() { if (LOW) return; const K = foliageKit(), l = [...K.trees.flatMap(t => t.map(p => [p.g, TREE.slice(1)])), ...K.ferns.map(g => [g, [.4, .12]])], next = () => { const q = l.shift(); if (!q) return; ahead(...q); setTimeout(next, 80); }; setTimeout(next, 500); }
/** hikâye mekânlarında kullanılan ortak nesneler: kaya, sandık, varil, çakıl, dal */
export function rockKinds(W, dress) {
  const cl = m => dress(m.clone(), true), g1 = n => { const m = part(n); return { geo: m.geometry, mat: cl(m.material) }; };
  for (const n of ['kaya1', 'kaya2']) W.kind(n, () => { const r = rockGeo(n); return { parts: [{ geo: r.g, mat: cl(r.mat) }], far: 220, surf: 'rock', col: .92 }; });
  W.kind('sandik1', () => ({ parts: [g1('sandik1')], far: 110, surf: 'wood', shrink: .95 })); W.kind('sandik2', () => ({ parts: [g1('sandik2')], far: 110, surf: 'wood', shrink: .95 })); W.kind('varil', () => ({ parts: [g1('varil')], far: 120, surf: 'metal', col: .32 })); W.kind('kulube', () => ({ parts: [g1('kulube')], far: 220, surf: 'wood', shrink: .82 }));
  for (const [n, far] of [['cakil', 40], ['dal', 45]]) bit(n).forEach((b, i) => W.kind(n + i, () => ({ parts: [{ geo: b.g, mat: cl(b.m) }], far, cast: false, col: false, solid: false, blob: false })));
  { const b = bit('kutuk')[0]; W.kind('kutuk1', () => ({ parts: [{ geo: b.g.clone().rotateZ(Math.PI / 2).translate(0, .15, 0), mat: cl(b.m) }], far: 120, surf: 'wood' })); }
}
const HS = 2.6; const boxG = new THREE.BoxGeometry(1, 1, 1), roofG = new THREE.CylinderGeometry(.02, 1, 1, 4, 1).rotateY(Math.PI / 4);
function hut(x, z) {
  const ry = Math.atan2(-x, -z) + rand(-.7, .7), m = mtx(x, .015, z, ry, HS).clone(), h = part('kulube'); inst(h.geometry, h.material, m, mul(0xffffff, .88, 1.05));
  const T = (g, y, sx, sy, sz, oz = 0) => solid(g, m.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(0, y, oz), new THREE.Quaternion(), new THREE.Vector3(sx, sy, sz))), 'wood');
  T(boxG, .45, 1.44, .9, 1.34, -.045); T(roofG, 1.25, .92, .8, 1.05); G.colliders.push({ x, z, r: 2.3 }); dress(x, z, 2.4, 3.1, 10);
}
/** sandık ve varil öbekleri */
function crate(x, z) {
  const ry = rand(0, 6.28), k = Math.random(), put = (n, ox, y, oz, r, s, surf) => { const p = part(n), c = Math.cos(ry), q = Math.sin(ry), m = mtx(x + ox * c + oz * q, y, z - ox * q + oz * c, ry + r, s).clone(); inst(p.geometry, p.material, m, mul(0xffffff, .85, 1.1)); solid(p.geometry, m, surf); };
  if (k < .4) { put('sandik1', -.05, .02, .38, Math.PI / 2 + .05, 1.42, 'wood'); put('sandik1', .06, .02, -.36, Math.PI / 2 - .08, 1.42, 'wood'); put('sandik1', 0, .665, .02, rand(-.5, .5) + Math.PI / 2, 1.42, 'wood'); }
  else if (k < .7) { put('sandik2', 0, 0, .3, 0, 1.75, 'wood'); put('sandik2', .05, 0, -.52, .1, 1.75, 'wood'); put('sandik2', -.05, .54, -.1, -.25, 1.75, 'wood'); }
  else { put('varil', -.36, 0, .2, rand(0, 6), 1.08, 'metal'); put('varil', .36, 0, .26, rand(0, 6), 1.08, 'metal'); put('varil', .02, 0, -.42, rand(0, 6), 1.08, 'metal'); }
  G.colliders.push({ x, z, r: .85 }); dress(x, z, .9, 1.3, 3);
}
/* ---------- yerdeki ayrıntılar: çakıl, dal, kuru yaprak, dalgaların bıraktığı kütükler ---------- */
const bits = {};
function bit(n) { // parçaları tabanı yere, ortası sıfıra gelecek biçimde ayırır
  if (bits[n]) return bits[n]; const l = []; models[n].traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone(); g.computeBoundingBox(); const b = g.boundingBox; g.translate(-(b.min.x + b.max.x) / 2, -b.min.y, -(b.min.z + b.max.z) / 2); l.push({ g, m: o.material }); }); return bits[n] = l;
}
function litter(L) {
  const some = (n, f) => { for (let k = 0; k < n; k++) f(); }, pick = l => l[Math.random() * l.length | 0], lay = (n, x, z, s, sink, rx = 0, rz = 0) => { const b = pick(bit(n)); inst(b.g, b.m, mtx(x, height(x, z) - sink, z, rand(0, 6.28), s, rx, rz), mul(L.rockC, .7, 1.1), { cast: false }); };
  const stones = (cx, cz, a, b, n) => some(n, () => { const t = rand(0, 6.28), d = rand(a, b); lay('cakil', cx + Math.cos(t) * d, cz + Math.sin(t) * d, rand(.35, 1) ** 2 * 1.9 + .25, .012, rand(-.3, .3), rand(-.3, .3)); });
  const q = LOW ? .3 : 1, K = foliageKit();
  some(26 * q, () => { const t = rand(0, 6.28), d = Math.sqrt(Math.random()) * (R - 3); stones(Math.cos(t) * d, Math.sin(t) * d, 0, rand(.6, 1.8), rand(4, 11) | 0); }); // öbekler
  some(260 * q, () => { stones(0, 0, R - 1, R + 6, 1); }); // kıyı çizgisi
  for (const c of G.colliders) if (c.tall) { some(LOW ? 1 : 2, () => { const t = rand(0, 6.28), d = rand(.7, 2.6); lay('dal', c.x + Math.cos(t) * d, c.z + Math.sin(t) * d, rand(.5, 1.1), .02); }); if (Math.random() < .55) { const t = rand(0, 6.28), d = rand(1.1, 2.4), x = c.x + Math.cos(t) * d, z = c.z + Math.sin(t) * d; if (!nearTube(x, z, 1.2)) inst(pick(K.fallen), K.dry, mtx(x, 0, z, rand(0, 6.28), rand(.8, 1.15)), mul(0xffffff, .65, 1), { cast: false }); } } else if (c.r > 1) stones(c.x, c.z, c.r, c.r + .7, 7 * q);
  some(6, () => { const t = rand(0, 6.28), d = R + rand(.8, 3.6), x = Math.cos(t) * d, z = Math.sin(t) * d, b = bit('kutuk')[0], s = rand(.9, 1.5); inst(b.g, b.m, new THREE.Matrix4().makeTranslation(x, height(x, z) + .07 * s, z).multiply(new THREE.Matrix4().makeRotationY(-t + Math.PI / 2 + rand(-.5, .5))).multiply(new THREE.Matrix4().makeRotationZ(Math.PI / 2)).multiply(new THREE.Matrix4().makeScale(s, s, s)), mul(0xffffff, .8, 1.05)); });
}
/* uzaktaki adalar */
function farIslands(i, L) {
  const mat = new THREE.MeshStandardMaterial({ map: tex.orman_renk, normalMap: tex.orman_normal, normalScale: new THREE.Vector2(2.2, 2.2), vertexColors: true, roughness: 1, fog: false, envMapIntensity: .4 }), base = new THREE.Color(L.far), hz = new THREE.Color().setRGB(...L.haze), sandC = new THREE.Color(L.sand), c = new THREE.Color();
  for (let k = 0; k < 5; k++) {
    const a = k * 1.3 + i + rand(-.2, .2), dist = rand(250, 360), rad = rand(42, 85), vol = i == 2 && k == 0, H = vol ? 74 : rand(16, 36), N = 72, M = 26, p = [], uv = [], col = [], ix = [], o = rand(0, 99), el = rand(.55, 1);
    for (let j = 0; j <= M; j++) for (let n = 0; n <= N; n++) {
      const t = j / M, b = n / N * Math.PI * 2, X = Math.cos(b) * t, Z = Math.sin(b) * t, nn = fbm(X * 4 + o, Z * 4 + o), rg = 1 - Math.abs(fbm(X * 2.6 + o + 9, Z * 2.6) * 2 - 1);
      let y = H * Math.pow(Math.max(0, 1 - t), vol ? 1.25 : .9) * (vol ? .75 + .4 * rg * t : .25 + rg * .85) + (nn - .5) * H * .22 * (1 - t); if (vol && t < .1) y -= (.1 - t) * H * 1.6; y -= t * t * 2.5; uv.push(X * rad / 17 + nn, Z * rad / 17);
      p.push(X * rad * (.8 + nn * .4), y, Z * rad * el * (.8 + nn * .4)); c.copy(base).multiplyScalar(.6 + nn * .9); if (y < 1.6) c.lerp(sandC, clamp((1.6 - y) * .8, 0, 1)); if (vol && t < .13) c.setRGB(1.4, .32, .06); c.multiplyScalar(2.6).lerp(hz, clamp((dist - 120) / 520, .22, .46)); col.push(c.r, c.g, c.b);
      if (j && n) { const q = j * (N + 1) + n, d = q - N - 1; ix.push(d - 1, d, q - 1, d, q, q - 1); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.position.set(Math.cos(a) * dist, SEA_Y - .2, Math.sin(a) * dist); m.rotation.y = rand(0, 6); G.world.add(m);
  }
}

/* ---------- bölüm kurulumu ---------- */
/** adayı sahneden ve bellekten atar */
export function dropIsland() { if (G.world) { scene.remove(G.world); G.world.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.dispose?.(); } }); G.world = null; } G.fronds = []; tiers.length = 0; bag.clear(); }
export function buildLevel(i) {
  const L = LEVELS[i]; seed = i + 1; vegAmt = L.veg;
  if (G.world) { scene.remove(G.world); G.world.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.dispose?.(); } }); }
  G.world = new THREE.Group(); scene.add(G.world); G.solids = []; G.colliders = []; G.fronds = []; bag.clear();
  gokyuzu(i)?.then(() => G.level == i && !G.story && setMood(i, L)).catch(e => console.error('gökyüzü yüklenemedi', e)); setMood(i, L); setLit(L.dust); setSea(L, height); groundMat();
  gU.ayT.value = tex.ayrinti; gU.grass.value = tex[L.ground + '_renk']; gU.grassN.value = tex[L.ground + '_normal']; gU.sandT.value.set(L.sand); gU.soilT.value.set(L.soil); tuftC = new THREE.Color().setRGB(...L.tuft);
  ground();
  const free = (min, max, sp) => { for (let t = 0; t < 40; t++) { const a = rand(0, 6.283), d = Math.sqrt(rand(min * min, max * max)), x = Math.cos(a) * d, z = Math.sin(a) * d; if (G.colliders.every(c => Math.hypot(c.x - x, c.z - z) > c.r + sp)) return [x, z]; } return null; };
  const put = (n, f, min, max, sp) => { for (let k = 0; k < n; k++) { const q = free(min, max, sp); if (q) f(...q, L); } };
  put(L.huts, hut, 12, R - 10, 4); put(L.coast, coast, R - 5, R + 3, 3); put(L.rocks, rock, 7, R - 3, 2.4); put(10, crate, 5, 26, 1.8); buildTubes(free); put(L.palms, palm, 8, R, 1.6); const few = LOW ? .35 : 1; put(L.trees * few, tree, 11, R - 2, 1);
  const q = LOW ? .42 : 1; for (let k = 0, n = 0; k < L.grass * 6 && n < L.grass * q; k++) { const a = rand(0, 6.283), r = Math.sqrt(Math.random()) * (R - 1), x = Math.cos(a) * r, z = Math.sin(a) * r; if (vegAt(x, z) > rand(.35, .8)) { tuft(x, z); n++; } }
  for (let k = 0, n = 0; k < L.ferns * 8 && n < L.ferns * (LOW ? .25 : 1); k++) { const a = rand(0, 6.283), r = Math.sqrt(rand(9, (R - 4) ** 2)), x = Math.cos(a) * r, z = Math.sin(a) * r; if (vegAt(x, z) > .55 && !nearTube(x, z, 1.3) && fbm(x * .3 + 40, z * .3) > .5) { fern(x, z); n++; } }
  /* gölge seven bitkiler ağaç ve kaya diplerinde, kuru çalılar açıkta */
  const near = G.colliders.filter(c => c.tall || c.r > .9); for (let k = 0; k < L.herbs * few; k++) { const c = near[Math.random() * near.length | 0], t = rand(0, 6.28), d = c.r + rand(.35, 1.5), x = c.x + Math.cos(t) * d, z = c.z + Math.sin(t) * d; if (Math.hypot(x, z) < R - 2 && G.colliders.every(q => Math.hypot(q.x - x, q.z - z) > q.r + .15)) herb(x, z); }
  put(L.shrubs * few, shrub, 6, R + 1, .6);
  prime(G.solids); litter(L); shadeAll(); farIslands(i, L); flush(); G.world.updateMatrixWorld(true); G.world.matrixWorldAutoUpdate = false; // ada kıpırdamaz
}
/** mermi yiyen palmiyenin yaprakları titrer */
export function updateFronds(dt) {
  let any = false; for (const c of G.fronds) { const u = c.userData; if (u.hit > .01) { u.hit *= Math.exp(-dt * 3.5); any = true; } else if (u.hit) { u.hit = 0; any = true; } }
  if (any) for (const t of tiers) if (t.crown) t.shake();
}
