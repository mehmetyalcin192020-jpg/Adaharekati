/* Görev zinciri: bir bölgeyi geçmek için sırayla yapılanlar. Mekân dosyası adımları verir (olay.js Sahne.adim); adım yoksa bölge eskisi gibi temizlenince açılır.
   Adım türleri: git (bir yere ulaş) · isle (E'yi basılı tutarak nesneyi kullan) · bekle (olay sonuçlansın) · savun (süre boyunca dayan) · kac (süre bitmeden bölgeden çık) */
import { Vector3 } from 'three';
import { G, P } from './state.js';
import { camera } from './scene.js';
import { msg, hurt } from './game.js';
import { sfx } from './audio.js';

const D = new Vector3(), Y = new Vector3(), ERIM = 2.3;
export class Zincir {
  /** @param O sahne  @param bas başlanacak adım: öncekiler oynatılmadan yapılmış sayılır */
  constructor(S, O, bas = 0) { this.S = S; this.O = O; this.l = O.adim.map(a => ({ ...a, nokta: a.nokta?.map(n => ({ ...n })) })); this.i = -1; this.sure = 0; this.p = 0; this.istem = null; for (let k = 0; k < bas; k++) { for (const o of [].concat(this.l[k].olay ?? [])) O.hemen(o); this.l[k].nokta?.forEach((n, i) => n.yap?.(true, i)); this.l[k].hemen?.(O); this.i = k; } this.ileri(); }
  get adim() { return this.l[this.i]; }
  /** bütün adımlar bitti: çıkış açık. Kaçış adımında kapı baştan açıktır */
  get acik() { return !this.adim || this.adim.t == 'kac'; }
  get n() { return this.l.length; }
  /** ekranın üstündeki geri sayım (sn) ya da null */
  get sayac() { const a = this.adim; return a && (a.t == 'kac' || a.t == 'savun') ? Math.max(0, this.sure) : null; }
  ileri() {
    this.adim?.son?.(this.O); this.i++; this.p = 0; this.istem = null; const a = this.adim, S = this.S; S.yN = null; if (!a) return; this.sure = a.sure ?? 0; a.bas?.(this.O); if (a.kayit != null) S.kayit = { sira: S.sira, i: this.i, yer: a.kayit };
    if (this.i && a.duyur !== false) { msg(a.duyur ?? a.ad, 3.2); sfx.gorev?.(); }
  }
  tick(dt) {
    const a = this.adim, S = this.S, O = this.O; this.istem = null; P.isle = false; if (!a) return; const c = camera.position; a.kare?.(O, dt);
    if (a.t == 'git') { const h = a.yer; S.yaz(a.ad, S.icerde ? S.yolGoster(h) : h, 1.2); if (a.s != null ? S.s >= a.s : Math.hypot(h.x - c.x, h.z - c.z) < (a.r ?? 2.6) && Math.abs(P.y - 1.7 - h.y) < 1.8) this.ileri(); return; }
    if (a.t == 'bekle') { S.yaz(a.ad, a.yer, a.dy ?? 1.2); if (O.bitti(a.olay)) this.ileri(); return; }
    if (a.t == 'savun') { const h = a.yer, d = Math.hypot(h.x - c.x, h.z - c.z), ic = d < a.r; if (ic) this.sure -= dt; else if ((this.nT = (this.nT ?? 0) - dt) < 0) { this.nT = 5; msg('Mevziye dön: süre yalnızca orada işler', 2.2); } S.yaz(a.ad, h, 1.4, ic ? '' : 'kizil'); if (this.sure <= 0) this.ileri(); return; }
    if (a.t == 'kac') { if (S.acik == false && this.sure < 25) { S.yaz('Çıkış açılıyor…', S.B.kapi.cikis, 1.2); return; } /* sonraki alan hâlâ yükleniyor: süre bekler */ if (this.sure > 0 && (this.sure -= dt) <= 0) { a.patla?.(O); hurt(1e4); } else if (this.sure > 0) { const s = this.sure; if ((this.tT = (this.tT ?? 0) - dt) < 0) { this.tT = s < 10 ? .5 : 1; sfx.tik?.(s < 10); } } return; }
    /* isle: en yakın bitmemiş nokta */
    let en = null, ed = 1e9, k = 0, sag = 0; a.nokta.forEach((n, i) => { if (n.bitti) return; sag++; const d = D.copy(n.p).sub(c).lengthSq(); if (d < ed) { ed = d; en = n; k = i; } }); if (!en) { this.ileri(); return; }
    S.yaz(a.nokta.length > 1 ? `${a.ad} · ${a.nokta.length - sag}/${a.nokta.length}` : a.ad, S.icerde && ed > 36 ? S.yolGoster(en.p) : en.p, S.icerde && ed > 36 ? 1.1 : en.dy ?? .4);
    const yan = Math.hypot(en.p.x - c.x, en.p.z - c.z), bak = D.copy(en.p).setY(en.p.y + .5).sub(c).normalize().dot(camera.getWorldDirection(Y)), yakin = yan < (en.r ?? ERIM) && Math.abs(en.p.y - (P.y - 1.7)) < 2 && bak > .45; if (!yakin) { this.p = 0; return; }
    const bas = !!G.keys.KeyE && P.swap <= 0; P.isle = bas; if (bas) { if (!this.p) (a.ses ?? sfx.kur)?.(en.p); this.p += dt / (a.tut ?? 2); P.fire = false; } else this.p = Math.max(0, this.p - dt * 2); this.istem = { yazi: a.yazi, p: Math.min(1, this.p) }; en.kare?.(Math.min(1, this.p));
    if (this.p >= 1) { en.bitti = true; this.p = 0; G.keys.KeyE = false; P.isle = false; en.yap?.(false, k); O.basladi = true; sfx.kuruldu?.(en.p); if (sag > 1) msg(`${a.nokta.length - sag + 1} / ${a.nokta.length}`, 1.4); }
  }
}
