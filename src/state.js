/* Modüllerin paylaştığı oyun durumu */
import { isTouch } from './utils.js';

export const R = 46; // adanın yürünebilir yarıçapı

/** Zorluk: aim = düşman mermilerinin isabet oranı, damage = oyuncunun aldığı her hasar (1 = eski, zor hâli) */
export const EASE = { aim: .6, damage: .6 };

/** Silahlar: mag şarjör, gap iki atış arası (sn), load doldurma (pompalıda fişek başına) */
/* tek: mermi teker teker ya da tarakla dolar (tarak: bir seferde kaç), surgu: her atıştan sonra sürgü çekilir; tep: geri tepme ve sac: saçılma çarpanı; ses: audio.js tınısı */
export const SILAH = {
  akm: { name: 'AKM', mag: 30, gap: .1, load: 1.4, dmg: 34 },
  pompali: { name: 'Pompalı', mag: 6, gap: .82, load: .5, tek: 1, pellets: 9, dmg: 32, near: 7, far: 30, min: .18, limb: 13 }, // dmg: tek saçma, near'e kadar tam, far'da min oranına iner; limb: bu uzaklığa kadar uzuv koparır
  thompson: { name: 'Thompson M1A1', mag: 30, gap: .088, load: 1.45, dmg: 33, tep: .9, ses: 'kalin' },
  sten: { name: 'Sten Mk II', mag: 32, gap: .108, load: 1.5, dmg: 34, tep: .72, ses: 'ince' },
  ppsh: { name: 'PPŞ-41', mag: 71, gap: .067, load: 2, dmg: 24, tep: .62, sac: 1.15, ses: 'ince' },
  m1897: { name: 'M1897 siper tüfeği', mag: 6, gap: .82, load: .5, tek: 1, pellets: 9, dmg: 32, near: 7, far: 30, min: .18, limb: 13 },
  enfield: { name: 'Lee-Enfield No. 4', mag: 10, gap: 1.02, load: .95, tek: 1, tarak: 5, surgu: 1, dmg: 150, ses: 'tufek' },
  mosin: { name: 'Mosin-Nagant 91/30', mag: 5, gap: 1.12, load: 1, tek: 1, tarak: 5, surgu: 1, dmg: 175, ses: 'tufek' },
}; for (const k in SILAH) SILAH[k].ad = k;
export const GUNS = [SILAH.akm, SILAH.pompali];
/** oyuncunun iki silahını değiştirir */
export const arm = (a, b) => { GUNS[0] = SILAH[a]; GUNS[1] = SILAH[b]; };
export const SWAP = .6; // silah değiştirme süresi
export const fullMags = () => GUNS.map(g => g.mag);

/** Oyuncu. ground: ayağının altındaki yükseklik; jet: kalan itiş süresi */
export const P = { wp: 0, mags: fullMags(), swap: 0, rack: false, get ammo() { return this.mags[this.wp]; }, set ammo(v) { this.mags[this.wp] = v; }, hp: 100, reload: 0, cool: 0, kick: 0, aim: false, fire: false, yaw: 0, pitch: 0, vy: 0, y: 1.7, moving: false, sprint: false, lookX: 0, lookY: 0, bob: 0, shake: 0, hurt: 0, since: 9,
  air: false, ground: 0, jet: 0, jetUsed: false, taps: 0, tapAt: -9, nades: 3, toss: 0, duck: 0, low: false }; // toss: bomba atma hareketinden kalan süre, duck: çömelme 0..1, wp: eldeki silah (GUNS), mags: silah başına kalan mermi, swap: silah değiştirmeden kalan süre, rack: doldurma bitince pompa çekilecek
export const NADES = { start: 3, wave: 2, max: 6 };

/** Oyun ve sahne */
export const G = {
  state: 'menu', level: 0, wave: 0, score: 0, best: 0, diff: 1,
  queue: [], spawnT: 0, breakT: 0, msgT: 0, stop: 0, slow: 0, time: 0,
  world: null, solids: [], colliders: [], fronds: [],
  enemies: [], pickups: [], fx: [], nades: [], // nades: havadaki ve yerdeki bombalar
  story: null, // hikâye mekânı açıkken yürütücüsü (story.js)
  floors: [], // hikâyede ayağın altında aranacak yüzeyler
  groundY: () => 0, // (x, z) noktasında zemin yüksekliği
  floorY: () => 0, // peron ve köprü dahil basılan yükseklik
  desk: !isTouch, // klavye-fare ile mi oynanıyor? iPad'de klavye ya da trackpad kullanılınca açılır (input.js)
  keys: {}, move: { x: 0, y: 0 },
};
try { G.best = +localStorage.getItem('adaBest') || 0; } catch (e) {}
