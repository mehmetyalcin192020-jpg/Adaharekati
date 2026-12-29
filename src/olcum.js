/* Hız ölçümü: menüden açılır. Oyunun en ağır yerlerini kendiliğinden gezer, düşman çağırır, olayları başlatır ve kare sürelerini toplar; sonuç tablosu paylaşılabilir.
   Ekran hızı (60 ya da 120) sonucu sınırladığı için her durakta ayrıca "tam kare" ölçülür: aynı görüntü art arda çizilir ve ekran kartının bitirmesi beklenir */
import { $, LOW, clamp } from './utils.js';
import { G, P, fullMags } from './state.js';
import { renderer, scene, camera, render, followSun } from './scene.js';
import { info } from './golge.js';
import { audio } from './audio.js';
import { menuFx } from './menufx.js';
import { showMenu } from './game.js';
import { blast } from './tubes.js';
import { prepLimbs } from './character.js';
import { warm, precompile, sabitle } from './isinma.js';
import { bolgeAc, home } from './story.js';

/** [mekân, bölge, ad, yolun başladığı oran, bölgenin olayı] */
const DURAK = [[0, 0, 'Omaha, kumsal', .12, 'bot'], [2, 4, 'Mandalay, muhafızlar geçidi', .2, 'atis1'], [6, 2, 'Kasserine, uçurum köprüsü', .2, 'gelis'], [8, 1, 'Berlin, yıkık apartman', 0], [9, 2, 'Sidi Haneish, apron', .2, 'zincir']];
const SURE = 12, BAS = .8, BOS = 24, W = $('olcum'), Y = $('olcumY'), T = $('olcumT'), sec = ms => new Promise(r => setTimeout(r, ms)), kv = (v, n = 1) => v.toFixed(n).replace('.', ',');
let no = 0, t = 0, d = null, L = null, bitir = null, ates = 0, bomba = 0; const son = [];

/** @param L kare süreleri (ms), sıralı değil  @returns ortalama FPS, ortanca, en yavaş %5 ve %1 sınırı, en uzun kare, takılma sayısı */
export function ozet(L) { const s = [...L].sort((a, b) => a - b), q = p => s[Math.min(s.length - 1, s.length * p | 0)] ?? 0, m = q(.5); return { fps: s.length ? 1000 * s.length / s.reduce((a, b) => a + b, 0) : 0, orta: m, p95: q(.95), p99: q(.99), en: s.at(-1) ?? 0, takilma: s.filter(v => v > Math.max(33, m * 1.8)).length }; }

/** her karenin başında: oyuncuyu yolda yürütür, çatışmayı canlı tutar */
export function sur(dt) {
  if (!L) return; if (G.state != 'play' || !G.story) { kes('Ölçüm yarıda kesildi: sayfa arka plana geçti ya da oyun durdu.'); return; }
  const S = G.story, A = S.W, N = S.B.nav, Q = S.squad, c = camera.position; t += dt; P.hp = 100; P.air = false; P.vy = 0; P.aim = false; P.pitch = 0; G.keys = {}; G.move.x = G.move.y = 0;
  if (S.icerde) { const n = 6, k = clamp(t / SURE * n | 0, 0, n - 1), q = N.yer(N.hucre[N.hucre.length * (k + .5) / n | 0]); c.x = q.x; c.z = q.z; P.y = q.y + 1.7; P.yaw = t * .9; }
  else { const s = Math.min(A.len - 6, A.len * d[3] + 2 + t * 5.5), q = A.path.at(s, 0, {}); c.x = q.x; c.z = q.z; P.y = A.floor(q.x, q.z) + 1.7; P.yaw = q.a + Math.sin(t * .8) * .7; if (t < dt * 1.5) S.s = s; }
  if (t >= 2 && t - dt < 2 && d[4]) S.sahne.baslat(d[4]);
  P.fire = t % 1.4 < .6; if (P.mags[P.wp] < 3) P.mags = fullMags(); const sag = G.enemies.filter(e => !e.dead);
  if (!Q.wait.length && sag.length < 6) { const g = Q.groups.find(g => g.left.length); if (g) Q.cagir(g); }
  if (t > bomba && sag.length) { bomba = t + 3; const e = sag[0].g.position; blast(e.x, e.y, e.z); }
  Y.textContent = `Hız ölçümü ${son.length + 1}/${DURAK.length}: ${d[2]} · ${Math.max(0, Math.ceil(SURE - t))} sn`;
}
/** her karenin sonunda  @param ms önceki kareden bu yana  @param cpu bu karede işlemcide geçen süre */
export function kare(ms, cpu) { if (!L || t < BAS) return; L.ms.push(ms); L.cpu += cpu; L.tri = Math.max(L.tri, info.tri); L.cizim = Math.max(L.cizim, info.calls); if (t >= SURE) { const r = L; L = null; bitir(r); } }

/** ekran kartı bitene kadar bekleyerek art arda çizim: ms / kare */
function tamKare() { const gl = renderer.getContext(), b = new Uint8Array(4), bir = () => { camera.updateMatrixWorld(); followSun(); render(G.time, 0, 0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); }; for (let i = 0; i < 4; i++) bir(); const t0 = performance.now(); for (let i = 0; i < BOS; i++) bir(); return (performance.now() - t0) / BOS; }

export async function basla() {
  const n = ++no; audio(); son.length = 0; W.hidden = false; T.textContent = ''; $('menu').style.display = 'none'; menuFx();
  try {
    for (d of DURAK) {
      G.state = 'yer'; G.uyku = true; W.dataset.s = 'yukle'; $('hud').style.display = 'none'; Y.textContent = `Hız ölçümü ${son.length + 1}/${DURAK.length}: ${d[2]} yükleniyor…`; await sec(60); if (n != no) return;
      await bolgeAc(d[0], d[1]); if (n != no) return; prepLimbs(); precompile(); await sec(60); if (n != no) return; warm(); sabitle(); await sec(500); if (n != no) return;
      t = bomba = 0; $('hud').style.display = ''; W.dataset.s = 'surus'; G.state = 'play'; const r = await new Promise(ok => { bitir = ok; L = { ms: [], cpu: 0, tri: 0, cizim: 0 }; }); if (n != no) return;
      P.fire = false; G.state = 'yer'; const tam = tamKare(); son.push({ ad: d[2], ...ozet(r.ms), cpu: r.cpu / r.ms.length, tri: r.tri, cizim: r.cizim, tam });
    }
    goster();
  } catch (e) { console.error('ölçüm', e); if (n == no) kes('Ölçüm tamamlanamadı: bir mekân yüklenemedi.'); }
}
export const metin = () => { const c = renderer.domElement, x = renderer.getContext().getExtension('WEBGL_debug_renderer_info'), g = x ? renderer.getContext().getParameter(x.UNMASKED_RENDERER_WEBGL) : '';
  return [`Ada Harekâtı hız ölçümü, ${new Date().toLocaleDateString('tr')}`, `${c.width}×${c.height}, ${LOW ? 'performans' : 'yüksek kalite'}${g ? ', ' + g : ''}`, ...son.map(r => `${r.ad}: ${Math.round(r.fps)} FPS; ortanca ${kv(r.orta)}, %95 ${kv(r.p95)}, %99 ${kv(r.p99)}, en uzun ${Math.round(r.en)} ms; takılma ${r.takilma}; işlemci ${kv(r.cpu)} ms; tam kare ${kv(r.tam)} ms; ${kv(r.tri / 1e6, 2)} M üçgen, ${r.cizim} çizim`)].join('\n'); };
function goster() {
  W.dataset.s = 'sonuc'; G.state = 'yer'; $('hud').style.display = 'none'; Y.textContent = 'Hız ölçümü bitti'; const b = ['Yer', 'FPS', 'Ortanca', 'Yavaş %5', 'Yavaş %1', 'En uzun', 'Takılma', 'İşlemci', 'Tam kare'], satir = (l, bas) => { const r = document.createElement('tr'); r.append(...l.map((v, i) => { const c = document.createElement(bas || !i ? 'th' : 'td'); if (bas || !i) c.scope = bas ? 'col' : 'row'; c.textContent = v; return c; })); return r; };
  const h = document.createElement('thead'), g = document.createElement('tbody'); h.append(satir(b, true)); g.append(...son.map(r => satir([r.ad, Math.round(r.fps), kv(r.orta), kv(r.p95), kv(r.p99), Math.round(r.en), r.takilma, kv(r.cpu), kv(r.tam)]))); T.replaceChildren(h, g); $('olcumP').focus();
}
function kes(yazi) { no++; L = null; bitir = null; P.fire = false; $('hud').style.display = 'none'; showMenu('menu', 'ADA HAREKÂTI', yazi, 'Oyuna başla'); W.hidden = true; home().then(() => { if (yazi && G.state == 'menu') $('mText').textContent = yazi; }); }
$('olcumBtn').onclick = basla;
$('olcumK').onclick = () => kes('');
$('olcumP').onclick = async () => { const text = metin(), b = $('olcumP'); try { if (navigator.share) await navigator.share({ text }); else { await navigator.clipboard.writeText(text); b.textContent = 'Kopyalandı'; } } catch (e) { if (e.name == 'AbortError') return; const a = $('olcumA'); a.hidden = false; a.value = text; a.focus(); a.select(); } };
