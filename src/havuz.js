/* Yükleme havuzu: indirme, model açma ve doku çözme işlerini yardımcı iş parçacıklarına dağıtır. İş parçacığı kurulamazsa aynı işler burada yapılır */
import * as THREE from 'three';
import { JOB } from './isci.js';
import src from './isci.js?worker&url';

const N = Math.min(6, Math.max(2, (navigator.hardwareConcurrency || 4) - 1)), wait = new Map(), team = []; let id = 0, turn = 0;
function hire(w) {
  return new Promise((ok, no) => { const t = setTimeout(no, 4000); w.onerror = e => { e.preventDefault?.(); clearTimeout(t); no(); }; w.onmessage = ({ data }) => {
    if (data === 0) { clearTimeout(t); return ok(w); } const [i, r, err] = data, p = wait.get(i); wait.delete(i); err ? p?.[1](Error(err)) : p?.[0](r); }; });
}
const ready = (async () => {
  const crew = async mk => { team.push(await hire(mk())); while (team.length < N) team.push(mk()); for (const w of team.slice(1)) hire(w).catch(() => {}); stat.n = team.length; };
  try { await crew(() => new Worker(src, { type: 'module' })); } catch (e) { // korumalı çerçevede dosyadan kurulamayabilir: kodu belleğe alıp dene
    try { const u = URL.createObjectURL(new Blob([await (await fetch(src)).text()], { type: 'text/javascript' })); await crew(() => new Worker(u)); } catch (e) { team.length = 0; }
  }
})();
export const stat = { n: 0, bmp: false };
/** @param key aynı anahtarlı işler aynı iş parçacığına gider */
const home = new Map();
export async function run(job, key, ...a) {
  await ready; if (!team.length) return JOB[job](key, ...a); let w = home.get(key); if (!w) home.set(key, w = team[turn++ % team.length]);
  return new Promise((ok, no) => { const i = ++id; wait.set(i, [ok, no]); w.postMessage([i, job, [key, ...a]]); if (job == 'coz' || job == 'sade') setTimeout(() => { if (wait.delete(i)) no(Error(job)); }, 20000); }); // yanıt gelmezse iş burada yapılır
}
export const abs = u => new URL(u, document.baseURI).href;
const image = url => new Promise((ok, no) => { const i = new Image(); i.crossOrigin = 'anonymous'; i.onload = () => ok(i); i.onerror = () => no(Error(url)); i.src = url; });

/* çözülmüş ama ekran kartına geçmemiş dokuların bellekteki toplamı sınırlı tutulur */
const BUDGET = 320 * 2 ** 20, line = []; let held = 0;
const next = () => { while (line.length && (!held || held + line[0][0] <= BUDGET)) { const [n, ok] = line.shift(); held += n; ok(); } };
export const lock = n => new Promise(ok => { line.push([n, ok]); next(); }), free = n => { held -= n; next(); };

const heads = new Map(), fetchMap = url => stat.bmp ? run('al', url).then(h => { heads.set(url, h); return h; }).catch(() => null) : null;
/** çözülmüş resim; adı (dosya adı) üstünde kalır */
export async function picture(url, flip) { const im = await cozum(url, flip); im.ad = url.slice(url.lastIndexOf('/') + 1).replace(/\.webp.*/, ''); return im; }
async function cozum(url, flip) { if (stat.bmp) { const h = heads.get(url); if (h && !h.alpha) try { return await run('coz', url, flip); } catch (e) {} } return image(url); }
const size = h => h && !h.alpha ? h.w * h.h * 4 : 0;

/** İki çözme yolu aynı pikselleri veriyor mu: vermiyorsa (tarayıcı renkleri değiştiriyorsa) eski yol kullanılır
    @param same (resim, bitmap) => aynı mı */
export async function probe(url, same) {
  url = abs(url); try { const [h, i] = await Promise.all([run('al', url), image(url)]); if (!h || h.alpha) return; const a = await Promise.race([run('coz', url, true), new Promise((_, no) => setTimeout(no, 3000))]); stat.bmp = same(i, a); a.close(); } catch (e) { stat.bmp = false; }
}
/** dokuyu yükler; use(doku) ekran kartına gönderir @param flip resim baş aşağı çevrilir (three.js'in olağan düzeni) */
export async function texture(url, use, flip = true) {
  url = abs(url); const h = await fetchMap(url), n = size(h); await lock(n); try { const im = await picture(url, flip), t = new THREE.Texture(im); t.flipY = flip && !(im instanceof ImageBitmap); t.needsUpdate = true; return use(t); } finally { free(n); }
}
/** ad:renk istenen modelde renk dokusunun yerine geçen dosya (…_renk.webp -> …_renk_<renk>.webp) */
const takas = new Map(), sw = u => { const m = /([^/]+)_renk\.webp$/.exec(u), r = m && takas.get(m[1]); return r ? u.replace('_renk.webp', `_renk_${r}.webp`) : u; };
export const boya = (ad, renk) => takas.set(ad, renk);
/** modeli yükler; use(gltf, ışık haritası) dokularını ekran kartına gönderir */
export async function model(url, loader, use) {
  url = abs(url); const { glb, maps, isik } = await run('model', url), dir = url.slice(0, url.lastIndexOf('/') + 1), n = (await Promise.all([...new Set(maps)].map(m => fetchMap(sw(dir + m))))).reduce((a, h) => a + size(h), 0);
  await lock(n); try { const g = await loader.parseAsync(glb, dir); await basamakAc(g); return await use(g, isik); } finally { free(n); }
}
/** dosyadaki hazır uzaklık basamakları (blender/basamak_yaz.py): erişimci numaraları -> üçgen listeleri (lod.js) */
async function basamakAc(g) { const L = []; g.scene.traverse(o => { const u = o.geometry?.userData; if (Array.isArray(u?.bas)) { const b = u.bas; u.bas = null; L.push(Promise.all(b.map(async ([e, i]) => [e, (await g.parser.getDependency('accessor', i)).array])).then(l => { u.bas = { n: o.geometry.index.count, v: o.geometry.attributes.position.count, L: l }; })); } }); await Promise.all(L); }
/** GLTFLoader'ın doku yükleyicisi */
export const maps = { isImageBitmapLoader: true, load(url, ok, _, no) { picture(sw(url), false).then(ok, no); }, setCrossOrigin() { return this; }, setRequestHeader() { return this; } };
