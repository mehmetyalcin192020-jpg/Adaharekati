export const $ = id => document.getElementById(id);
export const rand = (a, b) => a + Math.random() * (b - a);
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** Dokunmatik ekranlı cihaz. iPad kendini Mac diye tanıtır, trackpad takılıyken de "ince imleç" diyebilir */
export const isTouch = matchMedia('(pointer:coarse)').matches || (navigator.maxTouchPoints > 1 && /Mac|iPad/.test(navigator.platform));

/** Sönümlü yay: geri tepme, sarsıntı ve isabet tepkilerinin ortak hareketi. */
export class Spring {
  constructor(k = 200, d = 18) { this.k = k; this.d = d; this.x = 0; this.v = 0; }
  kick(v) { this.v += v; }
  set(x) { this.x = x; this.v = 0; }
  update(dt, target = 0) {
    const n = Math.ceil(dt / 0.008), h = dt / n; // düşük FPS'te de kararlı kalsın
    for (let i = 0; i < n; i++) { this.v += ((target - this.x) * this.k - this.v * this.d) * h; this.x += this.v * h; }
    return this.x;
  }
}

/* Görüntü kalitesi: varsayılan yüksek; menüden "Performans" seçilince hatırlanır (depolama kapalıysa window.name yeter) */
const saved = () => { try { const v = localStorage.getItem('adaKalite'); if (v) return v; } catch (e) {} return /^kalite:/.test(window.name) ? window.name.slice(7) : 'yuksek'; };
export const LOW = saved() == 'performans';
export function toggleQuality() { const v = LOW ? 'yuksek' : 'performans'; window.name = 'kalite:' + v; try { localStorage.setItem('adaKalite', v); } catch (e) {} location.reload(); }
/** dokuların en büyük kenarı: tablette yalnızca YAKIN listesindekiler 4096 kalır */
export const MAXTEX = LOW ? 1024 : isTouch ? 2048 : 4096;
/** oyuncunun yakından gördükleri: elindeki silah, kolları, askerler ve 4K yüzeyler (z_…4). Pürüz haritaları 2048 yeter */
const YAKIN = /^((el|kol|akm|pompali|thompson|m1897|sten|enfield|ppsh|mosin|al|ja|rusher|gunner|heavy|boss)_(renk|normal)|z_\w+4$|(kum|cim|orman)_renk4)/;
export const kenar = ad => LOW ? 1024 : YAKIN.test(ad) ? 4096 : MAXTEX;
