/* Isınma: oyunda görünebilecek her şey menü arkasında bir kez gerçekten çizilir. Gölgelendiriciler ve ekran kartı durumları yüklemede hazırlanır; ilk ateşte, ilk düşmanda, ilk patlamada takılma olmaz */
import * as THREE from 'three';
import { G, P } from './state.js';
import { scene, camera, render, followSun, shadowDirty, renderer } from './scene.js';
import { updateTiers } from './island.js';
import { Soldier } from './character.js';
import { KILIK } from './donem.js';

const kept = []; let old, ad;
/** kept: malzemeler atılmasın ki derlenen gölgelendirici bellekte kalsın */
function actors() {
  if (ad != KILIK.ad) { ad = KILIK.ad; for (const { b } of kept) b.dispose(); kept.length = 0; }
  if (!kept.length) ['rusher', 'gunner', 'heavy', 'boss'].forEach((t, i) => { const b = new Soldier(t), l = b.sever('faL').o; kept.push({ b, l, i }); });
  return kept;
}
const draw = () => { camera.updateMatrixWorld(); followSun(); render(G.time, 0, 0); };
export function warm() {
  const W = G.story?.W, p = camera.position.clone(), yaw = camera.rotation.y, back = [];
  if (W) { // yol boyunca duraklar: her bölgenin malzemeleri
    const last = W.last; for (let s = 2; s < W.len; s += 70) { const q = W.path.at(s, 0, {}); camera.position.set(q.x, W.floor(q.x, q.z) + 1.7, q.z); camera.rotation.set(0, q.a, 0); camera.updateMatrixWorld(); W.last = { s, w: s, x: 0, z: 0, yaw: 0 }; W.update(camera.position, q.a, true); draw(); }
    camera.position.copy(p); camera.rotation.set(0, yaw, 0); camera.updateMatrixWorld(); W.last = null; W.update(p, yaw, true); W.last ??= last;
  } else { camera.updateMatrixWorld(); updateTiers(camera, true); }
  const c = Math.cos(yaw), s = Math.sin(yaw); for (const { b, l, i } of actors()) { const x = (i - 1.5) * 1.2; b.root.position.set(p.x + x * c - 5 * s, P.y - 1.7, p.z - x * s - 5 * c); b.root.updateMatrixWorld(true); l.position.set(p.x + i * .5 * c - 6 * s, P.y, p.z - i * .5 * s - 6 * c); scene.add(b.root, l); }
  scene.traverse(o => { // gizli duran efektler (iz mermisi, patlama, kan, delikler) da bir karede çizilsin
    if (!(o.isMesh || o.isPoints || o.isLine || o.isGroup || o.isSprite) || o.isLight) return; back.push([o, o.visible, o.frustumCulled, o.count, o.geometry?.drawRange.count]); o.visible = true; if (o.isGroup) return; o.frustumCulled = false; if (o.isInstancedMesh && !o.count) o.count = 1; if (o.geometry && !o.geometry.drawRange.count) o.geometry.drawRange.count = 3;
  });
  shadowDirty(); draw(); for (const [o, v, f, n, d] of back) { o.visible = v; o.frustumCulled = f; if (n !== undefined) o.count = n; if (o.geometry && d === 0) o.geometry.drawRange.count = 0; }
  for (const { b, l } of kept) scene.remove(b.root, l); shadowDirty(); draw(); const gl = renderer.getContext(); gl.flush();
}

const off = new THREE.WebGLRenderTarget(1, 1);
/** gölgelendiricileri derletir: sonucu beklemez. Sahne ekrana değil dokuya çizildiği için hedef de doku olmalı, yoksa kullanılmayan kopyalar üretir */
export function precompile() { const t = renderer.getRenderTarget(); renderer.setRenderTarget(off); renderer.compile(scene, camera); renderer.setRenderTarget(t); }
