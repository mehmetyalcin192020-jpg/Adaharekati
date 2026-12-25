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
