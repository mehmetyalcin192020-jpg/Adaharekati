/* Yüzey altı saçılma: tene ve kara giren ışık içeride dağılıp komşu noktadan çıkar. Aydınlıktan gölgeye dönen yerde tende kızıl, karda mavimsi yumuşak bir geçiş bırakır; ince yerden (parmak, kulak) arkadan gelen ışık sızar */
import * as THREE from 'three';
const CH = THREE.ShaderChunk;
/** @param s derlenen gölgelendirici  @param gen saçılma genişliği (kırmızı, yeşil, mavi)  @param sizma arkadan sızan ışığın rengi  @param ek ışık başına eklenecek kod.  sacM (0..1): yüzeyin ne kadarının saçtığı */
export function sacilma(s, gen, sizma, ek = '') {
  s.fragmentShader = 'float sacM=0.;\n' + s.fragmentShader.replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>
void RE_Direct_Sac(const in IncidentLight L,const in vec3 P,const in vec3 N,const in vec3 V,const in vec3 cN,const in PhysicalMaterial m,inout ReflectedLight r){
 RE_Direct_Physical(L,P,N,V,cN,m,r);if(sacM<=0.)return;float nl=dot(N,L.direction);const vec3 w=vec3(${gen});
 vec3 k=max(clamp((nl+w)/(1.+w),0.,1.)-clamp(nl,0.,1.),0.)+vec3(${sizma})*(clamp(-nl+.25,0.,1.)*pow(clamp(dot(V,-L.direction),0.,1.),3.));
 r.directDiffuse+=L.color*k*m.diffuseColor*(sacM*RECIPROCAL_PI);${ek}}
#undef RE_Direct
#define RE_Direct RE_Direct_Sac`).replace('#include <lights_fragment_begin>', CH.lights_fragment_begin.replaceAll('directLight.direction ) > 0.', 'directLight.direction ) > -.5'));
}
/** ten maskesi: rengi kırmızıya kayan açık yerler (kumaş, deri ve saç dışarıda kalır) */
export const TEN = 'sacM=smoothstep(.76,.62,diffuseColor.g/max(diffuseColor.r,1e-3))*smoothstep(.05,.13,diffuseColor.r);';
export const tenli = s => sacilma(s, '.42,.17,.10', '.55,.12,.05');
/** oyuncunun çıplak kolları */
export function kolTeni(mat) { if (mat.userData.ten) return; mat.userData.ten = true; mat.onBeforeCompile = s => { tenli(s); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n' + TEN); }; mat.customProgramCacheKey = () => 'kolten'; mat.needsUpdate = true; }
