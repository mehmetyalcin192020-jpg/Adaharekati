/* Palmiye, ot ve eğrelti: geometri, rüzgâr ve ışığı geçiren yaprak malzemesi */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { tex, part } from './assets.js';
import { clamp, LOW } from './utils.js';
import { simple } from './lod.js';
import { sunDir, sunColor } from './scene.js';

export const wind = { time: { value: 0 }, sunD: { value: sunDir }, sunC: { value: sunColor }, tr: { value: 1 } };
const WIND = `uniform float time;attribute float aSway;attribute float aHit;varying vec3 vSun;uniform vec3 sunD;
`;
const MOVE = `#include <begin_vertex>
 {vec4 o=vec4(0.,0.,0.,1.);
 #ifdef USE_INSTANCING
  o=instanceMatrix*o;
 #endif
 float ph=o.x*.35+o.z*.27,g=.6+.4*sin(time*.37+o.x*.05+o.z*.04);
 transformed.x+=aSway*(sin(time*1.25+ph)*.16*g+sin(time*3.1+ph+position.z*1.7)*.035);
 transformed.z+=aSway*(cos(time*1.05+ph*1.3)*.13*g+sin(time*3.7+position.x*1.9)*.03);
 transformed.y+=aSway*sin(time*2.3+position.x*1.3+position.z*1.1+ph)*.05;
 transformed.xz+=aSway*aHit*vec2(sin(time*27.),cos(time*23.))*.14;}
 vSun=(viewMatrix*vec4(sunD,0.)).xyz;`;
/** @param trans yaprağın arkadan gelen ışığı geçirme miktarı  @param full uzakta seyrelen yaprağı dolgun gösterme */
export function leafy(mat, trans, w = 512, h = 512, up = 1, full = .28) {
  mat.alphaToCoverage = true; mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, wind); s.vertexShader = WIND + s.vertexShader.replace('#include <begin_vertex>', MOVE);
    s.fragmentShader = 'uniform vec3 sunC;varying vec3 vSun;float aCov=1.;\n' + s.fragmentShader.replace('#include <normal_fragment_begin>', up > .75 ? THREE.ShaderChunk.normal_fragment_begin.replace('normal *= faceDirection;', '') : `#include <normal_fragment_begin>\n if(!gl_FrontFacing)normal=normalize(mix(normal,-normal,${up.toFixed(2)}));`).replace('#include <alphatest_fragment>', `
     #ifdef USE_MAP
     {vec2 q=vMapUv*vec2(${w}.,${h}.);vec2 dx=dFdx(q),dy=dFdy(q);float ml=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))));
     float a=diffuseColor.a*(1.+ml*${full});diffuseColor.a=clamp((a-.5)/max(fwidth(a),1e-4)+.5,0.,1.);if(diffuseColor.a<.05)discard;aCov=diffuseColor.a;}
     #endif`).replace('#include <opaque_fragment>', `
     {float b=pow(max(dot(-normalize(vViewPosition),normalize(vSun)),0.),3.)*.8+.2;outgoingLight+=diffuseColor.rgb*vec3(1.1,1.2,.5)*sunC*b*${trans.toFixed(3)};}
     #include <opaque_fragment>
     gl_FragColor.a=aCov;`);
  }; mat.customProgramCacheKey = () => 'leaf' + trans + w + up + full; return mat;
}
/** sabit parçalar (gövde) da aynı rüzgâr koduyla eğilsin */
export function windy(mat) { mat.onBeforeCompile = s => { Object.assign(s.uniforms, wind); s.vertexShader = WIND + s.vertexShader.replace('#include <begin_vertex>', MOVE); }; mat.customProgramCacheKey = () => 'windy'; return mat; }

const mulberry = a => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
function build(pos, nor, uv, sway, col, idx) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aSway', new THREE.Float32BufferAttribute(sway, 1)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); return g;
}
/** Blender'da kurulan palmiye (blender/palmiye.py): gövde, canlı ve kuru yapraklar. Köşe renginin saydamlık kanalı salınma payını taşır */
function palmParts(i) {
  const get = n => {
    const g = part('palmiye', n + i).geometry.clone(), C = g.attributes.color, N = C.count, c = new Float32Array(N * 3), s = new Float32Array(N); for (let k = 0; k < N; k++) { c[k * 3] = C.getX(k); c[k * 3 + 1] = C.getY(k); c[k * 3 + 2] = C.getZ(k); s[k] = C.getW(k) * 2; }
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('aSway', new THREE.BufferAttribute(s, 1)); g.computeBoundingSphere(); return g;
  }; return { trunk: get('govde'), live: get('yaprak'), dead: get('kuru') };
}
/** yere düşmüş kuru yaprak: ortası hafif kabarık, kenarları yere değer */
function fallenFrond(seed) {
  const r = mulberry(seed), K = 7, P = [], N = [], U = [], C = [], I = [], len = 1.9 + r() * .5, w = .85, bend = (r() - .5) * 1.1;
  for (let k = 0; k <= K; k++) { const t = k / K; for (const q of [-1, 0, 1]) { P.push(t * len - len / 2, .035 + (q ? 0 : .07 * Math.sin(t * 3.1)) + (q ? r() * .05 : 0), bend * t * t * .6 + q * w * .5); N.push(0, 1, q * .25); U.push(.5 + q * .5, t); const g = .7 + r() * .25; C.push(g, g, g); } if (k < K) { const b = k * 3; I.push(b, b + 1, b + 3, b + 1, b + 4, b + 3, b + 1, b + 2, b + 4, b + 2, b + 5, b + 4); } }
  return build(P, N, U, Array(P.length / 3).fill(0), C, I);
}
let kit;
export function foliageKit() {
  if (kit) return kit;
  const W = tex.yaprak.image.width, std = o => new THREE.MeshStandardMaterial(o), D = THREE.DoubleSide;
  tex.kabuk_renk.repeat.set(1, 1);
  const palms = [0, 1, 2, 3].map(palmParts);
  const bark = windy(std({ map: tex.kabuk_renk, normalMap: tex.kabuk_normal, roughness: .92, vertexColors: true, color: 0xd6cabb }));
  const leaf = leafy(std({ map: tex.yaprak, normalMap: tex.yaprak_normal, normalScale: new THREE.Vector2(.55, .55), alphaTest: .5, side: D, roughness: .5, vertexColors: true, envMapIntensity: .9 }), .30, W, W * 2, .72), dry = leafy(std({ map: tex.kuru_yaprak, alphaTest: .5, side: D, roughness: .9, vertexColors: true }), .08, W, W * 2, .72);
  /* ot: taranmış otlardan hazırlanan 2x3 hücreli atlas; her demet üç çapraz levha, normaller yukarı bakar ki zeminle aynı ışığı alsın */
  const card = (cell, ry, w) => {
    const h = w * .666, g = new THREE.PlaneGeometry(w, h, 1, 3).translate(0, h / 2 - .02, 0), P = g.attributes.position, U = g.attributes.uv, y = k => clamp(P.getY(k) / h, 0, 1), cx = cell % 2, cy = cell >> 1;
    for (let k = 0; k < P.count; k++) { U.setXY(k, (cx + .004 + U.getX(k) * .992) / 2, 1 - (cy + 1 - U.getY(k) * .996) * 341 / 1024); P.setZ(k, y(k) ** 2 * w * .16); } g.rotateY(ry);
    for (let k = 0; k < P.count; k++) g.attributes.normal.setXYZ(k, 0, 1, 0);
    g.setAttribute('aSway', new THREE.Float32BufferAttribute(Array.from({ length: P.count }, (_, k) => y(k) ** 2 * .5), 1)); g.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: P.count * 3 }, (_, k) => .42 + .68 * Math.min(1, y(k / 3 | 0) * 1.6)), 3)); return g;
  };
  const cards = () => [[0, 1, 4], [1, 3, 5], [2, 5, 0], [3, 4, 2]].map((c, v) => mergeGeometries(c.map((n, i) => card(n, i * Math.PI / 3 + v * .4, 1.08 + .1 * i))));
  /* yüksek kalitede her çimen yaprağı gerçek ağ (blender/cimen.py) */
  const blades = () => [0, 1, 2, 3].map(i => { const g = part('cimen', 'ot' + i).geometry.clone(), P = g.attributes.position; g.setAttribute('aSway', new THREE.Float32BufferAttribute(Array.from({ length: P.count }, (_, k) => Math.max(0, P.getY(k) / .7) ** 2 * .45), 1)); return g; });
  const grassG = LOW ? cards() : blades(), grass = LOW ? leafy(std({ map: tex.ot, alphaTest: .5, side: D, roughness: .8, vertexColors: true, envMapIntensity: .9 }), .13, 1024, 1024, 1, .13) : (() => { const m = part('cimen').material.clone(); m.vertexColors = true; m.alphaTest = .5; m.normalScale.set(.4, .4); m.envMapIntensity = .9; m.color.setScalar(1.45); return leafy(m, .16, m.map.image.width, m.map.image.height, 1, .3); })();
  const ferns = ['fern_02_b', 'fern_02_c', 'fern_02_a'].map(n => { const m = part('egrelti', n), g = m.geometry.clone(); g.computeBoundingBox(); const P = g.attributes.position; g.setAttribute('aSway', new THREE.Float32BufferAttribute(Array.from({ length: P.count }, (_, k) => Math.hypot(P.getX(k), P.getZ(k)) ** 2 * .8), 1)); return g; });
  const fm = part('egrelti').material.clone(); fm.alphaTest = .4; const fern = leafy(fm, .10, 1024, 1024);
  /* Blender'da sadeleştirilip gölgesi köşelerine pişirilmiş bitkiler: her tür için [gövde, yaprak] ya da [yaprak] parçaları */
  const plants = (model, names, trans, sway, up) => {
    const mats = new Map(); return names.map(n => { const l = []; for (let i = 0; ; i++) {
      const m = part(model, `${n}_${i}`); if (!m) return l; const g = LOW && m.geometry.index.count > 9000 ? simple(m.geometry, m.material.name.endsWith('govde') ? .09 : .16).clone() : m.geometry.clone(), P = g.attributes.position, wood = m.material.name.endsWith('govde'); g.computeBoundingBox(); const H = g.boundingBox.max.y;
      g.setAttribute('aSway', new THREE.Float32BufferAttribute(Array.from({ length: P.count }, (_, k) => sway * (Math.max(0, P.getY(k)) / H) ** 2 * (wood ? .6 : 1)), 1));
      if (!mats.has(m.material)) { const c = m.material.clone(); c.vertexColors = true; mats.set(m.material, wood ? windy(c) : leafy(c, trans, m.material.map.image.width, m.material.map.image.height, up, .2)); } l.push({ g, m: mats.get(m.material), wood });
    } });
  };
  const trees = plants('agac', ['a', 'b', 'c'], .26, .35, .8), herbs = plants('bitki', ['a', 'b', 'c'], .16, .12, .8), shrubs = plants('cali', ['a', 'b', 'c'], .2, .3, .8);
  return kit = { trees, herbs, shrubs,  palms, bark, leaf, dry, grassG, grass, ferns, fern, fallen: [5, 17].map(fallenFrond) };
}
