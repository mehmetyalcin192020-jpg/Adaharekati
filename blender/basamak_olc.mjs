/* Uzaklık basamaklarının geçiş yerini görüntüyle ölçer: bir basamak, asıl modelden farkı kameranın çeyrek piksel oynamasının yarattığı farktan küçük olduğu en yakın uzaklıkta geçerli sayılır.
   node blender/basamak_olc.mjs <basamak.mjs çıktısı> <ölçülmüş.json> [model...]   (playwright gerekir). Uzaklık iPad ekranına göre (1548 piksel, 75°): piksel başına düşen metre olarak saklanır */
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright'), K = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), [GIR, CIK, ...SEC] = process.argv.slice(2), B = JSON.parse(fs.readFileSync(GIR));
const T = { '.js': 'text/javascript', '.webp': 'image/webp', '.json': 'application/json' }, html = `<script type=importmap>{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><script type=module>
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'; import { toGLB } from '/src/isci.js';
const PX = 1548 / 2 / Math.tan(37.5 * Math.PI / 180), R = new THREE.WebGLRenderer({ antialias: true, alpha: true }), sc = new THREE.Scene(), gl = R.getContext(); R.toneMapping = THREE.ACESFilmicToneMapping; R.setClearColor(0x8a8f86, 0); sc.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment()).texture; const L = new THREE.DirectionalLight(0xfff0d8, 3.2); sc.add(L, L.target);
const BAK = [[.6, .18], [2.6, .05], [4.6, .4]], KARE = 8;
/* iki görüntünün farkı: [ortalama kare fark, 8×8 karelerin en büyük ortalama farkı] */
function fark(a, b, w) { let se = 0, n = 0; const q = Math.ceil(w / KARE), t = new Float32Array(q * q * 3), c = new Uint16Array(q * q); for (let y = 0, i = 0; y < w; y++) for (let x = 0; x < w; x++, i += 4) { if (!a[i + 3] && !b[i + 3]) continue; const r = a[i] - b[i], g = a[i + 1] - b[i + 1], l = a[i + 2] - b[i + 2], k = (y / KARE | 0) * q + (x / KARE | 0); se += r * r + g * g + l * l; n++; t[k * 3] += r; t[k * 3 + 1] += g; t[k * 3 + 2] += l; c[k]++; } let m = 0; for (let k = 0; k < c.length; k++) if (c[k] > KARE * KARE / 4) m = Math.max(m, Math.abs(t[k * 3] + t[k * 3 + 1] + t[k * 3 + 2]) / 3 / c[k]); return [n ? se / n / 3 : 0, m]; }
window.olc = async (url, ic, ag) => {
  let j = await (await fetch('/public/assets/' + url)).json(); if (ic) j = j[ic]; const g = await new GLTFLoader().parseAsync(toGLB(j), '/public/assets/' + url.split('/')[0] + '/'), out = [];
  for (const q of ag) {
    const ref = [...g.parser.associations].find(([o, a]) => o.isMesh && a.meshes == q.m && (a.primitives ?? 0) == q.p)[0], geo = ref.geometry, full = geo.index, mat = [ref.material].flat()[0]; for (const k of ['map', 'normalMap', 'roughnessMap']) if (mat[k]) mat[k].anisotropy = 8;
    const m = new THREE.Mesh(geo, mat); sc.add(m); ref.updateWorldMatrix(true, false); ref.matrixWorld.decompose(m.position, m.quaternion, m.scale); m.position.set(0, 0, 0); m.updateMatrixWorld(); const bb = new THREE.Box3().setFromObject(m), c = bb.getCenter(new THREE.Vector3()), r = bb.getSize(new THREE.Vector3()).length() / 2, cam = new THREE.PerspectiveCamera();
    const L1 = q.b.map(([, s]) => new THREE.BufferAttribute(new Uint32Array(Uint8Array.from(atob(s), x => x.charCodeAt(0)).buffer), 1)), KAY = [.25, .5], AT = KAY.map(() => L1.map(() => 0)), ilk = KAY.map(() => 0);
    for (let d = Math.max(.2, r * .15); d < 260 && ilk[0] < L1.length; d *= 1.28) {
      const D = d + r * .8, px = Math.min(440, Math.ceil(2.2 * r * PX / Math.max(D - r * .5, .05)) + 8); R.setSize(px, px, false); cam.fov = 2 * Math.atan(px / 2 / PX) * 180 / Math.PI; cam.near = D * .02; cam.far = D + r * 3; const son = KAY.map(() => L1.length), bas = Math.min(...ilk);
      for (const a of BAK) {
        cam.position.set(Math.sin(a[0]) * Math.cos(a[1]) * D, Math.sin(a[1]) * D, Math.cos(a[0]) * Math.cos(a[1]) * D).add(c); cam.lookAt(c); L.position.copy(c).add(new THREE.Vector3(Math.sin(a[0] + .9), 1, Math.cos(a[0] + .9)).multiplyScalar(r * 4)); L.target.position.copy(c); L.target.updateMatrixWorld();
        const al = (i, k) => { geo.setIndex(i); cam.setViewOffset(px, px, k, k, px, px); R.render(sc, cam); const p = new Uint8Array(px * px * 4); gl.readPixels(0, 0, px, px, gl.RGBA, gl.UNSIGNED_BYTE, p); return p; }, A = al(full, 0), F = KAY.map((k, j) => son[j] > ilk[j] ? fark(A, al(full, k), px) : [0, 0]);
        for (let i = bas; i < Math.max(...son); i++) { const [s, k] = fark(A, al(L1[i], 0), px); KAY.forEach((_, j) => { if (i < son[j] && (s > Math.max(F[j][0], 3) || k > Math.max(F[j][1], 5))) son[j] = Math.max(i, ilk[j]); }); } if (son.every((q, j) => q <= ilk[j])) break;
      }
      KAY.forEach((_, j) => { for (; ilk[j] < son[j]; ilk[j]++) AT[j][ilk[j]] = d; });
    }
    geo.setIndex(full); sc.remove(m); out.push({ m: q.m, p: q.p, ad: ref.name, uc: full.count / 3, r, at: AT, n: L1.map(i => i.count / 3) });
  }
  g.scene.traverse(o => { if (o.isMesh) { o.geometry.dispose(); for (const k in o.material) o.material[k]?.isTexture && o.material[k].dispose(); o.material.dispose(); } }); return out;
}; window.hazir = 1;</script>`;
const sv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u == '/') return r.writeHead(200, { 'content-type': 'text/html' }), r.end(html); fs.readFile(path.join(K, u), (e, d) => e ? (r.writeHead(404), r.end()) : (r.writeHead(200, { 'content-type': T[path.extname(u)] ?? 'application/octet-stream' }), r.end(d))); }).listen(0); await new Promise(k => sv.on('listening', k));
const PX = 1548 / 2 / Math.tan(37.5 * Math.PI / 180), IS = Object.entries(B).map(([k, ag]) => [k, ...k.split('#'), ag]).map(q => q.length == 4 ? q : [q[0], q[1], null, q[2]]).filter(q => !SEC.length || SEC.includes(q[2] ?? q[1].split('/')[1].split('.')[0])), out = fs.existsSync(CIK) ? JSON.parse(fs.readFileSync(CIK)) : {}; let i = 0;
await Promise.all(Array.from({ length: Math.min(4, IS.length) }, async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); // her işçiye ayrı tarayıcı: ekran işlemi tek çekirdekte çalışır
  p.on('pageerror', e => console.log('HATA', e.message)); await p.goto(`http://127.0.0.1:${sv.address().port}/`); await p.waitForFunction(() => window.hazir);
  while (i < IS.length) {
    const [k, f, ic, ag] = IS[i++]; if (out[k]) continue; const r = await p.evaluate(([f, ic, ag]) => olc(f, ic, ag), [f, ic, ag]);
    out[k] = r; fs.writeFileSync(CIK, JSON.stringify(out)); for (const q of r) console.log(`${ic ?? f.split('/')[1].split('.')[0]}/${q.ad} ${q.uc} r=${q.r.toFixed(2)}: ` + q.n.map((n, h) => `${n}:${q.at[0][h].toFixed(1)}/${q.at[1][h].toFixed(1)}`).join(' '));
  } await b.close();
})); console.log('bitti', Object.keys(out).length); process.exit(0);
