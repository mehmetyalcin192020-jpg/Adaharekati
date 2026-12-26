/* FPS göstergesi: menüden açılır, seçim hatırlanır. Yarım saniyede bir yenilenir */
import { $ } from './utils.js';
import { renderer } from './scene.js';
import { info } from './golge.js';

const KEY = 'adaFps', box = $('fps'), btn = $('fpsBtn'); let on = false, n = 0, sum = 0, work = 0, worst = 0;
try { on = localStorage.getItem(KEY) == '1'; } catch (e) {}
function show() { box.hidden = !on; btn.textContent = 'FPS göstergesi: ' + (on ? 'Açık' : 'Kapalı'); btn.setAttribute('aria-pressed', on); n = sum = work = worst = 0; box.textContent = '–'; }
btn.onclick = () => { on = !on; try { localStorage.setItem(KEY, on ? '1' : '0'); } catch (e) {} show(); }; show();
/** @param ms iki kare arası süre  @param cpu oyunun bu karede işlemcide harcadığı süre  @param play menü kapalı mı: açıkken kutu gizlenir */
export function fps(ms, cpu, play) {
  if (!on) return; if (box.hidden == play) { box.hidden = !play; n = sum = work = worst = 0; return; } if (!play || ms > 1000) return; n++; sum += ms; work += cpu; if (ms > worst) worst = ms; if (sum < 500) return; const c = renderer.domElement, k = v => v.toFixed(1).replace('.', ',');
  box.textContent = `${Math.round(n * 1000 / sum)} FPS\n${k(sum / n)} ms · en uzun ${Math.round(worst)}\nişlemci ${k(work / n)} ms\n${(info.tri / 1e6).toFixed(2).replace('.', ',')} M üçgen · ${info.calls} çizim\n${c.width}×${c.height}`; n = sum = work = worst = 0;
}
