// Uzak kopyaların hafif malzemesi: yaprak ve çimen bir pikselin altına inince seçilmeyen hesaplar yapılmaz.
// Yüzey kabartması yok; pürüzlülük dokunun ortalaması; gölge kenarı 16 yerine 4 örnekle yumuşatılır.
import * as THREE from 'three';
const memo = new WeakMap(), memo0 = new WeakMap();
const TEK = '#define TEK_OKUMA\n#include <shadowmap_pars_fragment>'; // golge.js: 4×4 yerine 2×2 hücre
/** Otların uzaklık basamakları (kalan üçgen oranı) ve geçiş uzaklıkları (m) */
export const GRASS = [1, .5, .16, .06, .025], GRASS_AT = [4, 9, 16, 26];
/** Ağaçların basamakları ve geçiş uzaklıkları (ağacın boyu cinsinden) */
export const TREE = [1, .5, .22, .08, .025], TREE_AT = [1.6, 3, 5, 8.5];
/** Çizim sırası: önce öndeki yapraklar, sonra uzak basamaklar, zemin ve gökyüzü. Örtülen pikselin rengi hiç hesaplanmaz, görüntü aynı kalır */
export const ORDER = { gun: -.5, leaf: i => .1 + i * .1, land: .6, sky: .9 };
/** Yakındaki yaprak: kabartması ve parlaması tam, yalnızca gölge süzgeci hafif (yaprak üstünde birkaç santimlik kenar yumuşaklığı ayırt edilmez) */
export function near(mat) {
  if (!mat.isMeshStandardMaterial || !mat.alphaToCoverage) return mat; let c = memo0.get(mat); if (c) return fresh(c, mat); memo0.set(mat, c = mat.clone());
  c.userData = { key: mat.customProgramCacheKey() }; c.onBeforeCompile = (s, r) => { mat.onBeforeCompile(s, r); s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', TEK); }; c.customProgramCacheKey = () => mat.customProgramCacheKey() + 'n'; return c;
}
const fresh = (c, mat) => { if (c.userData.key != mat.customProgramCacheKey()) { c.userData.key = mat.customProgramCacheKey(); c.needsUpdate = true; } return c; };
/** @returns aynı görünen, daha ucuz malzeme (her malzeme için bir tane) */
export function lite(mat) {
  if (!mat.isMeshStandardMaterial) return mat; let c = memo.get(mat); if (c) return fresh(c, mat);
  memo.set(mat, c = mat.clone()); if (mat.alphaToCoverage) { c.normalMap = c.metalnessMap = null; c.metalness = 0; if (c.roughnessMap) { c.roughnessMap = null; c.roughness = .57; /* dokunun yaprak ortalaması */ } } // gövdenin kabartması kalır
  c.userData = { key: mat.customProgramCacheKey() }; c.onBeforeCompile = (s, r) => { mat.onBeforeCompile(s, r); s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', TEK); }; c.customProgramCacheKey = () => mat.customProgramCacheKey() + 'u'; return c;
}
