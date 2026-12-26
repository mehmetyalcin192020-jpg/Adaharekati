/* Geri tepme: kamera açısı, silahın yayları ve saçılma */
import { G, GUNS, P } from './state.js';
import { Spring, rand, clamp } from './utils.js';

export const RC = {
  heat: 0, shots: 0, idle: 9, rattle: 0,            // heat: 0..1 seri ateş ısısı
  tp: 0, ty: 0, p: 0, y: 0,               // kameraya eklenen geri tepme (hedef ve anlık)
  back: new Spring(420, 26), up: new Spring(300, 20), roll: new Spring(240, 15), side: new Spring(260, 18),
  punch: new Spring(170, 16), tilt: new Spring(140, 14), // vurulunca ve yere inince kamera
  fov: new Spring(260, 22),
};
/** Ateşin o anki saçılması (radyan) */
export function spread() {
  const air = P.air ? .03 : 0; const g = GUNS[P.wp]; if (g.pellets) return (P.aim ? .034 : .055) + (P.moving ? (P.sprint ? .02 : .008) : 0) + air * .5; // pompalı: saçma konisi
  if (g.surgu) return P.aim ? .0009 + (P.moving ? .004 : 0) + air * .5 : .02 + (P.moving ? (P.sprint ? .03 : .014) : 0) + air; // tüfek: nişan alınca çok isabetli
  return (g.sac ?? 1) * (P.aim ? .0025 + RC.heat * .007 + (P.moving ? .003 : 0) + air * .5 : .012 + RC.heat * .02 + (P.moving ? (P.sprint ? .026 : .014) : 0) + air);
}
export function fireRecoil() {
  const a = P.aim, k = G.desk ? 1 : .72;                       // dokunmatikte telafi zor: daha yumuşak
  const g = GUNS[P.wp], t = g.tep ?? 1; if (g.tek) { // pompalı ve sürgülü tüfek: tek, ağır tepme
    const up = (a ? .05 : .062) * k, side = rand(-.012, .012) * k; RC.tp += up * .85; RC.ty += side * .7; P.pitch = clamp(P.pitch + up * .15, -1.3, 1.3); P.yaw += side * .3;
    RC.back.kick(a ? 2.4 : 3.5); RC.up.kick(a ? 1.5 : 4.2); RC.roll.kick(rand(-1, 1) * (a ? 1 : 2.4)); RC.side.kick(rand(-1, 1) * .2); RC.punch.kick(.35 * k); RC.fov.kick(a ? -26 : -44); RC.rattle = (a ? .003 : .0055) * k; RC.heat = Math.min(1, RC.heat + .45); RC.shots++; RC.idle = 0; return;
  }
  const up = (RC.shots == 0 ? 1.35 : 1 - RC.heat * .5) * (a ? .0105 : .016) * k * t;
  const side = (Math.sin(RC.shots * .62) * .0062 * RC.heat + rand(-.0022, .0022)) * (a ? .8 : 1.1) * k * t; // önce yukarı, sonra sağa sola
  RC.tp += up * .78; RC.ty += side * .6; P.pitch = clamp(P.pitch + up * .22, -1.3, 1.3); P.yaw += side * .4;
  RC.back.kick((a ? 1.15 : 1.9) * (t + 1) / 2); RC.up.kick(a ? .55 : 2.1); RC.roll.kick(rand(-1, 1) * (a ? .5 : 1.5)); RC.side.kick(rand(-1, 1) * (a ? .05 : .18));
  RC.fov.kick(a ? -10 : -22); RC.rattle = (a ? .0011 : .0024) * k; // namlu patlamasının ince titreşimi
  RC.heat = Math.min(1, RC.heat + .12); RC.shots++; RC.idle = 0;
}
/** Oyuncu nişanı aşağı çekiyorsa önce geri tepmeyi yer */
export function absorb(dPitch) {
  if (dPitch < 0 && RC.tp > 0) { const u = Math.min(RC.tp, -dPitch); RC.tp -= u; RC.p = Math.max(0, RC.p - u); return dPitch + u; }
  return dPitch;
}
export function updateRecoil(dt) {
  RC.idle += dt;
  if (RC.idle > .11) { const k = Math.exp(-dt * 7.5); RC.tp *= k; RC.ty *= k; RC.heat = Math.max(0, RC.heat - dt * 2.6); if (RC.heat == 0) RC.shots = 0; }
  const f = 1 - Math.exp(-dt * 38); RC.p += (RC.tp - RC.p) * f; RC.y += (RC.ty - RC.y) * f;
  for (const s of [RC.back, RC.up, RC.roll, RC.side, RC.punch, RC.tilt, RC.fov]) s.update(dt);
}
export function resetRecoil() { RC.rattle = RC.heat = RC.shots = RC.tp = RC.ty = RC.p = RC.y = 0; for (const s of [RC.back, RC.up, RC.roll, RC.side, RC.punch, RC.tilt, RC.fov]) s.set(0); }
