// ana menünün hareketli katmanı: uçuşan korlar, sürüklenen duman, uzak patlamalar. Yalnız asker kapağı görünürken çalışır.
const $ = id => document.getElementById(id), menu = $('menu'), cv = $('kor'), c = cv.getContext('2d');
const calm = matchMedia('(prefers-reduced-motion:reduce)');
let seed = 7; const rnd = (a, b) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; }; // oyunun rastgeleliğine dokunmaz
let W = 0, H = 0, k = 1, last = 0, id = 0, boom = 2.5, hot = 0; const em = [], sm = [];
/** parlak çekirdekli kor ve yumuşak duman lekesi: bir kez çizilir */
const sprite = (n, f) => { const s = document.createElement('canvas'); s.width = s.height = n; f(s.getContext('2d'), n); return s; };
const glow = sprite(64, (g, n) => { const r = g.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); r.addColorStop(0, '#fff3cf'); r.addColorStop(.16, '#ffb14a'); r.addColorStop(.4, 'rgba(255,96,20,.34)'); r.addColorStop(1, 'rgba(255,60,0,0)'); g.fillStyle = r; g.fillRect(0, 0, n, n); });
const puff = sprite(256, (g, n) => { for (let i = 0; i < 46; i++) { const a = rnd(0, 6.28), d = rnd(0, .27) * n, x = n / 2 + Math.cos(a) * d, y = n / 2 + Math.sin(a) * d, q = rnd(.1, .23) * n, r = g.createRadialGradient(x, y, 0, x, y, q); r.addColorStop(0, 'rgba(34,29,26,.13)'); r.addColorStop(1, 'rgba(34,29,26,0)'); g.fillStyle = r; g.fillRect(0, 0, n, n); } });
const ember = burst => { const near = rnd(0, 1) < .16; return { x: burst ? rnd(.5, .95) * W : rnd(-.1, 1.02) * W, y: burst ? rnd(.35, .6) * H : H * rnd(.75, 1.08), vx: burst ? rnd(-190, 130) : rnd(-46, 16), vy: burst ? rnd(-300, -40) : rnd(-150, -46), r: near ? rnd(5, 10) : rnd(1.6, 4.2), t: 0, l: burst ? rnd(1, 2.4) : rnd(2.5, 6), p: rnd(0, 6), s: rnd(1, 3) }; };
function size() { k = Math.min(devicePixelRatio || 1, 1.5); W = innerWidth; H = innerHeight; cv.width = W * k; cv.height = H * k; }
function frame(now) {
  id = 0; if (!on()) return; id = requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; if (innerWidth != W || innerHeight != H) size();
  const u = Math.min(W, H) / 800 + .35, n = Math.round(46 + W * H / 26000); while (em.length < n) em.push(ember());
  boom -= dt; if (boom <= 0) { boom = rnd(4.5, 9); hot = 1; menu.classList.remove('patla'); void menu.offsetWidth; menu.classList.add('patla'); $('flas').style.setProperty('--fx', rnd(48, 92) + '%'); for (let i = 0; i < 46; i++) em.push(ember(true)); } hot = Math.max(0, hot - dt * 1.4);
  c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, W, H);
  while (sm.length < 7) sm.push({ x: rnd(-.2, 1.1) * W, y: rnd(.62, 1.05) * H, r: rnd(.28, .6), v: rnd(9, 30), a: rnd(0, 6.28), w: rnd(-.05, .05), q: rnd(.45, .85) });
  for (const s of sm) { s.x += s.v * dt; s.a += s.w * dt; const R = s.r * Math.max(W, H * .8); if (s.x - R / 2 > W) s.x = -R / 2; c.save(); c.globalAlpha = s.q; c.translate(s.x, s.y); c.rotate(s.a); c.drawImage(puff, -R / 2, -R / 2, R, R); c.restore(); }
  c.globalCompositeOperation = 'lighter';
  for (let i = em.length - 1; i >= 0; i--) { const e = em[i]; e.t += dt; if (e.t > e.l || e.y < -30) { if (em.length > n) em.splice(i, 1); else em[i] = ember(); continue; }
    e.vx += Math.sin(e.t * e.s * 2 + e.p) * 70 * dt - 6 * dt; e.vx *= 1 - .5 * dt; e.vy += (-70 - e.vy) * .5 * dt; e.x += e.vx * u * dt; e.y += e.vy * u * dt;
    const q = e.t / e.l, a = Math.min(1, e.t * 5) * (1 - q * q) * (.72 + .28 * Math.sin(e.t * 17 * e.s + e.p)), r = e.r * u * (1 - q * .4) * 2.6; if (a <= 0) continue; c.globalAlpha = Math.min(1, a); const an = Math.atan2(e.vy, e.vx), l = 1 + Math.min(2.4, Math.hypot(e.vx, e.vy) / 130); c.save(); c.translate(e.x, e.y); c.rotate(an); c.drawImage(glow, -r * l, -r, r * 2 * l, r * 2); c.restore(); }
  c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
}
const on = () => menu.dataset.kapak == '0' && menu.style.display != 'none' && !calm.matches && !document.hidden;
/** menü durumu değişince çağrılır */
export function menuFx() { if (!on()) { c.clearRect(0, 0, cv.width, cv.height); return; } if (!id) { last = performance.now(); id = requestAnimationFrame(frame); } }
document.addEventListener('visibilitychange', menuFx); calm.addEventListener?.('change', menuFx);
/* fare gezince katmanlar hafifçe ayrışır */
menu.addEventListener('pointermove', e => { if (e.pointerType != 'mouse' || menu.dataset.kapak != '0') return; menu.style.setProperty('--px', (e.clientX / innerWidth - .5).toFixed(3)); menu.style.setProperty('--py', (e.clientY / innerHeight - .5).toFixed(3)); });
