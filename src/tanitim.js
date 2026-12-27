/* Mekân tanıtım videosu: yükleme sürerken tam ekran oynar; dokunma, tıklama ya da tuşla geçilir */
const $ = id => document.getElementById(id), W = $('tanitim'), V = $('tanitimV'), Y = $('tanitimY'), GEC = 450;
let no = 0, t0 = 0, bekci = 0, adres = '';
export const tanitimAcik = () => !W.hidden;
/** Tıklama/tuş olayının içinden, beklemeden çağrılmalı: Safari sesli oynatmaya yalnız o anda izin verir */
export function tanit(i) {
  const n = ++no, url = `./assets/video/yer${i}.mp4`; temizle(); W.hidden = false; W.className = ''; Y.textContent = ''; t0 = performance.now(); V.muted = false; V.src = url; document.activeElement?.blur();
  let kez = 0; const oyna = (k = kez) => V.play().catch(e => { if (n != no || k != kez) return; if (e.name == 'NotAllowedError' && !V.muted) { V.muted = true; return oyna(); } if (e.name != 'AbortError') hata(); });
  const hata = async () => {  // parça parça (Range) veremeyen sunucu: dosyayı bütün indir, öyle oynat
    if (n != no) return; if (kez > 1) return kapat(n); if (kez) return; kez = 1;  // aynı hata iki yoldan gelir (olay + reddedilen play)
    try { const r = await fetch(url); if (!r.ok) throw r.status; const b = await r.blob(); if (n != no) return; kez = 2; V.src = adres = URL.createObjectURL(new Blob([b], { type: 'video/mp4' })); oyna(); } catch { kapat(n); }
  };
  V.onerror = hata; V.onended = () => kapat(n); V.onplaying = () => { if (n == no) W.classList.add('basladi'), clearTimeout(bekci); };
  const nobet = () => { clearTimeout(bekci); bekci = setTimeout(() => { if (n == no && !document.hidden) kapat(n); }, 12000); };  // yavaş bağlantı: 12 sn boyunca başlayamaz ya da takılı kalırsa bekletmeden menüye döner
  V.onwaiting = () => { if (n == no) nobet(); }; nobet(); oyna();
}
/** yükleme durumu, sağ üst köşede */
export function tanitimDurum(s) { if (!W.hidden) Y.textContent = s; }
function temizle() { clearTimeout(bekci); V.onerror = V.onended = V.onplaying = V.onwaiting = null; V.pause(); V.removeAttribute('src'); V.load(); if (adres) URL.revokeObjectURL(adres), adres = ''; }
function kapat(n = no) {
  if (n != no || W.hidden || W.classList.contains('bitti')) return; W.classList.add('bitti'); const m = ++no, v0 = V.volume; let k = 0;
  const f = () => { if (m != no) return; k = Math.min(1, k + .08); try { V.volume = v0 * (1 - k); } catch {} if (k < 1) return setTimeout(f, 30); temizle(); V.volume = 1; W.hidden = true; }; f();
}
const gec = e => { if (W.hidden) return; e.stopImmediatePropagation(); if (e.cancelable) e.preventDefault(); if (e.repeat || performance.now() - t0 < GEC) return; kapat(); };
W.addEventListener('click', gec); addEventListener('keydown', e => { if (!W.hidden && !e.metaKey && !e.ctrlKey && !e.altKey) gec(e); }, true); addEventListener('keyup', e => { if (!W.hidden) e.stopImmediatePropagation(); }, true);
document.addEventListener('visibilitychange', () => { if (W.hidden || !V.currentSrc || W.classList.contains('bitti')) return; document.hidden ? V.pause() : V.play().catch(() => kapat()); });
