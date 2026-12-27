/* Modelleri, dokuları ve hareket kliplerini yükler */
import { GRASS, TREE } from './uzakmal.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { LOW, MAXTEX } from './utils.js';
import { send, same } from './doku.js';
import { ahead, settled } from './lod.js';
import { boya, probe, texture, model, maps } from './havuz.js';

const MODELS = ['akm', 'pompali', 'akm_k', 'eller', 'rusher', 'gunner', 'heavy', 'boss', 'kaya1', 'kaya2', 'kulube', 'sandik1', 'sandik2', 'varil', 'egrelti', 'tup', 'cakil', 'dal', 'kutuk', 'agac', 'bitki', 'cali', 'kiyi', 'bomba', 'palmiye', ...(LOW ? [] : ['cimen'])];
const TEX = { gok0: 1, gok1: 1, gok2: 1, kum_renk: 1, kum_normal: 0, cim_renk: 1, cim_normal: 0, orman_renk: 1, orman_normal: 0, kabuk_renk: 1, kabuk_normal: 0, yaprak: 1, yaprak_normal: 0, kuru_yaprak: 1, ot: 1, dalga_normal: 0, kopuk: 0 };
export const models = {}, tex = {}, clips = {};

const DIR = './assets/models/';
// Sayfanın güvenlik ilkesi fetch(data:/blob:) isteklerini engelleyebilir: tamponlar isci.js içinde açılıp GLB'ye çevrilir
const loader = new GLTFLoader().register(p => { p.textureLoader = maps; return { name: 'img' }; });
const bytes = Uint8Array.fromBase64 ? s => Uint8Array.fromBase64(s) : s => { const b = atob(s), n = b.length, o = new Uint8Array(n); for (let i = 0; i < n; i++) o[i] = b.charCodeAt(i); return o; };
async function json(url) { const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); return r.json(); }

/** dokuyu seçilen kalitenin sınırına küçültür: ekran belleği her yarılamada dörtte bire iner */
function fit(t, max = MAXTEX) {
  const i = t.image, w = i?.width, h = i?.height, k = max / Math.max(w, h); if (!w || k >= 1) return t;
  const c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); const x = c.getContext('2d'); if (!x) return t; x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, c.width, c.height); t.source.data = c; t.needsUpdate = true; return t;
}
const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'alphaMap', 'emissiveMap'];
/** modelin dokuları ve türleri (kabartma mı, renk mi) */
const mapsOf = s => { const T = new Map(); s.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) for (const k of MAPS) if (m[k]) T.set(m[k], k == 'normalMap' ? 'kabartma' : 'renk'); }); return T; };
const load = (T, a) => { for (const [t, k] of T) { fit(t).anisotropy = a; send(t, k); } };
/** uzak kopyalar doku yüklenirken yardımcı iş parçacıklarında hazırlanır. rule: üçgen sayısı -> oranlar (island.js Tier, world.js finish ile aynı) */
const far = (s, rule) => { if (LOW) return; s.traverse(o => { const T = o.isMesh && !o.isSkinnedMesh && o.geometry.index ? o.geometry.index.count / 3 : 0; if (T * 3 > 2000) ahead(o.geometry, /^ot\d/.test(o.name) ? GRASS.slice(1) : rule(T, s)); }); };
/** uzak kopyası gerçekten kullanılan türler; listede olmayan gerekirse kurulumda hesaplanır */
const ISLE = /^(kulube|cimen|kiyi|sandik|varil|agac|egrelti|bitki|cali)/, ROAD = /^(torba|olu_cam|kutuk2|lamba2?|yikik1|lastik|vagon1|makara|bidon|araba2|kulube2|cam[12]|metro)$/;
const ADA = T => T > 5000 ? [.22, .05] : [.32, .07], sum = s => { let n = 0; s.traverse(o => { if (o.isMesh) n += (o.geometry.index?.count ?? 0) / 3; }); return n; }, YOL = (T, s) => { const t = sum(s); return t > 40000 ? TREE.slice(1) : t > 8000 ? [.22, .05] : [.4, .12]; };
/** zemin karışımında ham x ve y ile okunan kabartmalar */
const HAM = /^(kum|cim|orman)_normal$/;
/** performans kipinde aynı dokuyu kullanan sade ağ yüklenir */
const LITE = /^(rusher|gunner|heavy|boss|eller|akm|pompali)$/;

/** taranmış kayaların alt yüzü fazla koyu geliyor */
const softenAO = (s, k) => s.traverse(o => { if (o.isMesh) o.material.aoMapIntensity = k; });
/** @param onProgress 0..1  @param onModel her model yüklenince adıyla çağrılır */
export async function loadAssets(onProgress, anisotropy = 4, onModel) {
  await probe('./assets/ui/yer0-m.webp', same); let done = 0; const jobs = [], total = MODELS.length + Object.keys(TEX).length + 1, tick = () => onProgress?.(++done / total);
  for (const n of MODELS) jobs.push(model(`${DIR}${n}${LOW && LITE.test(n) ? '_p' : ''}.gltf.json`, loader, g => {
    load(mapsOf(g.scene), anisotropy); if (/^(kaya|kiyi)/.test(n)) softenAO(g.scene, .55); models[n] = g.scene; if (ISLE.test(n)) far(g.scene, ADA); onModel?.(n); tick();
  }));
  for (const [n, srgb] of Object.entries(TEX)) jobs.push(texture(`./assets/tex/${n}.webp`, t => {
    if (!n.startsWith('gok')) fit(t);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; if (n.startsWith('gok')) t.wrapT = THREE.ClampToEdgeWrapping; tex[n] = send(t, /^(gok|dalga|kopuk)/.test(n) ? 'ham' : HAM.test(n) ? 'duz' : /_normal$/.test(n) ? 'kabartma' : 'renk'); tick();
  }));
  jobs.push(json(DIR + 'hareketler.json').then(j => {
    const i16 = s => new Int16Array(bytes(s).buffer);
    for (const [n, c] of Object.entries(j.clips)) clips[n] = { T: c.T, n: c.n, q: Float32Array.from(i16(c.q), v => v / 32767), h: Float32Array.from(i16(c.h), v => v / 10000) };
    clips.bones = j.bones; tick();
  }));
  await Promise.all(jobs); await settled();
}
/** Hikâye mekânının model ve dokuları (assets/story): gerekince indirilir, mekân değişince kullanılmayanlar bellekten atılır */
const SDIR = './assets/story/', pack = new Map();
/** birlikte yüklenen küçük modeller, silahlar ordu başına, tek dosyada (blender/paket.py) */
const SILAH = { mp40: 'silah_al', kar98: 'silah_al', mg42: 'silah_al', type96: 'silah_ja', type99: 'silah_ja', type100: 'silah_ja', thompson: 'silah_abd', m1897: 'silah_abd', sten: 'silah_ing', enfield: 'silah_ing', ppsh: 'silah_sov', mosin: 'silah_sov', cam1: 'cam', cam2: 'cam' };
/** kal'da olmayan paketleri bellekten atar. @returns atılanların adları */
export function dropPack(kal) { const l = []; for (const [n, drop] of pack) if (!kal.has(n)) { drop(); pack.delete(n); l.push(n); } return l; }
const adres = n => SDIR + (/^(z_|gok|kargok)/.test(n) ? n + '.webp' : (SILAH[n] ?? n) + (SILAH[n] ? '.json' : '.gltf.json')), ondeki = new Set();
/** dosyaları tarayıcının önbelleğine indirir: bölge değişirken ağ beklenmez */
export function prefetch(names) { for (const n of names) if (!pack.has(n) && !ondeki.has(n)) { ondeki.add(n); fetch(adres(n), { priority: 'low' }).then(r => r.arrayBuffer()).catch(() => ondeki.delete(n)); } }
export async function loadPack(names, texs, onProgress, anisotropy = 4) {
  const want = new Set([...names, ...texs]); for (const [n, drop] of pack) if (!want.has(n)) { drop(); pack.delete(n); }
  let done = 0; const list = [...want].filter(n => !pack.has(n)), tick = () => onProgress?.(++done / list.length); if (!list.length) onProgress?.(1);
  await Promise.all(list.map(async n => {
    if (texs.includes(n)) { await texture(SDIR + n + '.webp', t => { fit(t); if (!/_(normal|orm)$/.test(n)) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = anisotropy; const gok = !n.startsWith('z_'); if (gok) t.wrapT = THREE.ClampToEdgeWrapping; tex[n] = send(t, gok ? 'ham' : /_normal$/.test(n) ? 'kabartma' : 'renk'); pack.set(n, () => { t.dispose(); delete tex[n]; }); }); }
    else await model(SDIR + (boya(n.split(/_p|:/)[0].replace('kollar', 'kol'), n.split(':')[1]), /^(?!al|ja|kollar)\w+_p$/.test(n) ? 'silah_p.json#' + n.slice(0, -2) : SILAH[n] ? `${SILAH[n]}.json#${n}` : n.split(':')[0] + '.gltf.json'), loader, async (g, im) => {
      const k = n.split(':')[0]; models[k] = g.scene; if (im) { const u = URL.createObjectURL(im), x = await new THREE.TextureLoader().loadAsync(u); URL.revokeObjectURL(u); x.flipY = false; x.generateMipmaps = false; x.minFilter = THREE.LinearFilter; send(x, 'ham'); g.scene.userData.isik = x; } const T = mapsOf(g.scene); load(T, anisotropy); if (ROAD.test(n)) far(g.scene, YOL);
      pack.set(n, () => { for (const t of T.keys()) t.dispose(); models[k].userData.isik?.dispose(); models[k].traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); delete models[k]; });
    }); tick();
  })); await settled();
}
/** modelin adlı ağının geometrisi ve malzemesi */
export const part = (model, name) => { let r; models[model].traverse(o => { if (o.isMesh && !r && (!name || o.name == name)) r = o; }); return r; };
