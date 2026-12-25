/* Modüllerin paylaştığı oyun durumu */
import { isTouch } from './utils.js';

export const R = 46; // adanın yürünebilir yarıçapı

/** Zorluk: aim = düşman mermilerinin isabet oranı, damage = oyuncunun aldığı her hasar (1 = eski, zor hâli) */
export const EASE = { aim: .6, damage: .6 };

/** Oyuncu. ground: ayağının altındaki yükseklik; jet: kalan itiş süresi */
export const P = { hp: 100, ammo: 30, reload: 0, cool: 0, kick: 0, aim: false, fire: false, yaw: 0, pitch: 0, vy: 0, y: 1.7, moving: false, sprint: false, lookX: 0, lookY: 0, bob: 0, shake: 0, hurt: 0, since: 9,
  air: false, ground: 0, jet: 0, jetUsed: false, taps: 0, tapAt: -9, nades: 3, toss: 0, duck: 0, low: false }; // toss: bomba atma hareketinden kalan süre, duck: çömelme 0..1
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
