/* Güneş gölgesi: durağan nesnelerin gölgesi bir kez çizilip saklanır, pencere kayınca saklanan kaydırılıp yalnızca açılan şerit çizilir; yürüdükçe değişen uzaklık basamakları karolar hâlinde, kare kare yenilenir. Her karede yalnızca hareket edenler (asker, bomba, kopan parça) üstüne eklenir */
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { seen, view } from './gorus.js';
import { golgeTak, golgeCikar } from './lod.js';
import { LOW } from './utils.js';

export const STAT = 1, OFF = 2; // katmanlar: durağan gölge veren · kadraj dışında kalıp yalnızca gölgesi çizilen asker
/** son karede çizilenler (gölge dahil): FPS göstergesi okur */
export const info = { tri: 0, calls: 0 };
const { min, max, floor, ceil, hypot } = Math;

/* Gölge haritası yalnızca derinliktir (16 bit) ve karşılaştırmayı ekran kartı yapar. three.js'in PCFSoft süzgeci (4×4 hücre, ağırlıklar 1-f, 1, 1, f)
   16 ayrı okuma yerine 4 süzgeçli okumayla birebir aynı sonucu verir. TEK_OKUMA: yaprakların hafif süzgeci (2×2 hücre) */
const CH = THREE.ShaderChunk, bas = CH.shadowmap_pars_fragment.indexOf('float texture2DCompare('), YUMUSAK = el => `
	#define GD( x, y ) textureLod( shadowMap, vec3( c.xy + vec2( x, y ) * tx, zf ), 0. )
	float getShadow( highp sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		shadowCoord.xyz /= shadowCoord.w; shadowCoord.z += shadowBias; vec3 c = shadowCoord.xyz;
		if ( c.x < 0. || c.x > 1. || c.y < 0. || c.y > 1. || c.z > 1. ) return 1.;
		vec2 tx = 1. / shadowMapSize, f = fract( c.xy * shadowMapSize + .5 );
		${el ? `vec2 u = c.xy - f * tx;
		#ifdef TEK_OKUMA
		#define GK( x, y ) textureLod( shadowMap, vec3( u + vec2( x, y ) * tx, c.z ), 0. )
		return mix( mix( GK( 0., 0. ), GK( 1., 0. ), f.x ), mix( GK( 0., 1. ), GK( 1., 1. ), f.x ), f.y );
		#else
		vec4 wx = vec4( 1. - f.x, 1., 1., f.x ), wy = vec4( 1. - f.y, 1., 1., f.y ); float s = 0.;
		for ( int j = 0; j < 4; j ++ ) for ( int i = 0; i < 4; i ++ ) s += wx[ i ] * wy[ j ] * textureLod( shadowMap, vec3( u + vec2( float( i - 1 ), float( j - 1 ) ) * tx, c.z ), 0. );
		return s / 9.;
		#endif` : `#ifdef TEK_OKUMA
		return textureLod( shadowMap, c, 0. );
		#else
		vec2 a = 2. - f, b = 1. + f, p = c.xy - ( f + ( 1. - f ) / a ) * tx, q = c.xy + ( 1. + f / b - f ) * tx;
		float s = ( ( textureLod( shadowMap, vec3( p, c.z ), 0. ) * a.x + textureLod( shadowMap, vec3( q.x, p.y, c.z ), 0. ) * b.x ) * a.y + ( textureLod( shadowMap, vec3( p.x, q.y, c.z ), 0. ) * a.x + textureLod( shadowMap, vec3( q, c.z ), 0. ) * b.x ) * b.y ) / 9.;
		#ifdef GENIS_GOLGE
		/* Değdiği yerde keskin, uzadıkça yumuşayan gölge: engel ışık yönünde UZAK metreden ötedeyse kenar 4 yerine 8 piksele yayılır */
		float zf = c.z - GENIS_GOLGE, k = GD( -3., -3. ) + GD( 3., -3. ) + GD( -3., 3. ) + GD( 3., 3. );
		if ( ( k > 3.99 && s > .99 ) || ( k < .01 && s < .01 ) ) return s;
		k += GD( -1., -3. ) + GD( 1., -3. ) + GD( -3., -1. ) + GD( -1., -1. ) + GD( 1., -1. ) + GD( 3., -1. ) + GD( -3., 1. ) + GD( -1., 1. ) + GD( 1., 1. ) + GD( 3., 1. ) + GD( -1., 3. ) + GD( 1., 3. ); k *= .0625;
		return mix( k, min( s, k ), GD( 0., 0. ) );
		#else
		return s;
		#endif
		#endif`}
	}
#endif
`;
const ON = `precision highp sampler2DShadow;\n${LOW ? '' : '#define GENIS_GOLGE .030\n'}` + /* 5 m / gölge kamerasının derinliği (169 m) */ CH.shadowmap_pars_fragment.slice(0, bas).replace('uniform sampler2D directionalShadowMap', 'uniform highp sampler2DShadow directionalShadowMap');
CH.shadowmap_pars_fragment = ON + YUMUSAK(false);
/** Ekran kartı karşılaştırılmış dört hücreyi gerçekten süzüyor mu: süzmüyorsa hücreler tek tek okunup elle süzülür */
function suzuyor(gl) {
  const d = gl.createTexture(), c = gl.createTexture(), fb = gl.createFramebuffer(), p = gl.createProgram(), px = new Uint8Array(4); try {
    for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\nvoid main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}'], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;precision highp sampler2DShadow;uniform sampler2DShadow t;out vec4 o;void main(){o=vec4(textureLod(t,vec3(.375,.5,.5),0.),textureLod(t,vec3(.5,.625,.5),0.),textureLod(t,vec3(.75,.25,.5),0.),1.);}']]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
    gl.linkProgram(p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, c); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 1, 1); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, c, 0);
    gl.bindTexture(gl.TEXTURE_2D, d); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT16, 2, 2); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 2); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 2, 2, gl.DEPTH_COMPONENT, gl.UNSIGNED_SHORT, new Uint16Array([0, 65535, 0, 0])); /* yalnız sağ alt hücre açık */ gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); kipler(gl, true);
    gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.SCISSOR_TEST); gl.viewport(0, 0, 1, 1); gl.useProgram(p); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); /* beklenen: .25·.5, .5·.25, 1 */
    return Math.abs(px[0] - 32) < 6 && Math.abs(px[1] - 32) < 6 && px[2] > 250;
  } catch (e) { return false; } finally { gl.deleteTexture(d); gl.deleteTexture(c); gl.deleteFramebuffer(fb); gl.deleteProgram(p); }
}
/** bağlı derinlik dokusunun süzgeci. kars: karşılaştırarak okunur */
function kipler(gl, kars, el) { const T = gl.TEXTURE_2D, f = kars && !el ? gl.LINEAR : gl.NEAREST; for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, kars ? gl.COMPARE_REF_TO_TEXTURE : gl.NONE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(T, k, v); }
/** yalnızca derinliği olan çizim hedefi: renk dokusunun yerinde derinlik dokusu durur */
function derinlik(renderer, size, kars, el) {
  const gl = renderer.getContext(), R = renderer.properties, t = new THREE.WebGLRenderTarget(size, size), g = gl.createTexture(), fb = gl.createFramebuffer(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT16, size, size); kipler(gl, kars, el);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, g, 0); R.get(t).__webglFramebuffer = fb; Object.assign(R.get(t.texture), { __webglTexture: g, __webglInit: true, __version: t.texture.version }); return t;
}

/** @param half gölge penceresinin yarı boyu (m), step: pencere kaç metre sapınca yenilenir, off: güneşsiz mekân */
export function createShadow(renderer, scene, camera, sun, half, step, off) {
  const SM = renderer.shadowMap, draw = SM.render, size = sun.shadow.mapSize.x, gl = renderer.getContext(), el = !suzuyor(gl), live = derinlik(renderer, size, true, el); let still = derinlik(renderer, size, false), yedek; renderer.resetState(); if (el) CH.shadowmap_pars_fragment = ON + YUMUSAK(true);
  const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), C = new THREE.Vector3(1e9, 0, 0), D = new THREE.Vector3(), W = new THREE.Vector3(), Zs = new THREE.Vector3(), st = half * 2 / size;
  const root = { visible: true, layers: { test: () => false }, children: [] }, dyn = { visible: true, layers: root.layers, children: [] }, casts = new WeakMap(), none = () => {}, now = [0, 0, 0, 0]; let fresh = true, dirty = true, was = [], simdi = [];
  /* kaydırma: pencere hep tam piksel ve tam derinlik basamağı kadar kayar, eski gölge bu yüzden bire bir taşınır. kay: [x, y, derinlik] basamak (null: bütünü çizilir); agir: bütün çizimin üçgeni çok mu
     parca: bu karede çizilecek dikdörtgenler (piksel), karo: bunlardan baştan çizileni, sira: yenilenmeyi bekleyen karolar */
  const K = sun.shadow.camera, dq = (K.far - K.near) / 65535, I = [0, 0, 0], F = new THREE.Vector3(1e9, 0, 0), serit = new THREE.Frustum(), ek = { visible: true, layers: root.layers, children: [] }; let kay = null, agir = false, parca = [], karo = null, sira = [], ac = 0;
  const KARO = [0, 1, 2, 3].map(i => [i & 1, i >> 1, (i & 1) + 1, (i >> 1) + 1].map(v => size * v / 2)), HEP = [0, 0, size, size], dolu = r => r[2] > r[0] && r[3] > r[1];
  /* saklanan gölgeyi geri koyar: üstüne çizilen asker, duvarın gölgesinin önüne geçmesin */
  const copy = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: still.texture } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform highp sampler2D t;void main(){gl_FragDepth=texelFetch(t,ivec2(gl_FragCoord.xy),0).r;}', depthFunc: THREE.AlwaysDepth, blending: THREE.NoBlending, toneMapped: false }));
  const tasi = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: null }, k: { value: new THREE.Vector3() } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform highp sampler2D t;uniform highp vec3 k;void main(){highp ivec2 p=ivec2(gl_FragCoord.xy)+ivec2(k.xy);highp float d=1.;if(all(greaterThanEqual(p,ivec2(0)))&&all(lessThan(p,textureSize(t,0)))){d=texelFetch(t,p,0).r;if(d<1.)d=clamp(d+k.z,0.,1.);}gl_FragDepth=d;}', depthFunc: THREE.AlwaysDepth, blending: THREE.NoBlending, toneMapped: false }));
  /* three.js bütün düz gölgeleri tek malzemeyle çizer ve ona her nesnenin dokusunu, yüz yönünü yazar: sıra değiştikçe program yeniden aranır, oyunun ortasında yenisi derlenir.
     Delikli olmayan her tür kendi değişmeyen malzemesini kullanır; gölgede işe yaramayan doku da bağlanmaz */
  const sade = Array.from({ length: 12 }, (_, i) => { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.side = i % 3; return m; }), sec = (m, o) => m.isMeshDepthMaterial && !(m.alphaTest > 0) ? sade[m.side + 3 * (o.isSkinnedMesh ? 3 : o.isInstancedMesh ? o.instanceColor ? 2 : 1 : 0)] : m;
  let cizer; const golgeCiz = (c, s, g, m, o, r) => cizer(c, s, g, sec(m, o), o, r);
  function pass(target, node, mask, lights, cam, sil) {
    const m = cam.layers.mask, clear = renderer.clear; sun.shadow.map = target; cam.layers.mask = mask; if (!sil) renderer.clear = none; SM.needsUpdate = true; cizer = renderer.renderBufferDirect; renderer.renderBufferDirect = golgeCiz;
    try { draw.call(SM, lights, node, cam); } finally { renderer.renderBufferDirect = cizer; cam.layers.mask = m; renderer.clear = clear; sun.shadow.map = live; }
  }
  function area(r, t = live) { t.scissorTest = true; t.scissor.set(r[0], r[1], r[2] - r[0], r[3] - r[1]); }
  function doldur(q, t) { const e = renderer.getRenderTarget(), a = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(t); q.render(renderer); renderer.setRenderTarget(e); renderer.autoClear = a; }
  tasi.material.uniforms.t.value = still.texture; doldur(tasi, live); // gölgelendiricisi açılışta hazırlanır. Renk tamponu olan bir hedefe çizilemez: renk yazmayan gölgelendirici orada WebGL hatası bırakır
  /** saklanan gölgeyi kaydırır; yeni açılan şeritleri, sıradaki karoyu ve bu arada yere yatıp kalanları çizer */
  function kaydir(lights, cam) {
    const [x, y, z] = kay, k = size / (half * 2), cx = C.dot(X), cy = C.dot(Y), P = serit.planes; if (x || y || z) { const U = tasi.material.uniforms; U.t.value = still.texture; U.k.value.set(x, y, z / 65535); doldur(tasi, yedek); [still, yedek] = [yedek, still]; copy.material.uniforms.t.value = still.texture; }
    root.children = roots; P[4].normal.set(0, 1, 0); P[5].normal.set(0, 1, 0); P[4].constant = P[5].constant = 1e9; sun.shadow.getFrustum = () => serit;
    try {
      for (const r of parca) { P[0].normal.copy(X); P[0].constant = half - cx - r[0] / k; P[1].normal.copy(X).negate(); P[1].constant = cx + r[2] / k - half; P[2].normal.copy(Y); P[2].constant = half - cy - r[1] / k; P[3].normal.copy(Y).negate(); P[3].constant = cy + r[3] / k - half; area(r, still); pass(still, root, 1 << STAT, lights, cam, r == karo); }
    } finally { delete sun.shadow.getFrustum; still.scissorTest = false; }
    if (ek.children.length) pass(still, ek, 1 << STAT, lights, cam);
  }
  function restore(r) { area(r); doldur(copy, live); }
  const kaba = view.st = st * 3; // gölge 4 x 4 piksel yumuşatılır: üç piksellik ayrıntı yeter
  sun.shadow.map = live; sun.shadow.camera.updateProjectionMatrix();
  SM.render = (lights, sc, cam) => {
    if (gec || sc != scene || !lights.length || off()) return;
    golgeTak(kaba); if (dirty) { if (kay) kaydir(lights, cam); else { const n = renderer.info.render.triangles; root.children = roots; pass(still, root, 1 << STAT, lights, cam, true); agir = renderer.info.render.triangles - n > 3e5; } }
    if (dirty && (!kay || kay[0] || kay[1] || kay[2] || ek.children.length)) restore(HEP); else { for (const r of was) restore(r); if (dirty && karo) restore(karo); } // hareketlilerin önceki yeri ve yenilenen karo
    if (dolu(now)) { area(now); pass(live, dyn, 1 | 1 << OFF, lights, cam); }
    golgeCikar(); was = simdi; dirty = false;
  };
  let roots = [], gec = false;
  const caster = o => { let c = casts.get(o); if (c === undefined) { c = 0; o.traverse(m => { if (m.castShadow) c = max(c, m.isSkinnedMesh ? 2.6 : 1.3); }); casts.set(o, c); } return c; };
  return {
    /** bu karede gölge zaten çizildi (yansımanın çizimi sırasında): ikinci kez çizilmesin */
    atla(v) { gec = v; },
    /** nesneler değişti: saklanan gölge yenilensin */
    touch() { fresh = true; }, get still() { return still; }, get kay() { return kay; }, live, get was() { return was; },
    /** @param fill (pencere sınaması) => durağan gölge verenlerin listesini kurar  @param stat durağan nesnelerin toplandığı gruplar  @param oynak onlardan biri şu an kıpırdıyor: saklanan parça bayat kalmasın */
    follow(sunDir, fx, fz, y, fill, stat, oynak) {
      Z.copy(sunDir); X.set(Z.z, 0, -Z.x).normalize(); Y.crossVectors(Z, X); D.set(camera.position.x + fx, y, camera.position.z + fz);
      const a = D.dot(X), b = D.dot(Y), gun = !Zs.equals(Z), kaydi = Math.abs(a - C.dot(X)) > step || Math.abs(b - C.dot(Y)) > step; if (!fresh && !gun && !kaydi && (oynak || !sira.length)) return;
      const n = fresh || gun || kaydi ? [Math.round(a / st), Math.round(b / st), Math.round(D.dot(Z) / dq)] : I, dx = n[0] - I[0], dy = n[1] - I[1], dz = n[2] - I[2], eski = roots; roots = [...stat]; for (const o of scene.children) if (o.userData.still) { roots.push(o); o.traverse(m => { m.layers.enable(STAT); m.skeleton?.update(); }); }
      /* saklanandan bir nesne kalkınca izi silinmelidir: o zaman bütünü çizilir */
      if (!fresh && !dirty && !gun && !oynak && agir && Math.abs(dx) + Math.abs(dy) < size * .4 && eski.every(o => roots.includes(o))) {
        kay = [dx, dy, dz]; if (kaydi) sira = F.distanceTo(camera.position) < step ? sira.map(r => [max(0, r[0] - dx), max(0, r[1] - dy), min(size, r[2] - dx), min(size, r[3] - dy)]).filter(dolu) : (F.copy(camera.position), [...KARO]);
        karo = !kaydi || ++ac > 6 ? sira.shift() ?? null : null; if (karo) ac = 0; parca = [dx > 0 ? [size - dx, 0, size, size] : [0, 0, -dx, size], dy > 0 ? [0, size - dy, size, size] : [0, 0, size, -dy], karo ?? [0, 0, 0, 0]].filter(dolu);
        ek.children = roots.filter(o => !eski.includes(o)); if (kaydi && !yedek) { yedek = derinlik(renderer, size, false); renderer.resetState(); }
      } else { kay = karo = null; sira = []; F.copy(camera.position); }
      fresh = false; dirty = true; Zs.copy(Z); I[0] = n[0]; I[1] = n[1]; I[2] = n[2]; C.set(0, 0, 0).addScaledVector(X, I[0] * st).addScaledVector(Y, I[1] * st).addScaledVector(Z, I[2] * dq); sun.target.position.copy(C); sun.position.copy(C).addScaledVector(Z, 80);
      const cx = C.dot(X), cy = C.dot(Y), R = kay ? parca.map(r => r.map(v => v * st - half)) : [[-half, -half, half, half]];
      fill?.((x, y, z, r) => { const u = x * X.x + y * X.y + z * X.z - cx, v = x * Y.x + y * Y.y + z * Y.z - cy; for (const q of R) if (u > q[0] - r && v > q[1] - r && u < q[2] + r && v < q[3] + r) return true; return false; });
    },
    /** hareketli gölge verenler ve kadraj dışında kalan askerler */
    movers() {
      const L = dyn.children; L.length = 0; simdi = []; let top = 0, x0 = size, y0 = size, x1 = 0, y1 = 0; const cx = C.dot(X), cy = C.dot(Y), k = size / (half * 2);
      for (const o of scene.children) {
        if (o.isLight || o.isPoints || o == camera || !o.visible) continue; let r = caster(o); if (!r) continue; const h = o.userData.body; if (h) { W.setFromMatrixPosition(h.b.hips.matrixWorld); if (W.lengthSq() < 1e-9) W.copy(o.position); r = 1.75 * o.scale.y; } else W.copy(o.position); const rest = roots.includes(o);
        const u = W.dot(X) - cx, v = W.dot(Y) - cy, inS = !rest && !off() && Math.abs(u) < half + r && Math.abs(v) < half + r; if (h) h.offscreen(!seen(W.x, W.y, W.z, r), inS);
        if (!inS) continue; L.push(o); x0 = min(x0, (u - r + half) * k); x1 = max(x1, (u + r + half) * k); y0 = min(y0, (v - r + half) * k); y1 = max(y1, (v + r + half) * k);
        const q = r + .6, s = [max(0, floor((u - q + half) * k)), max(0, floor((v - q + half) * k)), min(size, ceil((u + q + half) * k)), min(size, ceil((v + q + half) * k))]; if (dolu(s)) { simdi.push(s); top += (s[2] - s[0]) * (s[3] - s[1]); }
      }
      now[0] = max(0, floor(x0)); now[1] = max(0, floor(y0)); now[2] = min(size, ceil(x1)); now[3] = min(size, ceil(y1)); if (!L.length) now[0] = now[1] = now[2] = now[3] = 0; else if (top > (now[2] - now[0]) * (now[3] - now[1])) simdi = [[...now]]; // ayrı ayrı silmek ortak dikdörtgenden pahalıysa
    },
  };
}
