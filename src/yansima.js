/* Düzlemsel yansıma: sahne, su yüzeyine göre aynalanmış bir kamerayla yarı çözünürlükte bir kez daha çizilir; deniz ve su birikintileri bu resmi okur.
   Resimde derinlik de durur: birikinti ayna düzleminden biraz aşağıda ya da yukarıda olsa bile yansıyan nesnenin gerçek uzaklığı bulunur, dipler ayrılmaz */
import * as THREE from 'three';
import { view } from './gorus.js';

/** katmanlar: UFAK yansımada çizilmeyenler (ot, eldeki silah) · SIS sahneden sonra, derinliğe bakarak çizilen duman ve kıvılcım */
export const UFAK = 3, SIS = 4, YANS = 5; // YANS: yalnızca yansımada çizilen sade kopyalar
/** ışık ekleyen malzemeler: renk toplanır, saydamlık kanalına dokunulmaz (yansıma resminde hale, arkasını kapatan siyah bir kare olmasın) */
export const PARLA = { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor };
const bos = new THREE.DataTexture(new Uint8Array(4), 1, 1); bos.needsUpdate = true;
export const yansU = { yT: { value: bos }, yD: { value: bos }, yV: { value: new THREE.Matrix4() }, yI: { value: new THREE.Matrix4() }, yA: { value: 0 } };
/** P: yüzeydeki nokta, R: yansıma yönü, D: ilk uzaklık tahmini (m), lod: bulanıklık -> rgb (saydamlıkla çarpılmış), a: orada bir nesne var mı */
export const YANSI = `uniform sampler2D yT;uniform highp sampler2D yD;uniform highp mat4 yV,yI;uniform float yA;
vec4 yansi(vec3 P,vec3 R,float D,float lod){if(yA<=0.)return vec4(0.);vec2 q=vec2(.5);vec4 X=vec4(P,1.);
 for(int i=0;i<4;i++){vec4 c=yV*vec4(P+R*D,1.);if(c.w<=0.)return vec4(0.);q=c.xy/c.w*.5+.5;vec2 k=clamp(q,.002,.998);float z=textureLod(yD,k,0.).x;if(z>=1.){D=250.;X=vec4(P,1.);}else{X=yI*vec4(k*2.-1.,z*2.-1.,1.);X/=X.w;float d=clamp(dot(X.xyz-P,R),.2,250.);D=X.y<P.y+.02&&i<3?max(d,D)*1.5+.2:d;}} // yüzeyin altındaki kesişme sahtedir: ışın oradan ileri sürdürülür
 float ust=smoothstep(.0,.07,X.y-P.y+(D>200.?1.:0.)); // yüzeyin altında kalan parça (temel, döşeme altı) yansımaz
 vec2 e=smoothstep(vec2(-.02),vec2(.03),q)*smoothstep(vec2(1.02),vec2(.97),q);return textureLod(yT,clamp(q,.002,.998),lod)*(yA*e.x*e.y*ust);}
`;

/** Yansıma yarı çözünürlüktedir ve dalgayla bulanır: yakındaki ağır örnekler orada birkaç basamak sadesiyle çizilir. Örnek verisi (yer, renk, salınım) aslıyla ortaktır.
    @param V bir parçanın uzaklık basamakları (ayrıntılıdan sadeye)  @param n kaç basamak sade  @returns eklenecek ağlar */
export function aynaKopya(V, n) {
  if (V.length < 2) return []; return V.slice(0, -1).map((m, i) => {
    const k = V[Math.min(V.length - 1, i + n)], g = new THREE.BufferGeometry(); g.index = k.geometry.index; for (const a in k.geometry.attributes) g.attributes[a] = k.geometry.attributes[a]; for (const a of ['aF', 'aHit', 'aL', 'aD']) if (m.geometry.attributes[a]) g.attributes[a] = m.geometry.attributes[a]; g.boundingSphere = m.geometry.boundingSphere;
    const c = new THREE.InstancedMesh(g, k.material, 0); c.instanceMatrix = m.instanceMatrix; c.instanceColor = m.instanceColor; c.frustumCulled = false; c.receiveShadow = m.receiveShadow; c.renderOrder = m.renderOrder; c.layers.set(YANS); m.layers.set(UFAK);
    for (const a of ['count', 'visible']) Object.defineProperty(c, a, { get: () => m[a], set() {} }); return c;
  });
}
/** @param gizle yansımada çizilmeyecekler (gökyüzü kubbesi, deniz) */
export function createYansima(renderer, scene, camera, gizle) {
  const cam = new THREE.PerspectiveCamera(), rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), N = new THREE.Vector4(), Q = new THREE.Vector4(), VI = new THREE.Matrix4(), C0 = new THREE.Color(), eski = [];
  rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); rt.depthTexture.minFilter = rt.depthTexture.magFilter = THREE.NearestFilter; cam.matrixAutoUpdate = cam.matrixWorldAutoUpdate = false; cam.layers.enable(SIS); cam.layers.enable(YANS);
  return {
    rt, cam, resize(W, H) { rt.setSize(W >> 1, H >> 1); },
    /** @param h ayna düzleminin yüksekliği  @param k gücü 0..1 (0: çizilmez)  @param isin ısınma: gücü 0 olsa da çizilir, ekrandaki görüntüyü değiştirmez */
    ciz(h, k, isin) {
      yansU.yA.value = k; view.yans = k > 0; if (!(k > 0) && !isin) return false; const a = camera.matrixWorld.elements, b = cam.matrixWorld.elements;
      for (let i = 0; i < 16; i++) b[i] = a[i]; for (const i of [1, 9, 4, 6]) b[i] = -a[i]; b[13] = 2 * h - a[13]; cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); cam.projectionMatrix.copy(camera.projectionMatrix); cam.near = camera.near; cam.far = camera.far;
      /* yakın kesme düzlemi suyun yüzeyine yatırılır: suyun altındakiler resme girmez */
      VI.copy(cam.matrixWorld).transpose(); N.set(0, 1, 0, .03 - h).applyMatrix4(VI); const p = cam.projectionMatrix.elements; Q.set((Math.sign(N.x) + p[8]) / p[0], (Math.sign(N.y) + p[9]) / p[5], -1, (1 + p[10]) / p[14]); N.multiplyScalar(2 / N.dot(Q)); p[2] = N.x; p[6] = N.y; p[10] = N.z + 1; p[14] = N.w; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      yansU.yV.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); yansU.yI.value.copy(yansU.yV.value).invert();
      yansU.yA.value = 0; yansU.yT.value = yansU.yD.value = bos; gizle.forEach((o, i) => { eski[i] = o.visible; o.visible = false; }); renderer.getClearColor(C0); const al = renderer.getClearAlpha(); renderer.setClearColor(0, 0);
      try { renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, cam); } finally { renderer.setClearColor(C0, al); gizle.forEach((o, i) => { o.visible = eski[i]; }); }
      yansU.yT.value = rt.texture; yansU.yD.value = rt.depthTexture; yansU.yA.value = k; return true;
    },
  };
}
