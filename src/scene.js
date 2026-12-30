/* Çizici, kamera, ışıklar, gökyüzü ve görüntü işleme */
import * as THREE from 'three';
import { createPost } from './post.js';
import { LOW } from './utils.js';
import { tex } from './assets.js';
import { G } from './state.js';
import { createShadow, info, STAT } from './golge.js';
import { look, view } from './gorus.js';
import { tak, cikar } from './lod.js';
import { ORDER } from './uzakmal.js';
import { initTextures } from './doku.js';
import { createYansima, SIS, UFAK } from './yansima.js';

/* ---------- çizici ve kalite ---------- */
export { LOW };
export const renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance', stencil: false });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
initTextures(renderer); renderer.info.autoReset = false; renderer.debug.checkShaderErrors = import.meta.env.DEV; // derlemeyi bekletmesin renderer.toneMapping = THREE.NoToneMapping; // ton eşleme son geçişte yapılır
document.body.prepend(renderer.domElement);
export const scene = new THREE.Scene(); scene.matrixWorldAutoUpdate = false; // render() bir kez günceller
export const camera = new THREE.PerspectiveCamera(75, 1, .04, 900);
camera.rotation.order = 'YXZ'; scene.add(camera); camera.layers.enable(UFAK); if (LOW) camera.layers.enable(SIS);

export const post = createPost(renderer, scene, camera, LOW), grade = post.grade;
let ratio = Math.min(devicePixelRatio, LOW ? 1.25 : 1.5), scale = 1;
function resize() { const w = innerWidth, h = innerHeight; renderer.setPixelRatio(ratio * scale); renderer.setSize(w, h); post.resize(w, h, ratio * scale); view.h = renderer.domElement.height * (LOW ? .6 : 1.5); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

/* yalnızca Performans kipinde: kare süresi uzarsa önce çözünürlüğü, sonra parlamayı kısar. Yüksek kalitede görüntüden hiç ödün verilmez */
let still = false; // güneşsiz mekân: gölge haritası çizilmez
let acc = 0, cnt = 0;
export function adapt(ms) {
  if (!LOW || ms > 120) return; acc += ms; if (++cnt < 90) return; const avg = acc / cnt, S = post.S; acc = cnt = 0; if (avg <= 23) return;
  if (scale > .8) { scale = Math.max(.72, scale * .86); resize(); }
  else if (S.rays) S.rays = false; else if (S.ao) S.ao = false;
  else if (scale > .6) { scale = Math.max(.6, scale * .86); resize(); } else if (avg > 30) S.bloom = false;
}
/** duman, kıvılcım: sahnenin derinliği bilinince ayrı çizilir */
export const sisler = p => { p.layers.set(SIS); if (!LOW) post.sis = p; }; export const derin = post.derin, derinP = post.proj;
/** hareket bulanıklığı açık mı */
export const bulanik = v => { if (v != null) post.S.bulanik = v && !LOW; return post.S.bulanik; };
/* ayna düzlemi: birikinti varsa durduğu zemin (deniz ondan alçaktadır, aynı resmi okur), yoksa ve su görünüyorsa suyun yüzeyi */
export const ayna = { su: false, h: 0, k: 0, /** ısınma: true ya da yalnızca hazırlanan bölgenin grubu */ isin: null }; let yans = null, yh = 0, eskiT = 0;
/** @param gizle yansımaya girmeyen nesneler */
export function yansimaKur(gizle) { if (LOW) return; yans = createYansima(renderer, scene, camera, [dome, ...gizle]); ayna.yans = yans; post.yansi = (W, H) => yans.resize(W, H); resize(); }
/* en yakın lambalar: hacimsel ışık */
const adaylar = []; let lambaK = 0;
function lambalar() {
  const V = post.vol, S = G.story, c = camera.position; if (--lambaK < 0) { lambaK = 12; adaylar.length = 0; if (S) for (const Y of [S.W, S.B]) for (const q of Y?.lamps ?? []) { const d = Math.hypot(q.x - c.x, (q.y - c.y) * 1.6, q.z - c.z); if (d < 30) { q.vd = d; adaylar.push(q); } } adaylar.sort((a, b) => a.vd - b.vd); }
  for (let i = 0; i < 6; i++) { const q = adaylar[i], p = V.lp.value[i]; if (!q) { p.w = 0; continue; } VT.set(q.x, q.y, q.z).applyMatrix4(camera.matrixWorldInverse); const d = VT.length(), son = adaylar[6]?.vd ?? 30, k = THREE.MathUtils.clamp((Math.min(30, son) - d) / 5, 0, 1); p.set(VT.x, VT.y, VT.z, k > 0 ? 3.4 : 0); V.lc.value[i].set(q.c.r, q.c.g, q.c.b).multiplyScalar(k * .0042 * V.yog.value); }
}
const VT = new THREE.Vector3(), sakli = [];
/* Yansıma ayrı biçimde bir resme çizilir: ekran kartı aynı malzemeleri onun için yeniden hazırlar. Yüklemede yapılmazsa bölümün ilk karesinde görüntü donar */
function aynaIsit() {
  sakli.length = 0; if (ayna.isin.isObject3D) for (const o of scene.children) if (o.isGroup && o.visible && o != ayna.isin) { o.visible = false; sakli.push(o); }
  shadow.atla(true); try { yans.ciz(yh, ayna.k, true); } finally { for (const o of sakli) o.visible = true; renderer.setRenderTarget(null); }
}
/** @param hurt düşük can solgunluğu 0..1  @param hit yeni yenen darbenin sarsıntısı 0..1 */
export function render(time, hurt, hit = 0) {
  grade.time.value = time; grade.hurt.value = hurt; grade.hit.value = hit; cloud.x = time * .011; cloud.y = time * .006;
  scene.updateMatrixWorld(); shadow.movers(); renderer.info.reset(); tak(camera, view.h / 2 / Math.tan(camera.fov * Math.PI / 360) * camera.zoom); const dt = Math.max(0, time - eskiT); eskiT = time;
  try {
    let ilk = false; if (yans) { ayna.bak?.(renderer); const S = G.story, bir = S && !S.icerde && S.L.ground?.puddle > 0, h = bir ? S.W.ground(camera.position.x, camera.position.z) + .02 : ayna.su ? ayna.h : null; if (h != null) yh = h; ayna.k = h == null ? Math.max(0, ayna.k - dt * 4) : Math.min(1, ayna.k + dt * 4); ilk = yans.ciz(yh, ayna.k); }
    if (!LOW) { const V = post.vol; V.yog.value = (S2 => S2?.icerde ? 2.4 : 1)(G.story); V.time.value = time; V.sh.value = shadow.live.texture; V.sm.value.copy(sun.shadow.matrix); lambalar(); }
    shadow.atla(ilk); post.render(sunDir, dt); if (ayna.isin && yans && !ilk) aynaIsit();
  } finally { shadow.atla(false); cikar(); } info.tri = renderer.info.render.triangles; info.calls = renderer.info.render.calls;
}

/* ---------- bulut gölgeleri: bütün ışık alan malzemelerin güneş ışığını yavaşça dolaşan lekelerle kısar ---------- */
const cloud = { x: 0, y: 0, z: 0 }, CH = THREE.ShaderChunk; // z: koyuluk
for (const n of ['physical', 'lambert', 'phong']) THREE.ShaderLib[n].uniforms.cloud = { value: cloud }; // düz nesne kopyalanmaz: tüm malzemeler aynısını görür
CH.lights_pars_begin = `uniform vec3 cloud;
float clH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float clN(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(clH(i),clH(i+vec2(1.,0.)),f.x),mix(clH(i+vec2(0.,1.)),clH(i+1.),f.x),f.y);}
float clShade(vec3 v){if(cloud.z<=0.)return 1.;vec3 w=cameraPosition+(vec4(-v,0.)*viewMatrix).xyz;vec2 p=w.xz*.024+cloud.xy;return 1.-cloud.z*smoothstep(.46,.72,clN(p)*.68+clN(p*2.3+7.)*.32);}
` + CH.lights_pars_begin;
/* Işığa sırtı dönük ya da ışığı sönük yüzeyde sonuç sıfırdır: gölge, bulut ve yansıma hesabı atlanır (görüntü aynı kalır) */
{
  const RE = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );', part = (a, b) => { const c = CH.lights_fragment_begin, i = c.indexOf(a), j = c.indexOf(b, i); return [c.slice(0, i), c.slice(i, j), c.slice(j)]; };
  let [a, m, z] = part('getPointLightInfo( pointLight', '#pragma unroll_loop_end'); CH.lights_fragment_begin = a + 'if ( pointLight.color.r + pointLight.color.g + pointLight.color.b > 0. ) {\n' + m.replace(RE, 'if ( directLight.visible && dot( geometryNormal, directLight.direction ) > 0. ) ' + RE + '\n}') + z;
  [a, m, z] = part('getDirectionalLightInfo( directionalLight', '#pragma unroll_loop_end'); CH.lights_fragment_begin = a + m.replace('getDirectionalLightInfo( directionalLight, directLight );', '$&\nif ( dot( geometryNormal, directLight.direction ) > 0. && directLight.color.r + directLight.color.g + directLight.color.b > 0. ) {').replace(RE, 'if ( directLight.color.r + directLight.color.g + directLight.color.b > 0. ) { directLight.color *= clShade( vViewPosition ); ' + RE + ' }\n}') + z;
}

/* ---------- ışık ---------- */
export const hemi = new THREE.HemisphereLight(0xffffff, 0x665533, .25); scene.add(hemi);
export const sun = new THREE.DirectionalLight(0xffffff, 3); const SH = LOW ? 33 : 39, KAY = 3; // pencerenin yarısı ve kayma payı: görülen gölge alanı 30 / 36 m
sun.castShadow = true; sun.shadow.mapSize.setScalar(LOW ? 1690 : 3328);
Object.assign(sun.shadow.camera, { left: -SH, right: SH, top: SH, bottom: -SH, near: 1, far: 170 });
sun.shadow.bias = -.0004; sun.shadow.normalBias = .035; sun.shadow.radius = 2.2; scene.add(sun, sun.target);
export const sunDir = new THREE.Vector3(0, 1, 0), sunColor = new THREE.Color();
export const shadow = createShadow(renderer, scene, camera, sun, SH, KAY, () => still);
/** durağan gölge verenlerden biri değişti (tüp patladı, mekân kuruldu) */
export const shadowDirty = () => shadow.touch();
export const casting = m => { m.castShadow = true; m.layers.enable(STAT); return m; };
/** gölge alanı oyuncuyu izler */
export function followSun() {
  const k = (SH - KAY) * .55, W = G.story?.W, y = camera.rotation.y; if (still) return;
  shadow.follow(sunDir, -Math.sin(y) * k, -Math.cos(y) * k, W ? camera.position.y - 1.7 : 0, W ? G.story.casters : G.casters, W ? G.story.gruplar : G.world ? [G.world] : [], !!W && G.story.oynak);
}
export { look };

/* ---------- gökyüzü ---------- */
export const skyU = { sky: { value: null }, rot: { value: 0 }, gain: { value: 1 }, tint: { value: new THREE.Color(1, 1, 1) }, haze: { value: new THREE.Color() }, sunD: { value: sunDir }, sunC: { value: new THREE.Color() }, disc: { value: 1 } };
/** Fotoğraf gökyüzü: yarım küre dokusu, y/(1-y) ile yüksek aralığa açılır */
export const SKY = `uniform sampler2D sky;uniform float rot,gain;uniform vec3 tint,haze,sunD,sunC;
vec3 skyAt(vec3 d,float bias){float e=asin(clamp(d.y,-1.,1.))/1.5707963;vec2 u=vec2(fract(atan(d.z,d.x)/6.2831853+rot),clamp(e,.004,.996));
 vec3 y=textureGrad(sky,u,vec2(bias/4096.,0.),vec2(0.,bias/1024.)).rgb;vec3 c=min(y/(1.004-y),12.)*gain*tint;return mix(haze,c,smoothstep(-.005,.16,d.y));}`;
export const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU, vertexShader: 'varying vec3 p;void main(){p=(modelMatrix*vec4(position,0.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `${SKY}uniform float disc;varying vec3 p;void main(){vec3 d=normalize(p);vec3 c=skyAt(d,1.);float s=max(dot(d,sunD),0.);c+=sunC*disc*(smoothstep(.99965,.9999,s)*14.+pow(s,700.)*1.1+pow(s,40.)*.12);gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}`,
});
const dome = new THREE.Mesh(new THREE.SphereGeometry(700, 48, 24), skyMat); dome.frustumCulled = false; dome.renderOrder = ORDER.sky; dome.onBeforeRender = (r, s, c) => { dome.position.setFromMatrixPosition(c.matrixWorld); dome.updateMatrixWorld(); dome.modelViewMatrix.multiplyMatrices(c.matrixWorldInverse, dome.matrixWorld); };
scene.add(dome);

/* gökyüzünden çevre ışığı */
const pmrem = new THREE.PMREMGenerator(renderer), envScene = new THREE.Scene(); let envRT;
const envGround = new THREE.Mesh(new THREE.CircleGeometry(90, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ fog: false })); envGround.position.y = -5;
envScene.add(new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), skyMat), envGround);

/* Çevre haritası üreticisi her kurulumda bir arka plan malzemesi açıp atar, gölgelendiricisi de her seferinde yeniden derlenirdi. Aynısını kullanan bu kutu bir kez çizilir ve durur: program bellekte kalır */
let arkaP; function arkaTut() { if (arkaP) return; arkaP = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshBasicMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false })); const t = new THREE.WebGLRenderTarget(1, 1), e = renderer.getRenderTarget(); renderer.setRenderTarget(t); renderer.render(arkaP, camera); renderer.setRenderTarget(e); t.dispose(); }
/** Bölümün gökyüzünü, güneşini, sisini ve renk düzenini kurar */
export function setMood(i, L) {
  const el = L.el * Math.PI / 180, az = L.az * Math.PI / 180; sunDir.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  const st = tex[L.sky ?? 'gok' + i]; skyU.sky.value = st; still = !!L.noSun; skyU.rot.value = L.skySun - L.az / 360; skyU.gain.value = L.skyGain; skyU.tint.value.set(...L.skyTint); skyU.haze.value.set(...L.haze); skyU.sunC.value.set(L.sun); skyU.disc.value = L.disc;
  sun.color.set(L.sun); sun.intensity = L.int; sunColor.copy(sun.color); hemi.intensity = L.hemi; hemi.color.setRGB(...L.hemiC); hemi.groundColor.set(L.sand);
  scene.fog = new THREE.Fog(new THREE.Color().setRGB(...L.haze), ...L.fog);
  /* çevre haritasında güneş diski yok: onu yönlü ışık veriyor */
  arkaTut(); const d = skyU.disc.value; skyU.disc.value = 0; skyU.gain.value = L.skyGain * L.env; envGround.material.color.set(L.sand).multiplyScalar(L.bounce); envRT?.dispose(); envRT = pmrem.fromScene(envScene, .02, .1, 200); skyU.disc.value = d; skyU.gain.value = L.skyGain;
  scene.environment = envRT.texture; shadow.touch();
  cloud.z = L.cloud; const g = grade; g.exposure.value = L.exp; g.lift.value.set(...L.lift); g.gain.value.set(...L.gain); g.sat.value = L.sat; g.con.value = L.con; g.vig.value = L.vig; post.bloom.strength = L.bloom; post.rayC.set(L.sun).multiplyScalar(L.rays); post.volC.set(L.sun); post.vol.gun.value = still ? 0 : L.int * .0075 * Math.min(1, 170 / L.fog[1]); ayna.su = false; ayna.k = 0; lambaK = 0;
}
