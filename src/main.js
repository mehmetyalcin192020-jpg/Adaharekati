/* Giriş noktası ve oyun döngüsü */
import * as THREE from 'three';
import './style.css';
import { $, clamp, rand, isTouch } from './utils.js';
import { G, NADES, P, SWAP, fullMags } from './state.js';
import { renderer, scene, camera, render, adapt, followSun, shadowDirty, shadow, yansimaKur, ayna, post } from './scene.js';
import { loadAssets, suzgec, uyuyan, adaDokulari } from './assets.js';
import { stat as doku } from './doku.js';
import { stat as havuz } from './havuz.js';
import { sea, updateSea } from './sea.js';
import { wind } from './foliage.js';
import { LEVELS, buildLevel, updateFronds, updateTiers, early, later } from './island.js';
import { view } from './gorus.js';
import { gun, updateGun, land, loadGun } from './gun.js';
import { RC, updateRecoil } from './recoil.js';
import { sfx, audio } from './audio.js';
import { updateEffects, dustRing, jetFx, blood, groundBlood } from './effects.js';
import { updateTubes, explode, blast } from './tubes.js';
import { updateNade, throwNade } from './grenade.js';
import { prepLimbs } from './character.js';
import { warm } from './isinma.js';
import { fps } from './fps.js';
import { sur, kare } from './olcum.js';
import { reactHit, spawn, updateEnemy, collide, ray, gone, canSee } from './enemies.js';
import { msg, startWave, startLevel, saveBest, showMenu, menuInfo, shoot, loaded, swapGun } from './game.js';
import { updateHud } from './hud.js';
import { closeStory, buildPlace, choose, bolgeAc, home } from './story.js';
import { updateLook } from './input.js';
import { cast } from './bvh.js';

const clock = new THREE.Clock();
let stepAt = 0, wallDist = 9, frameNo = 0;

const JET = .62, DOWN = new THREE.Vector3(0, -1, 0), FROM = new THREE.Vector3(); let glideT = 0; const HARD = o => !o.userData.crown && o.userData.surf != 'sand';
/** (x, z) altındaki en yüksek yüzey; y: aramanın başladığı yükseklik */
function floorAt(x, z, y) { return cast(G.solids, FROM.set(x, y, z), DOWN, y + .1, HARD)?.point.y ?? 0; }
/** hikâyede: ayağın hemen altındaki yüzey (rampa, basamak, köprü ya da toprak) */
function floorStory(x, z, feet) { const g = G.groundY(x, z); return Math.max(g, cast(G.floors, FROM.set(x, feet + .56, z), DOWN, Math.max(.2, feet + .56 - g))?.point.y ?? -99); }
const UP = new THREE.Vector3(0, 1, 0);
function updatePlayer(dt) {
  const K = G.keys;
  let x = (K.KeyD ? 1 : 0) - (K.KeyA ? 1 : 0) + G.move.x, z = (K.KeyS ? 1 : 0) - (K.KeyW ? 1 : 0) + G.move.y;
  const l = Math.hypot(x, z); if (l > 1) { x /= l; z /= l; }
  P.moving = l > .15; P.sprint = P.moving && !P.aim && !!(K.ShiftLeft || (isTouch && G.move.y < -.95));
  P.lean = x;
  if (P.low && (P.sprint || P.air || P.taps)) P.low = false; P.duck += ((P.low ? 1 : 0) - P.duck) * (1 - Math.exp(-dt * 13));
  const sp = (P.aim ? 3 : P.low ? 2.8 : P.sprint ? 8.5 : 5.5) * (G.story?.yavas?.() ?? 1) * (P.isle ? .25 : 1) * dt, s = Math.sin(P.yaw), c = Math.cos(P.yaw);
  const cam = camera.position, ox = cam.x, oz = cam.z, feet = P.y - 1.7;
  cam.x += (x * c + z * s) * sp; cam.z += (-x * s + z * c) * sp; collide(cam, .45, feet, 12 * dt);
  /* havada ya da bir şeyin üstündeyken engel, nesnenin gerçek yüzeyidir: alçaksa üstüne çıkılır, yüksekse durdurur */
  const high = feet > .02 || P.vy > 0; let floor = 0;
  if (G.story) floor = floorStory(cam.x, cam.z, feet);
  else if (high) {
    const nz = cam.z, start = feet + 6, ok = () => (floor = floorAt(cam.x, cam.z, start)) <= feet + .5;
    if (!ok()) { cam.z = oz; if (!ok()) { cam.x = ox; cam.z = nz; if (!ok()) { cam.z = oz; floor = floorAt(ox, oz, feet + .5); } } }
  }
  /* zıplama; .4 sn içinde ikinci basış: jetpack (yere inene kadar bir kez) */
  const tap = P.taps > 0;
  if (tap && !P.jetUsed && (P.taps > 1 || G.time - P.tapAt < .4)) { P.jet = JET; P.jetUsed = true; P.tapAt = -9; P.vy = Math.max(P.vy, 5); sfx.jet(); land(6); RC.fov.kick(34); dustRing(cam.x, cam.z, 18, 1.8); }
  else { if (tap) P.tapAt = G.time; if ((K.Space || tap) && !P.air) { P.vy = 5; P.air = true; sfx.jump(); } }
  P.taps = 0;
  let thrust = 0;
  if (P.jet > 0) { P.jet -= dt; P.vy += 31 * dt; thrust = 1; P.shake = Math.max(P.shake, .14); }
  P.vy -= 15 * dt; if (G.story && P.vy > 0) { if (cast(G.floors, FROM.set(cam.x, P.y - .2, cam.z), UP, .55 + P.vy * dt)) { P.vy = 0; P.jet = 0; } } // tavan
  if (!thrust && P.jetUsed && K.Space && P.vy < -3.6) { P.vy = Math.min(-3.6, P.vy + 40 * dt); thrust = .55; if ((glideT -= dt) < 0) { glideT = .22; sfx.glide(); } }
  if (thrust) jetFx(cam.x, P.y - 1.05, cam.z, P.yaw, thrust);
  const v = P.vy, was = P.air, foot = P.y - 1.7 + v * dt, snap = !was && v <= 0 && foot - floor < .3; // snap: çatıdan aşağı yürürken yere yapışık kal
  if (foot <= floor || snap) { // 8 m/sn: en dik merdiven koşarak 7,3 ister; altında kalırsa ayak geride kalıp basamaktan düşer
    P.y = foot < floor ? Math.min(floor, Math.max(foot, feet + 8 * dt)) + 1.7 : floor + 1.7;
    if (was && v < -1) { sfx.land(); land(-v); RC.punch.kick(Math.max(v, -12) * .05); if (v < -9) { dustRing(cam.x, cam.z, 16, 1.6); P.shake = Math.max(P.shake, .3); } }
    P.vy = 0; P.air = false; P.jetUsed = false; P.jet = 0;
  } else { P.y = foot + 1.7; P.air = true; }
  if (P.moving && !P.air) { P.bob += sp * 1.7; if (P.bob > stepAt) { stepAt = P.bob + Math.PI; sfx.step(P.sprint); } }
  P.cool -= dt; if (P.fire && !P.isle) shoot();
  if (P.reload > 0) { P.reload -= dt; if (P.reload <= 0) loaded(); }
  if (P.swap > 0) { const a = P.swap; P.swap -= dt; if (a > SWAP / 2 && P.swap <= SWAP / 2) { P.wp = 1 - P.wp; P.cool = 0; } }
  P.since += dt; if (P.since > 5 && P.hp < 60) P.hp = Math.min(60, P.hp + 8 * dt);
}
function updateWave(dt) {
  const alive = G.enemies.filter(e => !e.dead).length;
  if (G.breakT > 0) { G.breakT -= dt; if (G.breakT <= 0) startWave(); }
  else if (G.queue.length) { G.spawnT -= dt; if (G.spawnT <= 0 && alive < 6 + G.level * 2) { spawn(G.queue.shift(), G.diff); G.spawnT = Math.max(.5, 1.6 - G.level * .3 - G.wave * .15); } }
  else if (!alive) {
    if (G.wave < 3) { G.breakT = 4; P.hp = Math.min(100, P.hp + 35); P.mags = fullMags(); P.reload = 0; P.rack = false; P.nades = Math.min(NADES.max, P.nades + NADES.wave); msg(`Dalga temizlendi! +35 can, +${NADES.wave} bomba`, 2.5); sfx.tone(440, 880, .3, .12, 'triangle'); }
    else {
      saveBest();
      if (G.level < 2) showMenu('next', 'ADA TEMİZ!', `Sıradaki: ${LEVELS[G.level + 1].name}.`, 'Sonraki bölüm');
      else showMenu('win', 'ZAFER!', 'Üç adayı da kurtardın.', 'Tekrar oyna');
    }
  }
}
function update(dt) {
  if (G.story?.film) return; // kapanış filmi: oyuncu ve düşmanlar durur
  updatePlayer(dt); updateTubes(dt); updateNade(dt); G.story ? G.story.tick(dt) : updateWave(dt); if (G.state != 'play') return;
  G.stop = Math.max(0, G.stop - dt); G.slow = Math.max(0, G.slow - dt); const wdt = G.stop > 0 ? dt * .12 : G.slow > 0 ? dt * .3 : dt; // vuruş anı donması yalnızca düşmanları yavaşlatır
  G.enemies.forEach(e => { updateEnemy(e, wdt); if (e.dead) e.deadT += dt - wdt; }); // ceset süresi ağır çekimde uzamaz
  G.enemies = G.enemies.filter(e => { if (gone(e)) { scene.remove(e.g); e.body.dispose(); return false; } return true; });
  G.pickups = G.pickups.filter(p => {
    p.rotation.y += 2 * dt; const y = p.userData.y ?? 0; p.position.y = y + .5 + Math.sin(G.time * 4) * .1;
    if (P.hp < 100 && Math.abs(P.y - 1.7 - y) < 1.5 && Math.hypot(p.position.x - camera.position.x, p.position.z - camera.position.z) < 1.3) { P.hp = Math.min(100, P.hp + 30); sfx.tone(600, 1200, .25, .12, 'sine'); scene.remove(p); return false; } return true;
  });
  if (++frameNo % 3 == 0) wallDist = cast(G.solids, camera.position, camera.getWorldDirection(FROM), 1.2)?.distance ?? 9;
}
/* Bir karede çıkan hata oyunu durdurmasın: kare atlanır, sonraki kare yine çizilir. Aynı hata bir kez yazılır */
const hatalar = new Set(); function hataYaz(e) { const s = String(e?.stack ?? e); if (!hatalar.has(s)) { hatalar.add(s); console.error('kare hatası', e); } }
const dene = (f, dt) => { try { f(dt); } catch (e) { hataYaz(e); } }, hikaye = dt => G.story.update(dt), BAK = { x: 0, y: 0 };
const elde = dt => { BAK.x = P.lookX; BAK.y = P.lookY; updateGun(dt, BAK, wallDist); updateEffects(dt, renderer.domElement.height); };
function frame() { requestAnimationFrame(frame); try { ciz(); } catch (e) { hataYaz(e); } }
function ciz() {
  const t0 = performance.now(), raw = clock.getDelta(), dt = Math.min(raw, .05), run = G.state != 'pause'; G.time += dt; sur(dt);
  updateLook(dt); if (G.state == 'play') dene(update, dt); // düşman ya da olay hatası kamerayı ve çizimi durdurmaz
  updateSea(G.time); wind.time.value = G.time; updateFronds(dt);

  if (run) updateRecoil(dt); 
  camera.position.y = P.y - P.duck * .74 + (P.moving && !P.air ? Math.sin(P.bob * 2) * .035 : 0) + RC.punch.x * .25;
  RC.rattle *= Math.exp(-dt * 22); P.shake = Math.max(0, P.shake - dt * 1.1); const q = P.shake * .06, t = G.time;
  camera.rotation.set(clamp(P.pitch + RC.p + RC.punch.x * .5 + Math.sin(t * 61) * q + rand(-1, 1) * RC.rattle, -1.5, 1.5), P.yaw + RC.y + Math.cos(t * 53) * q + rand(-1, 1) * RC.rattle * .7, RC.tilt.x * .5 + Math.sin(t * 47) * q * .6 + (G.story?.egim ?? 0));
  const fov = P.aim && P.reload <= 0 ? 48 : P.jet > 0 ? 88 : P.sprint ? 79 : 75; baseFov += (fov - baseFov) * (1 - Math.exp(-dt * 14)); camera.fov = baseFov + RC.fov.x; camera.updateProjectionMatrix();
  P.kick = Math.max(0, P.kick - dt * 9);
  if (run) dene(elde, dt);
  P.lookX = P.lookY = 0;
  dene(updateHud, dt);
  camera.updateMatrixWorld(); updateTiers(camera); if (G.story) dene(hikaye, dt); camera.updateMatrixWorld(); // çizim listeleri bu karenin kadrajıyla kurulur: hızlı dönüşte kenar boş kalmaz
  if (!G.uyku) if (menuEl.style.display == 'none' || G.state == 'pause' || G.state == 'dead') { followSun(); render(G.time, P.hp < 30 && G.state == 'play' ? 1 - P.hp / 30 : 0, P.hurt); adapt(raw * 1000); } // ana menünün kapağı ekranı bütünüyle örter: arkası çizilmez
  const ms = performance.now() - t0; fps(raw * 1000, ms, menuEl.style.display == 'none'); kare(raw * 1000, ms);
}
const menuEl = $('menu'); let baseFov = 75, ready = false;

/* yeniden yayınlanınca bölümü koru */
const hot = window.claude?.hot;
/* Cihaz bellek darlığında ekran kartı bağlantısını kesebilir: görüntü son karede donar. Oyuncuya söylenir, sayfa yenilenince aynı bölgeden sürer */
const KALAN = 'adaKalan'; renderer.domElement.addEventListener('webglcontextlost', () => {
  try { sessionStorage.setItem(KALAN, JSON.stringify(G.story ? { yer: G.story.L.id, sira: G.story.sira } : { ada: G.level })); } catch (e) {}
  showMenu('kayip', 'GÖRÜNTÜ KESİLDİ', 'Cihaz ekran kartı belleğini geri aldı. Yenile, kaldığın bölgeden sür. Sık olursa menüden Performans görüntüsünü seç.', 'Yenile ve devam et');
});
function surdur() { let k = null; try { k = JSON.parse(sessionStorage.getItem(KALAN)); sessionStorage.removeItem(KALAN); } catch (e) {} return k; }
hot?.snapshot?.(() => ({ level: G.level, score: G.score }));
function boot(d) {
  const k = surdur(); G.level = d?.level || k?.ada || 0; G.score = d?.score || 0; if (G.state == 'menu') menuInfo(); buildLevel(G.level); camera.position.set(0, 1.7, 0);
  G.colliders = G.colliders.filter(c => Math.hypot(c.x, c.z) > c.r + 1); warm(); clock.getDelta(); ready = true; prepLimbs(); later(); requestAnimationFrame(frame); if (k?.yer != null) choose(k.yer, true, k.sira);
}
yansimaKur([sea, gun]); menuInfo(); const go = $('go'), label = go.textContent; go.disabled = true; go.textContent = 'Yükleniyor… %0';
suzgec(Math.min(16, renderer.capabilities.getMaxAnisotropy())); loadAssets(p => { go.textContent = `Yükleniyor… %${Math.round(p * 100)}`; go.style.setProperty('--p', p); }, Math.min(8, renderer.capabilities.getMaxAnisotropy()), early).then(() => {
  loadGun(); hot?.ready ? hot.ready(boot) : boot(hot?.data); if (G.state == 'yer') return; go.disabled = false; go.textContent = label;
}).catch(e => { console.error('oyun dosyaları yüklenemedi', e); go.textContent = 'Yüklenemedi: sayfayı yenile'; });
window.__game = { ready: () => ready, audio, P, G, RC, camera, scene, renderer, spawn, get state() { return G.state; }, get enemies() { return G.enemies; }, startLevel, startWave, explode, blast, throwNade, swapGun, react: reactHit, fx: { blood, groundBlood }, choose, buildPlace, bolgeAc, canSee, ray, shadowDirty, doku, havuz, cast, uyuyan, adaDokulari, home, view, render, golge: shadow, ayna, post };
