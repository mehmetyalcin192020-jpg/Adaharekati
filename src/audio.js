/* Ses: örnek dosyası varsa onu, yoksa sentezlenmiş karşılığını çalar. */
import { rand, clamp } from './utils.js';
import { camera } from './scene.js';
import { P } from './state.js';

let ac, out, verb, noiseBuf;
const bufs = {};
const files = (n, k) => Array.from({ length: k }, (_, i) => n + (k > 1 ? i + 1 : ''));
const SAMPLES = { shot: files('atis', 5), magOut: files('sarjor_cikar', 1), magIn: files('sarjor_tak', 1), bolt: files('kurma', 1), hit: files('et', 4), armor: files('zirh', 2), wood: files('tahta', 3), rock: files('tas', 3), fall: files('dus', 2), step: files('adim', 6), boom: files('patlama', 2), pain: files('aci', 5, 'mp3'), death: files('olum', 6, 'mp3') };

export function audio() {
  try {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      noiseBuf = ac.createBuffer(1, ac.sampleRate, ac.sampleRate);
      const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const comp = ac.createDynamicsCompressor(); comp.threshold.value = -12; comp.ratio.value = 6; comp.attack.value = .002; comp.release.value = .12;
      out = ac.createGain(); out.gain.value = .5; out.connect(comp).connect(ac.destination);
      // açık alan yankısı
      const n = ac.sampleRate * 1.3 | 0, ir = ac.createBuffer(2, n, ac.sampleRate);
      for (let c = 0; c < 2; c++) { const a = ir.getChannelData(c); let lp = 0; for (let i = 0; i < n; i++) { const t = i / n; lp += ((Math.random() * 2 - 1) - lp) * (.5 - t * .42); a[i] = lp * Math.pow(1 - t, 3.2); } }
      const cv = ac.createConvolver(); cv.buffer = ir; verb = ac.createGain(); verb.gain.value = .5; verb.connect(cv).connect(out);
      loadSamples();
    }
    ac.resume();
  } catch (e) { console.warn('ses açılamadı', e); }
}
async function loadSamples() {
  const J = await fetch('./assets/sfx/sesler.json').then(r => r.json()).catch(() => ({})), raw = s => { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < o.length; i++) o[i] = b.charCodeAt(i); return o.buffer; }; // hepsi tek dosyada: ses/paketle.mjs
  await Promise.all(Object.entries(SAMPLES).map(async ([k, list]) => {
    const r = await Promise.all(list.map(async n => J[n] ? ac.decodeAudioData(raw(J[n])).catch(() => null) : null));
    const ok = r.filter(Boolean); if (ok.length) bufs[k] = ok;
  }));
}

/** Dünyadaki bir noktaya göre ses yolu: uzaklıkla kısılır ve boğuklaşır, sağa/sola kayar */
function at(pos, vol = 1, wet = .25) {
  const g = ac.createGain(); let end = g;
  if (pos) {
    const dx = pos.x - camera.position.x, dz = pos.z - camera.position.z, d = Math.hypot(dx, dz);
    const side = d > .5 ? (dx * Math.cos(P.yaw) - dz * Math.sin(P.yaw)) / d : 0;
    const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = clamp(18000 / (1 + d * .09), 900, 18000);
    const p = ac.createStereoPanner(); p.pan.value = side * .75;
    g.gain.value = vol / (1 + d * .11); g.connect(f).connect(p); end = p; wet *= 1 + d * .05;
  } else g.gain.value = vol;
  end.connect(out);
  if (wet) { const w = ac.createGain(); w.gain.value = wet; end.connect(w).connect(verb); }
  return g;
}
function hiss(to, { dur = .1, type = 'lowpass', f0 = 4000, f1 = 200, q = .7, vol = 1, delay = 0, attack = 0 }) {
  const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(), t = ac.currentTime + delay;
  s.buffer = noiseBuf; s.loop = true; f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
  if (attack) { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + attack); } else g.gain.setValueAtTime(vol, t);
  g.gain.exponentialRampToValueAtTime(.0008, t + dur); s.connect(f).connect(g).connect(to); s.start(t, Math.random() * .6, dur + .02);
}
function osc(to, { f0, f1 = f0, dur = .1, vol = .2, type = 'sine', delay = 0 }) {
  const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + delay; o.type = type;
  o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + dur);
  o.connect(g).connect(to); o.start(t); o.stop(t + dur);
}
function play(name, to, vol = 1, rate = 1) {
  const l = bufs[name]; if (!l) return false;
  const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = l[Math.random() * l.length | 0]; s.playbackRate.value = rate * rand(.96, 1.04); g.gain.value = vol; s.connect(g).connect(to); s.start(); return true;
}
/** Metalik "çıt": şarjör ve kurma kolu */
const click = (to, f, vol, delay = 0) => { hiss(to, { dur: .035, type: 'bandpass', f0: f, f1: f * .7, q: 3, vol, delay }); osc(to, { f0: f * .55, f1: f * .4, dur: .03, vol: vol * .25, type: 'triangle', delay }); };

const def = o => Object.fromEntries(Object.entries(o).map(([k, f]) => [k, (...a) => { if (ac && ac.state == 'running') f(...a); }]));
export const sfx = def({
  /** Kendi tüfeğin, katman katman: çatırtı + örnek kayıt + göğse vuran bas + açık alanda uzayan kuyruk. @param left kalan mermi */
  shot(heat = 0, left = 30, ses = '') {
    if (ses == 'tufek') { // sürgülü tüfek: tek, sert ve uzun yankılı
      const g = at(null, 1.1, .48), k = rand(.97, 1.03); hiss(g, { dur: .018, type: 'highpass', f0: 5200 * k, f1: 2600, vol: .55 }); play('shot', g, 1, .78 * k); play('boom', g, .22, 2.3 * k); osc(g, { f0: 160 * k, f1: 30, dur: .22, vol: .95 }); hiss(g, { dur: .85, f0: 1900, f1: 110, vol: .24, delay: .035 });
      for (const [d, pan, v] of [[.24, -.8, .13], [.43, .8, .09]]) { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(g); hiss(p, { dur: .45, f0: 900, f1: 110, vol: v, delay: d * k, attack: .02 }); } return;
    }
    const g = at(null, ses == 'ince' ? .85 : 1, .28 + heat * .12), k = rand(.96, 1.04) * (ses == 'ince' ? 1.22 : ses == 'kalin' ? .86 : 1); hiss(g, { dur: .016, type: 'highpass', f0: 4200 * k, f1: 2400, vol: .34 });
    if (!play('shot', g, .82, k)) { hiss(g, { dur: .11, f0: 7500 * k, f1: 350, vol: .75 }); hiss(g, { dur: .3, type: 'bandpass', f0: 900, f1: 160, q: .5, vol: .4, delay: .012 }); }
    osc(g, { f0: 148 * k, f1: 36, dur: .16, vol: .72 }); osc(g, { f0: 74, f1: 30, dur: .24, vol: .3, delay: .012 });
    hiss(g, { dur: .5, f0: 1500, f1: 130, vol: .13, delay: .035 });
    if (heat < .5) for (const [d, pan, v] of [[.19, -.8, .07], [.33, .8, .045]]) { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(g); hiss(p, { dur: .3, f0: 900, f1: 140, vol: v, delay: d * k, attack: .015 }); } // karşı kıyıdan dönen yankı
    click(g, 2500, .06, .045); if (left < 7) osc(g, { f0: 1900 + (7 - left) * 170, dur: .07, vol: .035 + (7 - left) * .012, type: 'triangle', delay: .03 }); // şarjör boşalırken tınlar
  },
  /** pompalı: kalın patlama, göğse vuran bas, uzun kuyruk */
  shotgun() {
    const g = at(null, 1.15, .5), k = rand(.96, 1.04); hiss(g, { dur: .02, type: 'highpass', f0: 3600 * k, f1: 1800, vol: .5 }); play('shot', g, 1, .62 * k); play('shot', g, .5, .84 * k); play('boom', g, .34, 1.9 * k);
    hiss(g, { dur: .2, f0: 5200 * k, f1: 220, vol: .8 }); osc(g, { f0: 118 * k, f1: 27, dur: .3, vol: 1 }); osc(g, { f0: 62, f1: 24, dur: .42, vol: .55, delay: .015 }); hiss(g, { dur: .95, f0: 1100, f1: 90, vol: .26, delay: .04 });
    for (const [d, pan, v] of [[.21, -.8, .13], [.38, .8, .09]]) { const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(g); hiss(p, { dur: .42, f0: 700, f1: 100, vol: v, delay: d * k, attack: .02 }); }
  },
  /** "şak-şak": pompa geri, pompa ileri */
  pump() { const g = at(null, 1, .12); for (const [d, f, v] of [[0, 1500, .75], [.2, 1150, .9]]) { hiss(g, { dur: .085, type: 'bandpass', f0: f * .8, f1: f * 1.6, q: 1.1, vol: .3, delay: d }); click(g, f * 1.25, v, d + .075); osc(g, { f0: 230, f1: 120, dur: .05, vol: .3, delay: d + .075 }); } },
  shellIn() { const g = at(null, 1, .06); hiss(g, { dur: .06, type: 'bandpass', f0: 900, f1: 1500, q: 1.4, vol: .22 }); click(g, 1750 * rand(.94, 1.06), .6, .05); osc(g, { f0: 260, f1: 150, dur: .05, vol: .22, delay: .05 }); },
  hull(pos) { const g = at(pos, .6, .05); for (let i = 0; i < 3; i++) { osc(g, { f0: rand(620, 820), f1: 430, dur: .05, vol: .16 / (i + 1), type: 'triangle', delay: i * rand(.07, .11) }); hiss(g, { dur: .02, type: 'bandpass', f0: 2400, f1: 1500, q: 2, vol: .16 / (i + 1), delay: i * .09 }); } },
  swap() { const g = at(null, .8, .06); hiss(g, { dur: .16, type: 'bandpass', f0: 500, f1: 1300, q: .8, vol: .3, attack: .04 }); click(g, 1500, .3, .16); hiss(g, { dur: .14, type: 'bandpass', f0: 1200, f1: 600, q: .8, vol: .26, delay: .3, attack: .03 }); click(g, 2100, .4, .46); },
  enemyShot(pos, ses) {
    const g = at(pos, ses == 'tufek' ? 1.1 : ses == 'tabanca' ? .75 : .9, ses == 'tufek' ? .55 : .4), k = { tufek: .68, tabanca: 1.18, makineli: .92 }[ses] ?? .85; if (ses == 'tufek') osc(g, { f0: 130, f1: 34, dur: .2, vol: .6 });
    if (play('shot', g, .8, k * rand(.95, 1.05))) return; // daha kalın: kendi silahından ayırt edilsin
    hiss(g, { dur: .16, f0: 3800 * rand(.85, 1.1), f1: 220, vol: .8 }); osc(g, { f0: 140, f1: 45, dur: .13, vol: .5 });
  },
  whiz(pos) { const g = at(pos, .55, .1); hiss(g, { dur: .16, type: 'bandpass', f0: rand(3800, 5200), f1: 1300, q: 7, vol: .9, attack: .03 }); },
  dry() { click(at(null, 1, 0), 3200, .3); },
  magOut() { const g = at(null, 1, .08); if (play('magOut', g)) return; click(g, 1900, .45); hiss(g, { dur: .13, type: 'bandpass', f0: 1200, f1: 2200, q: 1.5, vol: .14, delay: .03 }); },
  magIn() { const g = at(null, 1, .08); if (play('magIn', g)) return; hiss(g, { dur: .07, type: 'bandpass', f0: 1500, f1: 900, q: 1.5, vol: .16 }); click(g, 1300, .6, .06); osc(g, { f0: 190, f1: 90, dur: .06, vol: .3, delay: .06 }); },
  bolt() { const g = at(null, 1, .1); if (play('bolt', g)) return; click(g, 2300, .4); hiss(g, { dur: .07, type: 'bandpass', f0: 2600, f1: 1700, q: 2, vol: .14, delay: .02 }); click(g, 1700, .6, .11); },
  shell(pos) { const g = at(pos, .5, .05), f = rand(3600, 5200); for (let i = 0; i < 3; i++) osc(g, { f0: f * (1 + i * .04), dur: .07 - i * .015, vol: .09 / (i + 1), delay: i * rand(.05, .09) }); },
  /** Bedene isabet: tok darbe + ıslak doku; zırhta metal çınlama */
  hit(pos, armor) {
    const g = at(null, .85, .04), k = rand(.92, 1.08); if (!play('hit', g, .75, k)) hiss(g, { dur: .06, f0: 1700, f1: 260, vol: .5 });
    osc(g, { f0: 165 * k, f1: 52, dur: .09, vol: .55 }); hiss(g, { dur: .075, type: 'bandpass', f0: 1100 * k, f1: 320, q: 1.6, vol: .32, delay: .008 }); hiss(g, { dur: .012, type: 'highpass', f0: 3500, f1: 2500, vol: .22 });
    if (armor) { play('armor', g, .5); osc(g, { f0: rand(1500, 1900), f1: 1150, dur: .12, vol: .12, type: 'triangle' }); }
  },
  /** @param metal miğfere değdi */
  headshot(metal) {
    const g = at(null, 1, .1); play('hit', g, .8, 1.2); hiss(g, { dur: .05, f0: 3600, f1: 380, vol: .55 }); osc(g, { f0: 170, f1: 48, dur: .13, vol: .7 }); hiss(g, { dur: .09, type: 'bandpass', f0: 2100, f1: 500, q: 1.4, vol: .4, delay: .012 });
    if (metal) { play('armor', g, .7, 1.15); for (const [f, v, d] of [[1980, .16, .34], [3170, .1, .26], [4730, .06, .18]]) osc(g, { f0: f * rand(.98, 1.02), f1: f * .985, dur: d, vol: v }); } else osc(g, { f0: 2350, f1: 2250, dur: .16, vol: .12 });
  },
  kill(head) { const g = at(null, .85, .1); osc(g, { f0: 105, f1: 32, dur: .24, vol: .75, delay: .02 }); hiss(g, { dur: .12, f0: 700, f1: 110, vol: .35, delay: .02 }); osc(g, { f0: head ? 880 : 660, f1: head ? 870 : 650, dur: .12, vol: .1, type: 'triangle', delay: .05 }); },
  pain(pos, big) { play('pain', at(pos, 1.5, .12), .75, (big > 1.1 ? .82 : 1) * rand(.93, 1.08)); },
  death(pos, big, silent) { if (!silent) play('death', at(pos, 1.6, .16), .8, (big > 1.5 ? .68 : big > 1.1 ? .8 : 1) * rand(.93, 1.07)); },
  helmDrop(pos, v) { const g = at(pos, .9 * v, .1); play('armor', g, .5, rand(.8, .95)); osc(g, { f0: rand(820, 980), dur: .2, vol: .16, type: 'triangle' }); osc(g, { f0: rand(1500, 1700), dur: .13, vol: .09 }); },
  fall(pos, big) { const g = at(pos, big ? 2 : 1.3, .1); if (play('fall', g)) return; osc(g, { f0: 95, f1: 38, dur: .2, vol: .8 }); hiss(g, { dur: .22, f0: 800, f1: 120, vol: .45 }); },
  boom(pos) {
    const g = at(pos, 2.6, .5); osc(g, { f0: 95, f1: 24, dur: .7, vol: .9 }); hiss(g, { dur: .05, type: 'highpass', f0: 2500, f1: 1200, vol: .5 });
    if (play('boom', g, 1.1, rand(.9, 1.08))) return; hiss(g, { dur: .5, f0: 5200, f1: 160, vol: 1 }); hiss(g, { dur: 1.8, f0: 600, f1: 60, vol: .6, delay: .06 });
  },
  jet() { const g = at(null, 1, .25); hiss(g, { dur: 1.05, type: 'bandpass', f0: 420, f1: 1700, q: .6, vol: .75, attack: .05 }); hiss(g, { dur: .95, f0: 260, f1: 90, vol: 1, attack: .03 }); osc(g, { f0: 60, f1: 150, dur: .6, vol: .25, type: 'sawtooth' }); },
  glide() { hiss(at(null, .5, .1), { dur: .34, type: 'bandpass', f0: 700, f1: 520, q: .7, vol: .4, attack: .08 }); },
  impact(pos, surf) {
    const g = at(pos, 1, .12);
    if ((surf == 'metal' || surf == 'rock') && Math.random() < .4) { const f = rand(2400, 3600); osc(g, { f0: f, f1: f * rand(.35, .55), dur: rand(.25, .45), vol: .07, delay: .02 }); } // seken mermi
    if (surf == 'metal') { osc(g, { f0: rand(900, 1500), f1: 700, dur: .22, vol: .22, type: 'triangle' }); play('armor', g, 1, rand(.9, 1.1)); return; }
    if (surf == 'rock') { if (play('rock', g)) return; hiss(g, { dur: .08, f0: 6500, f1: 700, vol: .45 }); if (Math.random() < .35) osc(g, { f0: rand(2300, 3300), f1: rand(900, 1300), dur: .28, vol: .1 }); }
    else if (surf == 'wood') { if (play('wood', g)) return; hiss(g, { dur: .06, type: 'bandpass', f0: 1100, f1: 420, q: 2, vol: .9 }); osc(g, { f0: 330, f1: 170, dur: .06, vol: .4, type: 'triangle' }); }
    else { if (play('sand', g)) return; hiss(g, { dur: .12, f0: 1500, f1: 260, vol: .5 }); }
  },
  step(run) { const g = at(null, run ? .42 : .26, 0); if (play('step', g)) return; hiss(g, { dur: .1, type: 'bandpass', f0: rand(650, 950), f1: 300, q: .8, vol: .6, attack: .012 }); },
  /* ---------- görevler ve olaylar ---------- */
  gorev() { const g = at(null, .5, .15); osc(g, { f0: 520, dur: .09, vol: .2, type: 'triangle' }); osc(g, { f0: 780, dur: .16, vol: .2, type: 'triangle', delay: .1 }); },
  /** nesneyle uğraşma: bez hışırtısı ve metal tıkırtı */
  kur(pos) { const g = at(pos, 1.6, .06); for (let i = 0; i < 6; i++) { hiss(g, { dur: .12, type: 'bandpass', f0: rand(700, 1300), f1: 600, q: 1, vol: .22, delay: i * .3, attack: .03 }); click(g, rand(1400, 2600), .3, i * .3 + rand(.08, .2)); } },
  kuruldu(pos) { const g = at(pos, 1.4, .1); click(g, 1500, .8); click(g, 2300, .7, .1); osc(g, { f0: 940, dur: .16, vol: .12, type: 'triangle', delay: .12 }); },
  tik(az) { const g = at(null, .55, .05); click(g, az ? 3000 : 2100, .5); if (az) osc(g, { f0: 1250, dur: .07, vol: .16, type: 'square' }); },
  /** bükülen çeliğin iniltisi */
  inilti(pos, d = 2.4, v = 1) { const g = at(pos, 2.2 * v, .6); for (let i = 0; i < 4; i++) { const f = rand(60, 190); osc(g, { f0: f, f1: f * rand(.55, 1.5), dur: d * rand(.5, 1), vol: .16, type: 'sawtooth', delay: i * d * .16 }); } hiss(g, { dur: d, type: 'bandpass', f0: 340, f1: 170, q: 6, vol: .8, attack: .15 }); for (let i = 0; i < 5; i++) hiss(g, { dur: .3, type: 'bandpass', f0: rand(900, 2200), f1: 500, q: 9, vol: .22, delay: rand(0, d) }); },
  /** geminin havuz kapağına çarpması: uzun gümbürtü ve yırtılan sac */
  carpma(pos) { const g = at(pos, 5, .8); osc(g, { f0: 70, f1: 19, dur: 2.2, vol: 1 }); osc(g, { f0: 41, f1: 24, dur: 3, vol: .8, delay: .1 }); play('boom', g, .8, .55); hiss(g, { dur: 2.8, f0: 2400, f1: 90, vol: .8 }); for (let i = 0; i < 9; i++) hiss(g, { dur: rand(.2, .7), type: 'bandpass', f0: rand(600, 2600), f1: 350, q: 8, vol: .4, delay: .1 + i * .22 }); },
  /** yıkılan duvar */
  cokme(pos) { const g = at(pos, 4, .5); osc(g, { f0: 62, f1: 22, dur: 1.6, vol: .8, delay: .5 }); hiss(g, { dur: 3.6, f0: 1500, f1: 110, vol: .8, attack: .5 }); for (let i = 0; i < 12; i++) play('rock', g, rand(.3, .8), rand(.4, .8)); for (let i = 0; i < 9; i++) hiss(g, { dur: .2, f0: rand(700, 1900), f1: 200, vol: .5, delay: .5 + i * rand(.12, .3) }); },
  /** basınçlı su */
  su(pos, d = 1.2, v = 1) { const g = at(pos, 1.6 * v, .3); hiss(g, { dur: d, type: 'bandpass', f0: 1500, f1: 900, q: .5, vol: .5, attack: .2 }); hiss(g, { dur: d, f0: 420, f1: 260, vol: .6, attack: .2 }); },
  /** gemi motoru: kısa vuruşlu uğultu, sürerken yinelenir */
  makine(pos, v = 1) { const g = at(pos, 2.4 * v, .3); for (let i = 0; i < 3; i++) osc(g, { f0: 46, f1: 38, dur: .3, vol: .5, type: 'triangle', delay: i * .28 }); hiss(g, { dur: .95, f0: 260, f1: 180, vol: .5, attack: .2 }); },
  duduk(pos) { const g = at(pos, 3, .7); for (const f of [233, 294, 349]) osc(g, { f0: f, f1: f * .985, dur: 1.7, vol: .12, type: 'sawtooth' }); hiss(g, { dur: 1.7, type: 'bandpass', f0: 1200, f1: 1000, q: .8, vol: .1, attack: .1 }); },
  /** kilise çanı */
  can(pos, v = 1) { const g = at(pos, 3 * v, .7); for (const [f, d, a] of [[196, 3.4, .5], [392, 2.6, .34], [470, 2, .26], [588, 1.5, .2], [784, 1.1, .16], [1180, .6, .1]]) osc(g, { f0: f, f1: f * .997, dur: d, vol: a }); click(g, 1900, .5); },
  mors() { const g = at(null, .35, .05); [1, 1, 3, 1, 3, 3, 1].reduce((t, n) => { osc(g, { f0: 720, dur: n * .07, vol: .3, type: 'square', delay: t }); return t + n * .07 + .07; }, 0); },
  pin() { const g = at(null, 1, .05); click(g, 4200, .4); osc(g, { f0: 3100, f1: 2700, dur: .12, vol: .07, delay: .03 }); },
  toss() { hiss(at(null, .7, 0), { dur: .22, type: 'bandpass', f0: 500, f1: 1500, q: .9, vol: .6, attack: .06 }); click(at(null, .6, .05), 2600, .3, .05); },
  /** seken bomba @param v darbe 0..1 */
  nade(pos, v = 1) { const g = at(pos, 1.3 * v, .1); osc(g, { f0: rand(300, 380), f1: 190, dur: .07, vol: .5, type: 'triangle' }); osc(g, { f0: rand(1500, 1900), dur: .09, vol: .12 }); hiss(g, { dur: .06, f0: 1600, f1: 300, vol: .5 }); },
  jump() { hiss(at(null, .3, 0), { dur: .12, type: 'bandpass', f0: 500, f1: 1100, q: .8, vol: .5, attack: .03 }); },
  land() { const g = at(null, .7, 0); hiss(g, { dur: .13, f0: 900, f1: 150, vol: .5 }); osc(g, { f0: 110, f1: 45, dur: .12, vol: .5 }); },
  hurt() { const g = at(null, 1, 0); osc(g, { f0: 165, f1: 52, dur: .2, vol: .6 }); hiss(g, { dur: .1, f0: 1300, f1: 200, vol: .45 }); },
  tone(f0, f1, dur, vol, type = 'square') { osc(at(null, 1, .1), { f0, f1, dur, vol, type }); },
});
