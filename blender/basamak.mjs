/* Uzaklık basamakları: her modelin sade hâlleri. Köşeler aynı kalır, yalnızca hangi köşelerin üçgen kurduğu (sıra listesi) değişir; bu yüzden doku ve kabartma yerinden oynamaz.
   node blender/basamak.mjs <meshoptimizer klasörü> <çıktı.json> [model...]   sonra: node blender/basamak_olc.mjs <çıktı.json> <ölçülmüş.json> ; node blender/sirala.mjs <meshoptimizer klasörü> <çıktı.json> <ölçülmüş.json> ; python blender/paket.py */
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { Worker, isMainThread, workerData, parentPort } from 'worker_threads';
const KOK = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'public', 'assets'), [MO, CIK, ...SEC] = isMainThread ? process.argv.slice(2) : workerData.a;
/** yapraklar (saydam) ayrı yolla seyrelir, yıkım ağları parça parça oynar, _p: hafif kipin zaten sade ağları, an/bn: düz duvarlı binalar zaten sade */
const ATLA = /yik\d?$|_p$|^(agac|cali|bitki|cimen|egrelti|palmiye|[ab]n\d)/, EN_AZ = 1000, ORAN = .6, EN_SON = 90;
const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }, BOL = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }, OKU = { 5120: 'getInt8', 5121: 'getUint8', 5122: 'getInt16', 5123: 'getUint16', 5125: 'getUint32', 5126: 'getFloat32' }, BOY = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
function liste() { const L = []; for (const d of ['models', 'story']) for (const f of fs.readdirSync(path.join(KOK, d)).sort()) { if (/\.gltf\.json$/.test(f)) { const n = f.replace('.gltf.json', ''); if (!ATLA.test(n)) L.push([d + '/' + f, null, n]); } else if (/^(silah_(?!p)|cam)\w*\.json$/.test(f)) for (const n of Object.keys(JSON.parse(fs.readFileSync(path.join(KOK, d, f))))) L.push([d + '/' + f, n, n]); } return SEC.length ? L.filter(q => SEC.includes(q[2])) : L; }

if (isMainThread) {
  const L = liste().sort((a, b) => fs.statSync(path.join(KOK, b[0])).size - fs.statSync(path.join(KOK, a[0])).size), out = {}; let i = 0, once = 0, ek = 0;
  await Promise.all(Array.from({ length: 4 }, () => new Promise((ok, no) => { const w = new Worker(fileURLToPath(import.meta.url), { workerData: { a: process.argv.slice(2) } }), ver = () => i < L.length ? w.postMessage(L[i++]) : (w.terminate(), ok()); w.on('error', no); w.on('message', r => { if (r) { for (const q of r.ag) { once += q.uc; for (const [e, n] of q.b) ek += n; console.log(`${r.ad}/${q.ad} ${q.uc}: ` + q.b.map(q => q[1]).join(' ')); } out[r.dosya + (r.ic ? '#' + r.ic : '')] = r.ag.map(({ m, p, b }) => ({ m, p, b: b.map(([e, , i]) => [e, i]) })); } ver(); }); })));
  fs.writeFileSync(CIK, JSON.stringify(out)); console.log('üçgen', once, 'basamaklar', ek, 'dosya', (fs.statSync(CIK).size / 1e6).toFixed(1), 'MB');
} else {
  globalThis.window = {}; const { toGLB } = await import('../src/isci.js'), { MeshoptSimplifier: S } = await import(path.resolve(MO, 'meshopt_simplifier.js')), { MeshoptEncoder: C } = await import(path.resolve(MO, 'meshopt_encoder.js')); await S.ready; await C.ready;
  parentPort.on('message', ([dosya, ic, ad]) => {
    let j = JSON.parse(fs.readFileSync(path.join(KOK, dosya))); if (ic) j = j[ic]; const b = Buffer.from(toGLB(j)), n = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + n)), B = b.subarray(28 + n), dv = new DataView(B.buffer, B.byteOffset);
    const oku = i => { const a = J.accessors[i], v = J.bufferViews[a.bufferView], w = N[a.type], s = BOY[a.componentType], st = v.byteStride || s * w, o = (v.byteOffset || 0) + (a.byteOffset || 0), f = OKU[a.componentType], r = a.componentType == 5125 || a.type == 'SCALAR' ? new Uint32Array(a.count * w) : new Float32Array(a.count * w); for (let k = 0; k < a.count; k++) for (let c = 0; c < w; c++) { const x = dv[f](o + k * st + c * s, true); r[k * w + c] = a.normalized ? x / BOL[a.componentType] : x; } return r; };
    const ag = []; J.meshes.forEach((me, m) => me.primitives.forEach((p, pi) => {
      const mt = J.materials?.[p.material] ?? {}; if (p.indices == null || (p.mode ?? 4) != 4 || /MASK|BLEND/.test(mt.alphaMode ?? '')) return; const I = oku(p.indices); if (I.length / 3 < EN_AZ || p.attributes.JOINTS_0 != null && !J.skins) return; // iskeletsiz JOINTS_0: parça numarası (yıkım ağı)
      const nd = J.nodes.find(q => q.mesh == m), ol = Math.max(...(nd?.scale ?? [1, 1, 1])), A = p.attributes, P = oku(A.POSITION), V = P.length / 3, NR = oku(A.NORMAL), U = A.TEXCOORD_0 != null ? oku(A.TEXCOORD_0) : null, R = A.COLOR_0 != null ? oku(A.COLOR_0) : null, rw = R ? R.length / V : 0, JN = A.JOINTS_0 != null ? oku(A.JOINTS_0) : null, WG = JN ? oku(A.WEIGHTS_0) : null, K = JN ? Math.max(...JN) + 1 : 0, w = 6 + 2 + K, Q = new Float32Array(V * w), boy = S.getScale(P, 3) * ol;
      for (let i = 0; i < V; i++) { Q.set(NR.subarray(i * 3, i * 3 + 3), i * w); if (U) Q.set(U.subarray(i * 2, i * 2 + 2), i * w + 3); if (R) Q.set(R.subarray(i * rw, i * rw + 3), i * w + 5); if (K) for (let c = 0; c < 4; c++) Q[i * w + 8 + JN[i * 4 + c]] += WG[i * 4 + c]; }
      let a = 0, d = 0; if (U) for (let t = 0; t < I.length; t += 3) for (let q = 0; q < 3; q++) { const x = I[t + q], y = I[t + (q + 1) % 3]; a += Math.hypot(P[x * 3] - P[y * 3], P[x * 3 + 1] - P[y * 3 + 1], P[x * 3 + 2] - P[y * 3 + 2]); d += Math.hypot(U[x * 2] - U[y * 2], U[x * 2 + 1] - U[y * 2 + 1]); }
      /* ağırlıklar aynı üçgen sayısında asıl görüntüye en yakın sonucu verecek biçimde ölçüldü: yüzey yönü .3, dokunun yüzeyde kayması .3 (metre), kemik payı eklemde 8 cm oynamaya göre */
      const uv = d ? a / d * ol / boy * .3 : 0, ag2 = [.3, .3, .3, uv, uv, .24, .24, .24, ...Array(K).fill(.08 / boy)], L = []; let son = I.length;
      for (let h = I.length / 3 * ORAN; h > EN_SON; h *= ORAN) {
        const [r] = S.simplifyWithAttributes(I, P, 3, Q, w, ag2, null, Math.round(h) * 3, 1, ['Prune', 'Permissive']); if (r.length > son * .8) continue; if (r.length < EN_SON * 3) break;
        const c = Uint32Array.from(r), [rm] = C.reorderMesh(c, true, true), eski = new Uint32Array(V); for (let i = 0; i < V; i++) if (rm[i] != 0xffffffff) eski[rm[i]] = i; const T = c.map(i => eski[i]); // köşe önbelleğine uygun sıra, köşe numaraları aynı kalır
        son = r.length; L.push([0, T.length / 3, Buffer.from(T.buffer).toString('base64')]);
      }
      if (L.length) ag.push({ m, p: pi, ad: nd?.name ?? me.name, uc: I.length / 3, b: L });
    })); parentPort.postMessage(ag.length ? { dosya, ic, ad, ag } : null);
  }); parentPort.postMessage(null);
}
