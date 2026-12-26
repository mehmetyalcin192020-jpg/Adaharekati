/* Güneş gölgesi: durağan nesnelerin gölgesi bir kez çizilip saklanır, pencere kayınca yenilenir. Her karede yalnızca hareket edenler (asker, bomba, kopan parça) üstüne eklenir */
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { seen } from './gorus.js';

export const STAT = 1, OFF = 2; // katmanlar: durağan gölge veren · kadraj dışında kalıp yalnızca gölgesi çizilen asker
/** son karede çizilenler (gölge dahil): FPS göstergesi okur */
export const info = { tri: 0, calls: 0 };
const { min, max, floor, ceil, hypot } = Math;

/** @param half gölge penceresinin yarı boyu (m), step: pencere kaç metre sapınca yenilenir, off: güneşsiz mekân */
export function createShadow(renderer, scene, camera, sun, half, step, off) {
  const SM = renderer.shadowMap, draw = SM.render, size = sun.shadow.mapSize.x, rt = () => new THREE.WebGLRenderTarget(size, size, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), still = rt(), live = rt();
  const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), C = new THREE.Vector3(1e9, 0, 0), D = new THREE.Vector3(), W = new THREE.Vector3(), Zs = new THREE.Vector3(), st = half * 2 / size;
  const root = { visible: true, layers: { test: () => false }, children: [] }, dyn = { visible: true, layers: root.layers, children: [] }, casts = new WeakMap(), none = () => {}, was = [0, 0, 0, 0], now = [0, 0, 0, 0]; let fresh = true, dirty = true;
  /* saklanan gölgeyi rengi ve derinliğiyle geri koyar: üstüne çizilen asker, duvarın gölgesinin önüne geçmesin */
  const copy = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: still.texture } }, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: '#include <packing>\nuniform sampler2D t;void main(){vec4 c=texelFetch(t,ivec2(gl_FragCoord.xy),0);gl_FragColor=c;gl_FragDepth=clamp(unpackRGBAToDepth(c),0.,1.);}', depthFunc: THREE.AlwaysDepth, blending: THREE.NoBlending, toneMapped: false }));
  function pass(target, node, mask, lights, cam) {
    const m = cam.layers.mask, clear = renderer.clear; sun.shadow.map = target; cam.layers.mask = mask; if (target == live) renderer.clear = none; SM.needsUpdate = true;
    try { draw.call(SM, lights, node, cam); } finally { cam.layers.mask = m; renderer.clear = clear; sun.shadow.map = live; }
  }
  function area(r) { live.scissorTest = true; live.scissor.set(r[0], r[1], r[2] - r[0], r[3] - r[1]); }
  function restore(r) { if (r[2] <= r[0] || r[3] <= r[1]) return; area(r); const t = renderer.getRenderTarget(), a = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(live); copy.render(renderer); renderer.setRenderTarget(t); renderer.autoClear = a; }
  sun.shadow.map = live; sun.shadow.camera.updateProjectionMatrix();
  SM.render = (lights, sc, cam) => {
    if (sc != scene || !lights.length || off()) return;
    if (dirty) { root.children = roots; pass(still, root, 1 << STAT, lights, cam); was[0] = was[1] = 0; was[2] = was[3] = size; }
    if (was[2] > was[0]) restore(was); if (now[2] > now[0] && now[3] > now[1]) { if (!dirty) restore(now); area(now); pass(live, dyn, 1 | 1 << OFF, lights, cam); }
    for (let i = 0; i < 4; i++) was[i] = now[i]; dirty = false;
  };
  let roots = [];
  const caster = o => { let c = casts.get(o); if (c === undefined) { c = 0; o.traverse(m => { if (m.castShadow) c = max(c, m.isSkinnedMesh ? 2.6 : 1.3); }); casts.set(o, c); } return c; };
  return {
    /** nesneler değişti: saklanan gölge yenilensin */
    touch() { fresh = true; },
    /** @param fill (pencere sınaması) => durağan gölge verenlerin listesini kurar  @param stat durağan nesnelerin toplandığı gruplar */
    follow(sunDir, fx, fz, y, fill, stat) {
      Z.copy(sunDir); X.set(Z.z, 0, -Z.x).normalize(); Y.crossVectors(Z, X); D.set(camera.position.x + fx, y, camera.position.z + fz);
      const a = D.dot(X), b = D.dot(Y); if (fresh || !Zs.equals(Z) || Math.abs(a - C.dot(X)) > step || Math.abs(b - C.dot(Y)) > step) {
        fresh = false; dirty = true; Zs.copy(Z); C.copy(D).addScaledVector(X, Math.round(a / st) * st - a).addScaledVector(Y, Math.round(b / st) * st - b); sun.target.position.copy(C); sun.position.copy(C).addScaledVector(Z, 80);
        const cx = C.dot(X), cy = C.dot(Y); roots = [...stat]; for (const o of scene.children) if (o.userData.still) { roots.push(o); o.traverse(m => { m.layers.enable(STAT); m.skeleton?.update(); }); }
        fill?.((x, y, z, r) => Math.abs(x * X.x + y * X.y + z * X.z - cx) < half + r && Math.abs(x * Y.x + y * Y.y + z * Y.z - cy) < half + r);
      }
    },
    /** hareketli gölge verenler ve kadraj dışında kalan askerler */
    movers() {
      const L = dyn.children; L.length = 0; let x0 = size, y0 = size, x1 = 0, y1 = 0; const cx = C.dot(X), cy = C.dot(Y), k = size / (half * 2);
      for (const o of scene.children) {
        if (o.isLight || o.isPoints || o == camera || !o.visible) continue; let r = caster(o); if (!r) continue; const h = o.userData.body; if (h) { W.setFromMatrixPosition(h.b.hips.matrixWorld); if (W.lengthSq() < 1e-9) W.copy(o.position); r = 1.75 * o.scale.y; } else W.copy(o.position); const rest = roots.includes(o);
        const u = W.dot(X) - cx, v = W.dot(Y) - cy, inS = !rest && !off() && Math.abs(u) < half + r && Math.abs(v) < half + r; if (h) h.offscreen(!seen(W.x, W.y, W.z, r), inS);
        if (!inS) continue; L.push(o); x0 = min(x0, (u - r + half) * k); x1 = max(x1, (u + r + half) * k); y0 = min(y0, (v - r + half) * k); y1 = max(y1, (v + r + half) * k);
      }
      now[0] = max(0, floor(x0)); now[1] = max(0, floor(y0)); now[2] = min(size, ceil(x1)); now[3] = min(size, ceil(y1)); if (!L.length) now[0] = now[1] = now[2] = now[3] = 0;
    },
  };
}
