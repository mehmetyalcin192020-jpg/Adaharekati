/* Modelleri, dokuları ve hareket kliplerini yükler */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { unzlibSync } from 'three/addons/libs/fflate.module.js';
import { LOW, MAXTEX } from './utils.js';
import { send } from './doku.js';

const MODELS = ['akm', 'akm_k', 'eller', 'rusher', 'gunner', 'heavy', 'boss', 'kaya1', 'kaya2', 'kulube', 'sandik1', 'sandik2', 'varil', 'egrelti', 'tup', 'cakil', 'dal', 'kutuk', 'agac', 'bitki', 'cali', 'kiyi', 'bomba', 'palmiye', ...(LOW ? [] : ['cimen'])];
const TEX = { gok0: 1, gok1: 1, gok2: 1, kum_renk: 1, kum_normal: 0, cim_renk: 1, cim_normal: 0, orman_renk: 1, orman_normal: 0, kabuk_renk: 1, kabuk_normal: 0, yaprak: 1, yaprak_normal: 0, kuru_yaprak: 1, ot: 1, dalga_normal: 0, kopuk: 0 };
export const models = {}, tex = {}, clips = {};

const DIR = './assets/models/';
// Sayfanın güvenlik ilkesi fetch(data:/blob:) isteklerini engelleyebilir: tamponu kendimiz açıp GLB'ye çeviriyoruz, dokular <img> ile yükleniyor.
const loader = new GLTFLoader().register(p => { p.textureLoader = new THREE.TextureLoader(); return { name: 'img' }; });
const bytes = Uint8Array.fromBase64 ? s => Uint8Array.fromBase64(s) : s => { const b = atob(s), n = b.length, o = new Uint8Array(n); for (let i = 0; i < n; i++) o[i] = b.charCodeAt(i); return o; };
async function json(url) { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r.json(); }
function toGLB(j) {
  const B = j.buffers[0], bin = B.z ? unzlibSync(bytes(B.z)) : bytes(B.uri.split(',')[1]); delete B.uri; delete B.z; j.buffers[0].byteLength = bin.length;
  const tx = new TextEncoder().encode(JSON.stringify(j)), a = tx.length + 3 & ~3, b = bin.length + 3 & ~3, out = new Uint8Array(28 + a + b), v = new DataView(out.buffer);
  v.setUint32(0, 0x46546C67, true); v.setUint32(4, 2, true); v.setUint32(8, out.length, true);
  v.setUint32(12, a, true); v.setUint32(16, 0x4E4F534A, true); out.fill(32, 20, 20 + a); out.set(tx, 20);
  v.setUint32(20 + a, b, true); v.setUint32(24 + a, 0x004E4942, true); out.set(bin, 28 + a); return out.buffer;
}

/** dokuyu seçilen kalitenin sınırına küçültür: ekran belleği her yarılamada dörtte bire iner */
function fit(t, max = MAXTEX) {
  const i = t.image, w = i?.width, h = i?.height, k = max / Math.max(w, h); if (!w || k >= 1) return t;
  const c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); const x = c.getContext('2d'); if (!x) return t; x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, c.height); t.source.data = c; t.needsUpdate = true; return t;
}
const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'alphaMap', 'emissiveMap'];
/** modelin dokuları ve türleri (kabartma mı, renk mi) */
const mapsOf = s => { const T = new Map(); s.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) for (const k of MAPS) if (m[k]) T.set(m[k], k == 'normalMap' ? 'kabartma' : 'renk'); }); return T; };
const load = (T, a) => { for (const [t, k] of T) { fit(t).anisotropy = a; send(t, k); } };
/** zemin karışımında ham x ve y ile okunan kabartmalar */
const HAM = /^(kum|cim|orman)_normal$/;
/** performans kipinde aynı dokuyu kullanan sade ağ yüklenir */
const LITE = /^(rusher|gunner|heavy|boss|eller|akm)$/;

/** taranmış kayaların alt yüzü fazla koyu geliyor */
const softenAO = (s, k) => s.traverse(o => { if (o.isMesh) o.material.aoMapIntensity = k; });
/** @param onProgress 0..1 */
export async function loadAssets(onProgress, anisotropy = 4) {
  let done = 0; const jobs = [], total = MODELS.length + Object.keys(TEX).length + 1, tick = () => onProgress?.(++done / total);
  for (const n of MODELS) jobs.push(json(`${DIR}${n}${LOW && LITE.test(n) ? '_p' : ''}.gltf.json`).then(j => loader.parseAsync(toGLB(j), DIR)).then(g => {
    load(mapsOf(g.scene), anisotropy); if (/^(kaya|kiyi)/.test(n)) softenAO(g.scene, .55); models[n] = g.scene; tick();
  }));
  for (const [n, srgb] of Object.entries(TEX)) jobs.push(new THREE.TextureLoader().loadAsync(`./assets/tex/${n}.webp`).then(t => {
    if (!n.startsWith('gok')) fit(t);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; if (n.startsWith('gok')) t.wrapT = THREE.ClampToEdgeWrapping; tex[n] = send(t, /^(gok|dalga|kopuk)/.test(n) ? 'ham' : HAM.test(n) ? 'duz' : /_normal$/.test(n) ? 'kabartma' : 'renk'); tick();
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
export async function loadPack(names, texs, onProgress, anisotropy = 4) {
  const want = new Set([...names, ...texs]); for (const [n, drop] of pack) if (!want.has(n)) { drop(); pack.delete(n); }
  let done = 0; const list = [...want].filter(n => !pack.has(n)), tick = () => onProgress?.(++done / list.length); if (!list.length) onProgress?.(1);
  await Promise.all(list.map(async n => {
    if (texs.includes(n)) { const t = fit(await new THREE.TextureLoader().loadAsync(SDIR + n + '.webp')); if (!/_(normal|orm)$/.test(n)) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; const gok = !n.startsWith('z_'); if (gok) t.wrapT = THREE.ClampToEdgeWrapping; tex[n] = send(t, gok ? 'ham' : /_normal$/.test(n) ? 'kabartma' : 'renk'); pack.set(n, () => { t.dispose(); delete tex[n]; }); }
    else {
      const j = await json(`${SDIR}${n}.gltf.json`), im = j.isik; delete j.isik; const g = await loader.parseAsync(toGLB(j), SDIR); models[n] = g.scene; if (im) { const x = await new THREE.TextureLoader().loadAsync('data:image/webp;base64,' + im); x.flipY = false; x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; send(x, 'ham'); g.scene.userData.isik = x; } const T = mapsOf(g.scene); load(T, anisotropy);
      pack.set(n, () => { for (const t of T.keys()) t.dispose(); models[n].userData.isik?.dispose(); models[n].traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); delete models[n]; });
    } tick();
  }));
}
/** modelin adlı ağının geometrisi ve malzemesi */
export const part = (model, name) => { let r; models[model].traverse(o => { if (o.isMesh && !r && (!name || o.name == name)) r = o; }); return r; };
