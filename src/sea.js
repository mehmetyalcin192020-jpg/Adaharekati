/* Deniz: dalgalar, derinliğe göre renk, gökyüzü yansıması, güneş parıltısı ve kıyı köpüğü */
import * as THREE from 'three';
import { SKY, skyU, scene, camera, ayna, LOW } from './scene.js';
import { YANSI, yansU } from './yansima.js';
import { tex } from './assets.js';

export const SEA_Y = -.55, HMAP = 128; // yükseklik haritasının yarı genişliği (m)
const N = 256, hdata = new Uint16Array(N * N), htex = new THREE.DataTexture(hdata, N, N, THREE.RedFormat, THREE.HalfFloatType);
const u = { ...skyU, ...yansU, nrm: { value: null }, foam: { value: null }, hmap: { value: htex }, time: { value: 0 }, shallow: { value: new THREE.Color() }, deep: { value: new THREE.Color() }, spark: { value: 1 }, amp: { value: 1 }, org: { value: new THREE.Vector3(0, 0, HMAP * 2) }, isl: { value: 1 } }; // org: haritanın ortası ve genişliği, isl: ada (1) ya da hikâye mekânı (0)
const mat = new THREE.ShaderMaterial({
  uniforms: u, transparent: true, fog: false,
  vertexShader: `uniform float time,amp,isl;uniform vec3 org;uniform sampler2D hmap;varying vec3 w;varying float crest;
  void main(){vec4 p=modelMatrix*vec4(position,1.);float r=length(p.xz),k=smoothstep(47.,85.,r)*(1.-smoothstep(150.,420.,r)*.6)*amp;
   if(isl<.5){vec2 q=(p.xz-org.xy)/org.z+.5;float g=max(abs(q.x-.5),abs(q.y-.5))>.49?-12.:texture2D(hmap,q).r;k=smoothstep(.6,6.,p.y-g)*amp;}
   float a=p.x*.11+time*.9,b=p.z*.15+p.x*.05+time*1.15,c=(p.x-p.z)*.31+time*1.7,d=(p.x*.6+p.z*.8)*.55-time*2.1;
   crest=(sin(a)*.24+sin(b)*.2+sin(c)*.09+sin(d)*.05)*k;p.y+=crest;w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
  fragmentShader: `${SKY}${LOW ? '' : YANSI}uniform sampler2D nrm,foam,hmap;uniform float time,spark,isl;uniform vec3 org;uniform vec3 shallow,deep;varying vec3 w;varying float crest;
  void main(){
   vec3 V=cameraPosition-w;float dist=length(V);V/=dist;float r=length(w.xz);
   /* taban: harita küçük kaldığı için piksel başına yumuşatılmış okuma */
   vec2 hu=(w.xz-org.xy)/org.z+.5;vec2 e=vec2(1./float(textureSize(hmap,0).x),0.);
   float h=(texture2D(hmap,hu).r*2.+texture2D(hmap,hu+e).r+texture2D(hmap,hu-e).r+texture2D(hmap,hu+e.yx).r+texture2D(hmap,hu-e.yx).r)/6.;
   if(max(abs(hu.x-.5),abs(hu.y-.5))>.49)h=-12.;
   float depth=w.y-h;
   vec3 n1=texture2D(nrm,w.xz*.045+vec2(time*.012,time*.008)).xyz*2.-1.,n2=texture2D(nrm,w.zx*.13+vec2(-time*.021,time*.016)).xyz*2.-1.,n3=texture2D(nrm,w.xz*.012-vec2(time*.004,0.)).xyz*2.-1.;
   float fade=1./(1.+dist*.012);vec2 t=(n1.xy*.55+n2.xy*.45*fade+n3.xy*.5)*mix(.35,1.,fade)*mix(.45,1.,smoothstep(.1,2.,depth));
   vec3 n=normalize(vec3(t.x*.62,1.,t.y*.62));float nv=max(dot(n,V),.02);
   float F=.02+.98*pow(1.-nv,5.);F*=mix(1.,.62,smoothstep(20.,260.,dist)); // uzakta dalga eğimi ortalaması
   vec3 R=reflect(-V,n);R.y=abs(R.y)+.015;R=normalize(R);vec3 refl=skyAt(R,2.+dist*.06);float acik=1.;
   ${LOW ? '' : `{vec3 R2=reflect(-V,normalize(vec3(n.x*mix(.55,.3,fade),1.,n.z*mix(.55,.3,fade))));R2.y=abs(R2.y)+.01;vec4 y=yansi(w,normalize(R2),18.,.4+min(dist*.03,2.6));refl=refl*(1.-y.a)+y.rgb;acik-=y.a;}`} // ağaçlar, duvarlar, tekneler: aynalı çizimden
   vec3 amb=skyAt(vec3(0.,1.,0.),90.);float day=dot(amb,vec3(.33))*.9+max(sunD.y,.12)*dot(sunC,vec3(.33))*.75;
   float k=1.-exp(-max(depth,0.)*.42);vec3 body=mix(shallow,deep,k)*day;
   body+=shallow*sunC*max(crest+.12,0.)*.55*pow(max(dot(V,-normalize(vec3(sunD.x,.0,sunD.z))),0.),2.)*k; // dalga sırtından geçen ışık
   vec3 H=normalize(sunD+V);float s=pow(max(dot(n,H),0.),mix(520.,140.,smoothstep(5.,220.,dist)));
   vec3 c=mix(body,refl,F)+sunC*s*spark*acik*mix(5.,1.6,smoothstep(5.,220.,dist));
   /* köpük: kıyıya vuran çizgiler ve sırtlar */
   float f1=texture2D(foam,w.xz*.16+t*.05+vec2(time*.02,0.)).r,f2=texture2D(foam,w.zx*.41-t*.04-vec2(0.,time*.03)).r,ff=f1*.75+f2*.5;
   float wob=n3.x*.9+n1.y*.35,ph=depth*4.2+time*.75+wob*1.6;
   float line=pow(.5+.5*sin(ph),6.)*smoothstep(1.7,.25,depth)*smoothstep(.0,.05,depth);
   float edge=smoothstep(.16+.05*sin(time*.8+wob*3.),.0,depth);
   float cap=smoothstep(.34,.52,crest+n1.x*.12)*.5;
   float fo=clamp(line*(ff*1.25+.12)+edge*(.35+ff)+cap*ff,0.,1.);
   c=mix(c,vec3(.93,.96,.97)*day*1.05,fo*.92);
   float al=clamp(1.-exp(-max(depth,0.)*1.35),0.,1.);al=max(max(al,F*smoothstep(0.,.12,depth)),fo);al*=smoothstep(-.02,.035,depth);
   float fg=smoothstep(150.,560.,dist);c=mix(c,haze,fg*.96);
   gl_FragColor=vec4(c,mix(al,1.,smoothstep(60.,95.,r)*isl));
   #include <colorspace_fragment>
  }`,
});
/* halka ızgara: kıyıda sık, uzakta seyrek */
function grid(r0) {
  const A = LOW ? 128 : 192, rs = []; for (let r = r0; r < 860; r *= r < 4 ? 1.6 : r < 40 ? 1.06 : r < 120 ? 1.022 : 1.09) rs.push(r); rs.push(900);
  const p = [], ix = []; rs.forEach((r, j) => { for (let i = 0; i <= A; i++) { const a = i / A * Math.PI * 2; p.push(Math.cos(a) * r, 0, Math.sin(a) * r); if (j && i) { const c = j * (A + 1) + i, d = c - A - 1; ix.push(d - 1, d, c - 1, d, c, c - 1); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g;
}
export const sea = new THREE.Mesh(grid(40), mat); sea.position.y = SEA_Y; sea.frustumCulled = false; sea.renderOrder = 1; scene.add(sea);
/* deniz gerçekten görünüyor mu: ekran kartı önceki karelerin cevabını verir, görünmüyorsa aynalı çizim yapılmaz */
if (!LOW) {
  let q = null, bekle = false, ac = false; sea.onBeforeRender = (r, s, c) => { if (c != camera || bekle) return; const gl = r.getContext(); q ??= gl.createQuery(); gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q); ac = true; };
  sea.onAfterRender = r => { if (ac) { r.getContext().endQuery(r.getContext().ANY_SAMPLES_PASSED_CONSERVATIVE); ac = false; bekle = true; } }; ayna.bak = r => { const gl = r.getContext(); ayna.h = sea.position.y; if (!sea.visible) ayna.su = false; else if (bekle && gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) { ayna.su = !!gl.getQueryParameter(q, gl.QUERY_RESULT); bekle = false; } };
}

const ring = sea.geometry; let disc = null, wtex = null;
function look(L) { u.nrm.value = tex.dalga_normal; u.foam.value = tex.kopuk; u.shallow.value.set(L.seaA); u.deep.value.set(L.seaB); u.spark.value = L.spark; u.amp.value = L.waves; }
/** Hikâye mekânının suyu: taban yükseklikleri yol çevresinden dokuya serpilir. @param W mekân (null: su yok) */
/** mekânın su derinliği haritasını adım adım hazırlar */
export function* denizYuzu(W) {
  const P = W.path, n = LOW ? 512 : 1024; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < P.n; i += 5) { x0 = Math.min(x0, P.X[i]); x1 = Math.max(x1, P.X[i]); z0 = Math.min(z0, P.Z[i]); z1 = Math.max(z1, P.Z[i]); }
  const S = Math.max(x1 - x0, z1 - z0) + 130, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, px = S / n, d = new Uint16Array(n * n).fill(THREE.DataUtils.toHalfFloat(-12)), q = {}, st = px * .7; let k = 0;
  for (let s = -8; s < W.len + 30; s += st) { if (++k % 3 == 0) yield; for (let l = -56; l <= 56; l += st) { P.at(s, l, q); const i = Math.floor(((q.x - cx) / S + .5) * n), j = Math.floor(((q.z - cz) / S + .5) * n); if (i >= 0 && j >= 0 && i < n && j < n) d[j * n + i] = THREE.DataUtils.toHalfFloat(W.h(s, l)); } } return { d, n, cx, cz, S };
}
export function setSeaWorld(W) {
  sea.visible = !!W; if (!W) return; look(W.L.water); const { d, n, cx, cz, S } = W.deniz;
  wtex?.dispose(); wtex = new THREE.DataTexture(d, n, n, THREE.RedFormat, THREE.HalfFloatType); wtex.magFilter = wtex.minFilter = THREE.LinearFilter; wtex.needsUpdate = true; u.hmap.value = wtex; u.org.value.set(cx, cz, S); u.isl.value = 0; sea.geometry = disc ??= grid(.4);
}
/** hikâyede su ağı oyuncuyu izler */
export function followSea(x, z) { sea.position.x = x; sea.position.z = z; }
export function setSea(L, height) {
  sea.visible = true; sea.geometry = ring; sea.position.x = sea.position.z = 0; u.hmap.value = htex; u.org.value.set(0, 0, HMAP * 2); u.isl.value = 1;
  look(L);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) hdata[j * N + i] = THREE.DataUtils.toHalfFloat(height(((i + .5) / N - .5) * HMAP * 2, ((j + .5) / N - .5) * HMAP * 2));
  htex.magFilter = htex.minFilter = THREE.LinearFilter; htex.needsUpdate = true;
}
export function updateSea(t) { u.time.value = t; sea.position.y = SEA_Y + Math.sin(t * .55) * .045; }
