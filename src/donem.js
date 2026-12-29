/* Dönem: hangi mekânda kim, hangi silah ve üniformayla savaşır. Adalarda çağdaş askerler, hikâyede ikinci dünya savaşı orduları */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { models } from './assets.js';
import { arm } from './state.js';
import { birlesik } from './lod.js';

/** Düşman orduları: her tür tek modelden kurulur (ek_* düğümleri teçhizat takımı ve başlık), renk: iklime göre giysi dokusu */
const AL = { model: 'al', takim: { rusher: ['a', 'migfer'], gunner: ['b', 'migfer'], heavy: ['c', 'migfer'], boss: ['d', 'subay'] }, silah: { rusher: 'mp40', gunner: 'kar98', heavy: 'mg42', boss: 'mp40' } };
const JA = { model: 'ja', takim: { rusher: ['a', 'kep'], gunner: ['b', 'migfer'], heavy: ['c', 'migfer'], boss: ['b', 'kep'] }, silah: { rusher: 'type100', gunner: 'type99', heavy: 'type96', boss: 'type100' } };
export const DUSMAN = { al: AL, alcol: { ...AL, renk: 'af', takim: { ...AL.takim, rusher: ['a', 'kep'] } }, alkis: { ...AL, renk: 'ki' }, ja: JA };
/** Oyuncunun ordusu: kol rengi ve iki silah */
export const ORDU = {
  abd: { kol: 'abd', silah: ['thompson', 'm1897'] }, ing: { kol: 'ing', silah: ['sten', 'enfield'] }, komando: { kol: 'ing', silah: ['thompson', 'enfield'] },
  hint: { kol: 'col', silah: ['thompson', 'enfield'] }, sas: { kol: 'col', silah: ['thompson', 'enfield'] }, sov: { kol: 'sov', silah: ['ppsh', 'mosin'] },
};
/** düşman silahları: namlu ucu, ses, atış düzeni (t: hasar, r: tactics.js ROLE değişiklikleri) */
export const ELDE = {
  akm_k: { uc: [0, .003, -.68] },
  mp40: { uc: [0, .014, -.49], ses: 'tabanca', t: { dmg: 2.6 }, r: { burst: [3, 5], gap: .125 } }, kar98: { uc: [0, .018, -.745], ses: 'tufek', t: { dmg: 9 }, r: { burst: [1, 2], gap: 1.05 } }, mg42: { uc: [0, .018, -.70], ses: 'makineli', t: { dmg: 2.6 }, r: { burst: [9, 14], gap: .09 } },
  type100: { uc: [0, .018, -.50], ses: 'tabanca', t: { dmg: 2.6 }, r: { burst: [3, 5], gap: .13 } }, type99: { uc: [0, .018, -.755], ses: 'tufek', t: { dmg: 9 }, r: { burst: [1, 2], gap: 1.05 } }, type96: { uc: [0, .018, -.68], ses: 'makineli', t: { dmg: 3.2 }, r: { burst: [6, 9], gap: .15 } },
};
const TUR = ['rusher', 'gunner', 'heavy', 'boss'];
/** o anki düşman takımı: tür -> model anahtarı ve silahı */
export const KILIK = { ad: 'ada', model: Object.fromEntries(TUR.map(t => [t, t])), silah: Object.fromEntries(TUR.map(t => [t, 'akm_k'])) };
const ADA = { ad: 'ada', model: { ...KILIK.model }, silah: { ...KILIK.silah } };

/** mekânın gerektirdiği modeller (hafif kipte askerlerin sade ağı) */
export const packOf = (L, low) => { const d = DUSMAN[L.dusman], o = ORDU[L.ordu], p = low ? '_p' : ''; return [d.model + p + (d.renk ? ':' + d.renk : ''), ...new Set(Object.values(d.silah).map(s => s + p)), ...o.silah.map(s => s + p), 'kollar' + p + ':' + o.kol]; };

/** iç içe dizilmiş köşe verisini birleştirilebilir dizilere ayırır (dört baytlık adımla) */
function ayir(g) {
  const n = new THREE.BufferGeometry(); n.setIndex(g.index);
  for (const k in g.attributes) { const a = g.attributes[k]; if (!a.isInterleavedBufferAttribute) { n.setAttribute(k, a); continue; } const w = a.itemSize * a.array.BYTES_PER_ELEMENT % 4 ? 4 : a.itemSize, r = new a.array.constructor(a.count * w), { stride } = a.data; for (let i = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) r[i * w + j] = a.array[i * stride + a.offset + j]; n.setAttribute(k, new THREE.BufferAttribute(r, w, a.normalized)); }
  return n;
}
/** tek modelden dört tür: gövde ağı ile teçhizat takımı birleşir, başlık ayrı ağ olarak kalır */
function kur(src, key, [tk, bas]) {
  const g = src.clone(), old = []; let govde, ek, hat; src.traverse(o => { if (!o.isSkinnedMesh) return; if (o.name == 'govde') govde = o; if (o.name == 'ek_' + tk) ek = o; if (o.name == bas || o.name == 'ek_' + bas) hat = o; });
  const B = {}; g.traverse(o => { if (o.isBone) B[o.name] = o; if (o.isSkinnedMesh) old.push(o); }); const geo = birlesik(mergeGeometries([ayir(govde.geometry), ayir(ek.geometry)]), govde.geometry, ek.geometry);
  for (const o of old) {
    const n = o.name; if (n != 'govde' && n != hat.name && /^(ek_|migfer)/.test(n)) { o.removeFromParent(); continue; }
    const m0 = src.getObjectByName(n); o.skeleton = new THREE.Skeleton(m0.skeleton.bones.map(b => B[b.name]), m0.skeleton.boneInverses); o.bindMatrix.copy(m0.bindMatrix); o.bindMatrixInverse.copy(m0.bindMatrixInverse);
    if (n == 'govde') o.geometry = geo; else if (n == hat.name) { o.name = 'migfer'; o.userData.kumas = bas != 'migfer'; }
  }
  models[key] = g; return geo;
}
let set = null;
/** mekânın ordularını hazırlar; paket yüklendikten sonra çağrılır */
export function kusan(L, low) {
  const d = DUSMAN[L.dusman], p = low ? '_p' : '', src = models[d.model + p], ad = d.model + p + (d.renk ?? '') + JSON.stringify(d.takim); if (set?.src != src || set.ad != ad) { birak(); set = { src, ad, geo: TUR.map(t => kur(src, 'ww_' + t, d.takim[t])) }; }
  KILIK.ad = ad; for (const t of TUR) { KILIK.model[t] = 'ww_' + t; KILIK.silah[t] = d.silah[t]; if (p) models[d.silah[t]] = models[d.silah[t] + p]; }
  arm(...ORDU[L.ordu].silah); return ad;
}
const temizle = []; /** @param f takım değişince çağrılır: türe göre tutulan önbellekler silinir */
export const onBirak = f => temizle.push(f);
function birak() { if (!set) return; set.geo.forEach(g => g.dispose()); for (const t of TUR) delete models['ww_' + t]; temizle.forEach(f => f('ww_')); set = null; }
/** adalar: çağdaş askerler, AKM ve pompalı */
export function adaKiligi() { KILIK.ad = 'ada'; Object.assign(KILIK.model, ADA.model); Object.assign(KILIK.silah, ADA.silah); arm('akm', 'pompali'); }
