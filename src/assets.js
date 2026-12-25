/* Modelleri, dokuları ve hareket kliplerini yükler */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { isTouch } from './utils.js';

const MODELS = ['akm', 'akm_k', 'eller', 'rusher', 'gunner', 'heavy', 'boss', 'kaya1', 'kaya2', 'kulube', 'sandik1', 'sandik2', 'varil', 'egrelti', 'tup', 'cakil', 'dal', 'kutuk', 'agac', 'bitki', 'cali', 'kiyi', 'bomba', 'palmiye'];
const TEX = { gok0: 1, gok1: 1, gok2: 1, kum_renk: 1, kum_normal: 0, cim_renk: 1, cim_normal: 0, orman_renk: 1, orman_normal: 0, kabuk_renk: 1, kabuk_normal: 0, yaprak: 1, yaprak_normal: 0, kuru_yaprak: 1, ot: 1, dalga_normal: 0, kopuk: 0 };
export const models = {}, tex = {}, clips = {};

const DIR = './assets/models/';
// Sayfanın güvenlik ilkesi fetch(data:/blob:) isteklerini engelleyebilir: tamponu kendimiz açıp GLB'ye çeviriyoruz, dokular <img> ile yükleniyor.
const loader = new GLTFLoader().register(p => { p.textureLoader = new THREE.TextureLoader(); return { name: 'img' }; });
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
async function json(url) { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r.json(); }
function toGLB(j) {
  const bin = bytes(j.buffers[0].uri.split(',')[1]); delete j.buffers[0].uri; j.buffers[0].byteLength = bin.length;
  const tx = new TextEncoder().encode(JSON.stringify(j)), a = tx.length + 3 & ~3, b = bin.length + 3 & ~3, out = new Uint8Array(28 + a + b), v = new DataView(out.buffer);
  v.setUint32(0, 0x46546C67, true); v.setUint32(4, 2, true); v.setUint32(8, out.length, true);
  v.setUint32(12, a, true); v.setUint32(16, 0x4E4F534A, true); out.fill(32, 20, 20 + a); out.set(tx, 20);
  v.setUint32(20 + a, b, true); v.setUint32(24 + a, 0x004E4942, true); out.set(bin, 28 + a); return out.buffer;
}

/** telefonda askerlerin yarı çözünürlüklü dokuları (…_k.webp) kullanılır */
const SMALL = /^(rusher|gunner|heavy|boss|yuz\d|el|kumas)_/;
const LEAF = /^(kuru_)?yaprak$/;
function lighten(j) { if (isTouch) for (const i of j.images || []) if (SMALL.test(i.uri)) i.uri = i.uri.replace('.webp', '_k.webp'); return j; }

/** taranmış kayaların alt yüzü fazla koyu geliyor */
const softenAO = (s, k) => s.traverse(o => { if (o.isMesh) o.material.aoMapIntensity = k; });
/** @param onProgress 0..1 */
export async function loadAssets(onProgress, anisotropy = 4) {
  let done = 0; const jobs = [], total = MODELS.length + Object.keys(TEX).length + 1, tick = () => onProgress?.(++done / total);
  for (const n of MODELS) jobs.push(json(`${DIR}${n}.gltf.json`).then(j => loader.parseAsync(toGLB(lighten(j)), DIR)).then(g => {
    g.scene.traverse(o => { if (o.isMesh) for (const t of [o.material.map, o.material.normalMap, o.material.roughnessMap]) if (t) t.anisotropy = anisotropy; }); if (/^(kaya|kiyi)/.test(n)) softenAO(g.scene, .55); models[n] = g.scene; tick();
  }));
  for (const [n, srgb] of Object.entries(TEX)) jobs.push(new THREE.TextureLoader().loadAsync(`./assets/tex/${n}${isTouch && LEAF.test(n) ? '_k' : ''}.webp`).then(t => {
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; tex[n] = t; tick();
  }));
  jobs.push(json(DIR + 'hareketler.json').then(j => {
    const i16 = s => new Int16Array(bytes(s).buffer);
    for (const [n, c] of Object.entries(j.clips)) clips[n] = { T: c.T, n: c.n, q: Float32Array.from(i16(c.q), v => v / 32767), h: Float32Array.from(i16(c.h), v => v / 10000) };
    clips.bones = j.bones; tick();
  }));
  await Promise.all(jobs);
}
/** Hikâye mekânının model ve dokuları (assets/story): gerekince indirilir, mekân değişince kullanılmayanlar bellekten atılır */
const SDIR = './assets/story/', pack = new Map();
/** telefonda 1024'lük dokular yüklenirken yarı boya iner: ekran belleği dörtte bire düşer */
function halve(t) {
  const i = t.image, w = i?.width; if (!isTouch || !w || w < 1024 || w != i.height) return t;
  const c = document.createElement('canvas'); c.width = c.height = w >> 1; const x = c.getContext('2d'); if (!x) return t; x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, w >> 1, w >> 1); t.image = c; t.needsUpdate = true; return t;
}
export async function loadPack(names, texs, onProgress, anisotropy = 4) {
  const want = new Set([...names, ...texs]); for (const [n, drop] of pack) if (!want.has(n)) { drop(); pack.delete(n); }
  let done = 0; const list = [...want].filter(n => !pack.has(n)), tick = () => onProgress?.(++done / list.length); if (!list.length) onProgress?.(1);
  await Promise.all(list.map(async n => {
    if (texs.includes(n)) { const t = halve(await new THREE.TextureLoader().loadAsync(SDIR + n + '.webp')); if (!n.endsWith('_normal')) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; tex[n] = t; pack.set(n, () => { t.dispose(); delete tex[n]; }); }
    else {
      const j = await json(`${SDIR}${n}.gltf.json`); const g = await loader.parseAsync(toGLB(j), SDIR); models[n] = g.scene; const T = new Set();
      g.scene.traverse(o => { if (o.isMesh) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap']) { const t = o.material[k]; if (t) { t.anisotropy = anisotropy; T.add(t); } } }); T.forEach(halve);
      pack.set(n, () => { T.forEach(t => t.dispose()); models[n].traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); delete models[n]; });
    } tick();
  }));
}
/** modelin adlı ağının geometrisi ve malzemesi */
export const part = (model, name) => { let r; models[model].traverse(o => { if (o.isMesh && !r && (!name || o.name == name)) r = o; }); return r; };
