/* Hikâye mekânı kurucusu: yol boyunca zemin, örneklenen nesneler, birleştirilmiş yapılar, engeller ve pişmiş lamba ışığı.
   Bütün mekân baştan yerleştirilir; çizime ve çarpışmaya yalnızca oyuncunun çevresindeki kısım girer. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { G } from './state.js';
import { scene, camera, look, casting, shadowDirty, LOW } from './scene.js';
import { Horizon, seen, spheres, view } from './gorus.js';
import { STAT } from './golge.js';
import { simple, faded, ortak, kac, yaricap } from './lod.js';
import { lite, near, ORDER, GRASS, GRASS_AT, TREE, TREE_AT } from './uzakmal.js';
import { hazirBvh } from './bvh.js';
import { tex, models } from './assets.js';
import { MAXTEX, clamp } from './utils.js';
import { foliageKit } from './foliage.js';
import { YANSI, yansU, UFAK, PARLA, aynaKopya } from './yansima.js';
import { sacilma } from './ten.js';

export const lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
/** tam sayı köşelerde hash: aynı köşe defalarca sorulur, son değerler saklanır */
const GI = new Float64Array(8192).fill(NaN), GJ = new Float64Array(8192), GV = new Float64Array(8192);
const grid = (i, j) => { const k = (i * 73 ^ j * 1021) & 8191; if (GI[k] === i && GJ[k] === j) return GV[k]; GI[k] = i; GJ[k] = j; return GV[k] = hash(i, j); };
export function noise(x, y) { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (grid(i, j) * (1 - u) + grid(i + 1, j) * u) * (1 - v) + (grid(i, j + 1) * (1 - u) + grid(i + 1, j + 1) * u) * v; }
export const fbm = (x, y) => noise(x, y) * .55 + noise(x * 2.1 + 5, y * 2.1) * .3 + noise(x * 4.3, y * 4.3 + 9) * .15;

/* ---------- malzemeler ---------- */
/** dokunun kaç metrede bir yinelendiği */
export const TILE = { tugla: 2, siva: 3.2, badana: 3.6, bduvar: 3, oluklu: 2.4, pas: 2.4, tahta: 2.2, kiremit: 2.6, cuval: .7, sac: 1.6, ftugla: 2.2, tas: 2.6, kaya: 5, asfalt: 4, beton: 4, parke: 3 };
/** koyu taranmış dokuların renk dengesi (kanal başına kazanç) */
export const GAIN = {}; // denge artık dokunun içinde (blender/yuzey.py)
export const gained = (c, n) => { const g = GAIN[n]; if (g) { c.r *= g[0]; c.g *= g[1]; c.b *= g[2]; } return c; };
const ROUGH = { duz: .5, pas: .7, sac: .55, oluklu: .55, asfalt: .92, beton: .85 }, METAL = { duz: .25, sac: .22, oluklu: .2, pas: .12 };
/** snow: üste bakan yüzeylerdeki kar · wet: ıslaklık · grime: geniş kir lekeleri */
const U = { snow: { value: 0 }, wet: { value: 0 }, grime: { value: .35 } };
const N3 = `float nH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float nV(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(nH(i),nH(i+vec2(1.,0.)),f.x),mix(nH(i+vec2(0.,1.)),nH(i+1.),f.x),f.y);}`;
/** Kabartma derinliği (metre): yakındaki yüzeylerde derzler, taşlar ve kiremitler gerçekten çukur görünür */
const DEEP = { tugla: .014, ftugla: .014, tas: .05, kiremit: .035, parke: .022, kaya: .07, oluklu: .012, tahta: .008, cuval: .008, siva: .006, badana: .004, bduvar: .006, cakilz: .02 };
/** 1: yağmur izi · 2: üstünde dökülmüş sıva kalmış tuğla */
const WALL = { duz: 3, tugla: 2, ftugla: 1, tas: 1, siva: 1, badana: 1, bduvar: 1, beton: 1, tahta: 1, oluklu: 1, sac: 1, pas: 1, kiremit: 1 };
/** yakın ayrıntı (assets/tex/ayrinti): tane sıklığı (doku birimi başına yineleme, ahşapta lif yönünde uzar) ve gücü */
const AY = { tugla: [7, 7, .9], ftugla: [7, 7, .9], tas: [8, 8, .9], siva: [10, 10, .8], badana: [11, 11, .7], bduvar: [9, 9, .9], beton: [12, 12, .9], tahta: [9, 1.2, .8], oluklu: [9, 9, .35], sac: [6, 6, .35], pas: [8, 8, .7], cuval: [3, 3, .4], kaya: [14, 14, 1], parke: [10, 10, .8], asfalt: [14, 14, .8], camur: [11, 11, .7], cakilz: [10, 10, .7], kar: [12, 12, .4], kizil: [12, 12, .8], kiremit: [8, 8, .6] };
const AYR = `{
 #ifdef vMapUv
 vec2 q=hamUv();
 #else
 vec2 q=vMapUv;
 #endif
 q*=ayS.xy;vec2 qx=dFdx(q),qy=dFdy(q);float f=ayS.z*(1.-smoothstep(1.6,6.5,length(vViewPosition)));if(f>.004){ayN=textureGrad(ayT,q,qx,qy).xyz-.5;ayN*=f;diffuseColor.rgb*=1.+ayN.z*1.1;}}`;
const POM = `uniform float pomD;vec2 pUv;vec2 hamUv(){return vMapUv;}
 #define vMapUv pUv
 #define vNormalMapUv pUv
 #define vAoMapUv pUv
 #define vRoughnessMapUv pUv
 void kabart(){pUv=hamUv();vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);vec2 da=dFdx(pUv),db=dFdy(pUv);float d=length(vViewPosition),k=pomD*(1.-smoothstep(9.,16.,d));if(k<=0.)return;
  vec3 n=cross(a,b);float nl=length(n);if(nl<1e-12)return;n/=nl;vec3 q1=cross(b,n),q2=cross(n,a);float det=dot(a,q1);if(abs(det)<1e-12)return;vec3 V=normalize(vViewPosition);float c=dot(V,n);if(c<0.)c=-c;
  vec3 gu=(q1*da.x+q2*db.x)/det,gv=(q1*da.y+q2*db.y)/det;vec2 st=-vec2(dot(V,gu),dot(V,gv))/max(c,.22)*k;
  /* kayma ekranda kaç piksel tutuyorsa yarım piksellik adımlarla aranır; çeyrek pikselden azı görünmez */
  float kay=length(st)/max(min(length(da),length(db)),1e-9);if(kay<.25)return;float N=min(14.,ceil(kay*2.)+1.);float h=0.,ph=0.,dep=0.;vec2 u=pUv;for(float i=0.;i<=N;i++){dep=i/N;u=pUv+st*dep;h=1.-textureGrad(roughnessMap,u,da,db).b;if(h<=dep)break;ph=h;}
  float e=dep-h,f=ph-(dep-1./N);float w=dep<=0.?0.:clamp(e/max(e+f,1e-4),0.,1.);pUv=pUv+st*(dep-w/N);}
`;
/** Yıpranma: yağmur izleri, solma ve (tuğlada) dökülmüş sıva. sK: sıva örtüsü, sR: sıva kalınlığı */
const ESKI = `
       {vec3 gn=normalize(cross(dFdx(vWp),dFdy(vWp)));float up=abs(gn.y),dik=1.-smoothstep(.3,.6,up);vec2 q=vec2(abs(gn.x)>abs(gn.z)?vWp.z:vWp.x,vWp.y);
       float yak=1.-smoothstep(20.,60.,length(vViewPosition)),b1=nV(q*.55+vWp.xz*.13+4.),b2=nV(q*2.3+9.),b3=nV(q*9.),b4=nV(q*31.);
       #if SIVA
       float m=b1*.62+b2*.25+b3*.09+b4*.04,e=mix(.10,.012,yak);sK=smoothstep(.56-e,.56+e,m)*dik;sR=smoothstep(.545,.585,m)*dik+b4*.05*sK;
       diffuseColor.rgb*=mix(1.,.62,smoothstep(.49,.55,m)*dik);if(sK>0.){vec3 sv=vec3(.40,.355,.29)*(.72+.34*nV(q*1.7+2.)+.13*(b4-.5)+.12*(b3-.5));float ct=abs(nV(q*1.3+21.)-.5);sv*=mix(.62,1.,smoothstep(0.,.012,ct));sv*=mix(1.,.6,smoothstep(.63,.565,m));
       diffuseColor.rgb=mix(diffuseColor.rgb,sv,sK);}
       #endif
       #if SAMAN
       /* üst üste binen kısa saplar: her katmanda uzun hücre, hücrede bir sap */
       #ifdef vNormalMapUv
       vec2 z4=hamUv()*1.7;
       #else
       vec2 z4=vNormalMapUv*1.7;
       #endif
       float s4=.10+.16*nV(z4*vec2(9.,31.)),tn=.35,pw=max(length(fwidth(z4)),1e-4);
       for(int i=0;i<9;i++){float fi=float(i),an=fi*2.399+.3;an=mix(an,sin(an)*.6,.55);vec2 p4=mat2(cos(an),sin(an),-sin(an),cos(an))*z4*vec2(1.15,6.5)*(1.+.06*fi)+fi*17.3,ic=floor(p4);p4-=ic+.5;vec3 hh=fract(sin(vec3(dot(ic,vec2(127.1,311.7)),dot(ic,vec2(269.5,183.3)),dot(ic,vec2(419.2,371.9)))+fi)*43758.5453);
         float dy=abs(p4.y+(hh.x-.5)*.45+p4.x*(hh.y-.5)*.75+(p4.x*p4.x-.08)*(hh.z-.5)*.9)/6.5,wd=mix(.011,.021,hh.y),ew4=pw*.8,k4=(1.-smoothstep(wd-ew4,wd+ew4,dy))*(1.-smoothstep(.40,.47,abs(p4.x)))*min(1.,wd/pw*1.4);
         float yk=(.35+.065*fi)*(1.-.45*dy*dy/(wd*wd));s4=mix(s4*(1.-.38*(1.-smoothstep(wd,wd*2.6,dy))*(1.-smoothstep(.40,.49,abs(p4.x)))),yk,k4);tn=mix(tn,hh.z,k4);}
       diffuseColor.rgb=mix(vec3(.10,.06,.022),mix(vec3(.50,.36,.15),vec3(.74,.60,.33),tn),smoothstep(.05,.72,s4))*(.82+.3*b2)*vColor.rgb;sR=(s4-.5)*.10*yak;
       #endif
       #if BOYA
       vec2 z=mix(vWp.xz,q,step(up,.5));float c1=nV(z*3.1+5.),c2=nV(mat2(.8,.6,-.6,.8)*z*13.),c3=nV(mat2(.5,-.866,.866,.5)*z*47.),ck=c1*.55+c2*.31+c3*.14,ew=max(.012,fwidth(ck)),bk=smoothstep(.70-ew,.70+ew,ck)*yak;
       float cz=smoothstep(.985,1.,1.-abs(nV(vec2(z.x*5.+z.y*2.3,z.y*.9))-.5)*3.)*step(.55,nV(z*1.9+31.))*yak;sR=-bk*.3;
       diffuseColor.rgb*=.84+.2*c1+.12*(c3-.5);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.10,.085,.075),vec3(.20,.085,.04),c2),bk);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.5+.12,cz*.6);boyaR=.16*(c1-.4)+.1*(c3-.5)+bk*.3;
       #endif
       if(dik>0.){float iz=nV(vec2(q.x*3.1,q.y*.22))*.55+nV(vec2(q.x*11.,q.y*.5+3.))*.45;diffuseColor.rgb*=1.-dik*smoothstep(.5,.85,iz)*.34;}diffuseColor.rgb*=mix(vec3(1.),vec3(1.10,1.04,.95),(b1-.5)*.6*dik)*(.9+.2*b2);}`;
/* Binaların Cycles ile pişmiş ışığı (blender/isik.py): lamba rengi + gök payı. Geniş yüzey haritadan, küçük parça köşeden okur */
const ISIK = 'uniform sampler2D lmT;uniform float lmK;varying vec2 vLu;varying vec4 vLi;vec4 isikE;', ISIK_L = `{
        isikE=vLu.x>1.5?vLi:vec4(texture2D(lmT,vLu).rgb,texture2D(lmT,vLu+vec2(.5,0.)).g);isikE*=isikE;vec3 E=isikE.rgb*12.;float El=dot(E,vec3(.3,.55,.15));E=mix(E,vec3(El)*vec3(1.08,1.,.86),.45)*2.9*pow(El+.03,-.17)*pow(1.+pow(2.9*El*pow(El+.03,-.17)/2.3,3.),-.333)*lmK;
        vec3 D=vD/max(length(vD),1e-3),wn=(vec4(normal,0.)*viewMatrix).xyz,ng=(vec4(nonPerturbedNormal,0.)*viewMatrix).xyz;float kb=clamp((max(dot(wn,D),0.)+.45)/(max(dot(ng,D),0.)+.45),.45,1.6);
        reflectedLight.directDiffuse+=E*kb*material.diffuseColor*RECIPROCAL_PI;
        vec3 V=normalize(cameraPosition-vWp),Hh=normalize(V+D);float a2=max(roughnessFactor*roughnessFactor,.02);a2*=a2;float nh=max(dot(wn,Hh),0.),dd=nh*nh*(a2-1.)+1.,fr=.04+.96*pow(1.-max(dot(V,Hh),0.),5.);vec3 F0=mix(vec3(fr),material.diffuseColor+vec3(fr),metalnessFactor);
        reflectedLight.directSpecular+=E*F0*min(a2/(3.14159*dd*dd),14.)*.25*step(0.,dot(ng,D));
        reflectedLight.indirectSpecular+=E*F0*.10*(1.-roughnessFactor*.6);}`;
let lampy = false; // bu mekânda lamba ışığı pişiyor mu
/** Bütün mekân malzemelerinin ortak eki: kir, kar, ıslaklık ve köşelere pişmiş lamba ışığı. userData.yerel: kir deseni dünyaya değil nesneye bağlı (hareket edenler) */
export function dress(mat, inst = false, ic = false, lm = null) {
  const lamp = lampy || !!lm, deep = !LOW && mat.userData.deep, ay = !LOW && !inst && mat.map && AY[mat.userData.doku], wall = !LOW && !mat.transparent && mat.userData.wall || 0, key = `dunya${+lamp}${+inst}${deep ? 'k' : ''}${wall || ''}${lm ? 'ih' : ''}${ay ? 'a' : ''}${mat.userData.yerel ? 'y' : ''}`; mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); if (ay) { s.uniforms.ayT = { value: tex.ayrinti }; s.uniforms.ayS = { value: new THREE.Vector3(...ay) }; } if (ic) s.uniforms.snow = { value: 0 }; if (lm) { s.uniforms.lmT = { value: lm.t }; s.uniforms.lmK = { value: lm.k }; } const A = lamp ? 'attribute vec3 aL,aD;varying vec3 vL,vD;' : '', B = lamp ? 'varying vec3 vL,vD;' : '';
    s.vertexShader = A + (lm ? 'attribute vec2 lu;attribute vec4 li;varying vec2 vLu;varying vec4 vLi;' : '') + 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
     {vec4 q=vec4(position,1.);
     #ifdef USE_INSTANCING
     q=instanceMatrix*q;
     #endif
     vWp=${mat.userData.yerel ? 'q' : '(modelMatrix*q)'}.xyz;}${lamp ? 'vL=aL;vD=aD;' : ''}${lm ? 'vLu=lu;vLi=li;' : ''}`);
    s.fragmentShader = `uniform float snow,wet,grime;varying vec3 vWp;${B}${lm ? ISIK : ''}float sN,sK=0.,sR=0.,boyaR=0.;${ay ? 'uniform sampler2D ayT;uniform vec3 ayS;vec3 ayN=vec3(0.);' : ''}${wall ? '\n#define SIVA ' + (wall == 2 ? '1' : '0') + '\n#define BOYA ' + (wall == 3 ? '1' : '0') + '\n#define SAMAN ' + (wall == 4 ? '1' : '0') : ''}\n${N3}\n` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
       {float g=nV(vWp.xz*.31+vWp.y*.53)*.6+nV(vWp.xy*1.1+vWp.z)*.4;diffuseColor.rgb*=1.-grime*(g-.35)*1.1;}${wall ? ESKI : ''}${ay ? AYR : ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
       ${wall ? 'normal=normalize(mix(normal,nonPerturbedNormal,sK*.8));{vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition),n0=nonPerturbedNormal,r1=cross(dy,n0),r2=cross(n0,dx);float dt=dot(dx,r1);float hh=sR*.018;roughnessFactor=clamp(roughnessFactor+boyaR,.08,1.);normal=normalize(abs(dt)*normal-sign(dt)*(dFdx(hh)*r1+dFdy(hh)*r2)*(1.-smoothstep(6.,20.,length(vViewPosition))));}' : ''}
       ${ay ? 'normal=normalize(normal+(tbn[0]*ayN.x+tbn[1]*ayN.y)*1.8);roughnessFactor=clamp(roughnessFactor-ayN.z*.25,.06,1.);' : ''}
       sN=0.;if(snow>0.){vec3 wn=(vec4(normal,0.)*viewMatrix).xyz;sN=smoothstep(.45,.8,wn.y+(nV(vWp.xz*2.3)-.5)*.35)*snow;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.84,.9),sN);roughnessFactor=mix(roughnessFactor,.8,sN);metalnessFactor*=1.-sN;}
        {
        float w=wet*(1.-sN);diffuseColor.rgb*=1.-.35*w;roughnessFactor=mix(roughnessFactor,.28,w*.7);}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
       ${lm ? ISIK_L : lamp ? '{vec3 D=vD/max(length(vD),1e-3);vec3 wn=(vec4(normal,0.)*viewMatrix).xyz;float k=max(dot(wn,D),0.)*.85+.15;reflectedLight.directDiffuse+=vL*k*material.diffuseColor*RECIPROCAL_PI;vec3 V=normalize(cameraPosition-vWp);reflectedLight.directSpecular+=vL*pow(max(dot(wn,normalize(V+D)),0.),mix(90.,8.,roughnessFactor))*(1.-roughnessFactor)*.35;}' : ''}`);
    if (lm) s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', '#include <aomap_fragment>\n{float gk=isikE.a;reflectedLight.indirectDiffuse*=.17+.83*pow(gk,.5);reflectedLight.indirectSpecular*=.06+.94*smoothstep(.0,.55,gk);}');
    if (deep) { s.uniforms.pomD = { value: deep }; s.fragmentShader = s.fragmentShader.replace('void main() {', POM + 'void main() {').replace('#include <map_fragment>', 'kabart();\n#include <map_fragment>'); }
  }; mat.customProgramCacheKey = () => key; mat.needsUpdate = true; return mat;
}
/** zemin dokularının yeşil kanalı (doğrusal): en koyu ve en açık binde birlik dilimler */
const UC = { kum: [.056, .892], cim: [.058, .831], camur: [.007, .558], cakilz: [.063, .982], asfalt: [.03, .479], parke: [.004, .578], kizil: [.107, .216], beton: [.087, .332], orman: [.009, 1], kar: [.122, .745] };
/* zemin: yol (a), yanlar (b) ve dik yüzler (c) için üç doku; su birikintileri */
function groundMat(L) {
  const ayna = !LOW && (g => g.puddle > 0 || L.water)(L.ground), kar = !LOW && L.snow > 0;
  const g = L.ground, T = n => [tex[`${n}_renk`] ?? tex[`z_${n}_renk`], tex[`${n}_normal`] ?? tex[`z_${n}_normal`]], [a, an] = T(g.a), [b, bn] = T(g.b), [c, cn] = T(g.c), C = v => new THREE.Color(v);
  const u = { ta: { value: a }, na: { value: an }, tb: { value: b }, nb: { value: bn }, tc: { value: c }, nc: { value: cn }, ca: { value: gained(C(g.ca ?? 0xffffff).multiplyScalar(g.ga ?? 1), g.a) }, cb: { value: gained(C(g.cb ?? 0xffffff).multiplyScalar(g.gb ?? 1), g.b) }, cc: { value: gained(C(g.cc ?? 0xffffff).multiplyScalar(g.gc ?? 1), g.c) }, sz: { value: new THREE.Vector3(1 / (g.sa ?? 3), 1 / (g.sb ?? 3), 1 / (g.sc ?? 6)) }, pud: { value: g.puddle ?? 0 }, gl: { value: new THREE.Vector2(g.ra ?? .95, g.rb ?? .97) }, uA: { value: new THREE.Vector2(...UC[g.a] ?? [0, 1]).multiplyScalar(C(g.ca ?? 0xffffff).g * (g.ga ?? 1)) }, uB: { value: new THREE.Vector2(...UC[g.b] ?? [0, 1]).multiplyScalar(C(g.cb ?? 0xffffff).g * (g.gb ?? 1)) }, wetY: { value: L.water ? -.55 : -1e3 }, band: { value: g.band ?? 0 }, ayT: { value: tex.ayrinti }, ykk: { value: new THREE.Vector2(...[g.a, g.b].map(n => /^(parke|tugla|bduvar)$/.test(n) ? 0 : 1)) } }; // ykk: taş ve derz deseni küçülüp kendi üstüne basılmasın
  const m = new THREE.MeshStandardMaterial({ map: a, normalMap: an, roughness: 1, vertexColors: true }), lamp = lampy; // map/normalMap: yalnızca three'nin doku kodunu açmak için
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u, U, ayna ? yansU : {}); s.vertexShader = `attribute float aB;varying float vB;varying vec3 vWp;varying vec3 vWn;${lamp ? 'attribute vec3 aL,aD;varying vec3 vL,vD;' : ''}\n` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvB=aB;vWp=position;vWn=normal;${lamp ? 'vL=aL;vD=aD;' : ''}`);
    s.fragmentShader = `uniform sampler2D ta,na,tb,nb,tc,nc${LOW ? '' : ',ayT;uniform vec2 ykk'};uniform vec3 ca,cb,cc,sz;uniform vec2 gl,uA,uB;uniform float pud,wetY,snow,band;varying float vB;varying vec3 vWp,vWn;${lamp ? 'varying vec3 vL,vD;' : ''}float kB,kC,kW;${ayna ? YANSI : ''}${LOW ? '' : 'vec3 ayN=vec3(0.);'}${N3}\n` + s.fragmentShader
      /* Karışımda payı sıfır olan dokular okunmaz: düz yerde yamaç dokusu (kC), yolun ortasında kenar dokusu (kB). Paylar sınırda sıfıra indiği için geçiş aynıdır.
         uA, uB: iki dokunun yeşil kanalının en küçük ve en büyük değeri; ikinci örnek okunmadan payın 0 ya da 1 kalacağı bunlarla bilinir */
      .replace('#include <map_fragment>', `vec2 p=vWp.xz;float dd=length(vViewPosition),fr=smoothstep(8.,45.,dd);vec3 wn0=normalize(vWn);float n1=nV(p*.21),n2=nV(p*.9+3.);
       kC=smoothstep(.80,.62,wn0.y+(n2-.5)*.12);float sk=snow*step(.7,vColor.r)*smoothstep(.5,.72,wn0.y+(n2-.5)*.3),hx=abs(wn0.x)/(abs(wn0.x)+abs(wn0.z)+1e-4);vec3 A=vec3(0.),B=vec3(0.),C=vec3(0.);kB=0.;
       vec2 uv1=p*sz.x,uv2=p.yx*sz.x*.23+.4,uv3=p*sz.y,uv4=p.yx*sz.y*.27+.3;
       if(kC<1.||sk>0.){float wa=.18+.4*fr,wb=.25+.4*fr,v=vB+(n2-.5)*.5;vec3 A1=texture2D(ta,uv1).rgb,B1=texture2D(tb,uv3).rgb;float f=B1.g*(1.-wb)*cb.g-A1.g*(1.-wa)*ca.g,en=v+(f+wb*uB.y-wa*uA.x)*.6,az=v+(f+wb*uB.x-wa*uA.y)*.6;
        if(az<.7)A=mix(A1,texture2D(ta,uv2).rgb,wa)*ca;if(en>.3)B=mix(B1,texture2D(tb,uv4).rgb,wb)*cb;kB=az>=.7?1.:en<=.3?0.:smoothstep(.3,.7,v+(B.g-A.g)*.6);}
       if(kC>0.){vec3 Cx=texture2D(tc,vWp.zy*sz.z).rgb,Cz=texture2D(tc,vWp.xy*sz.z).rgb;C=mix(Cz,Cx,smoothstep(.35,.65,hx));C=mix(C,texture2D(tc,(vWp.xy+vWp.z)*sz.z*.21).rgb,.35)*cc;
        if(band>0.){float h=vWp.y+n1*1.6+n2*.4;float q=nV(vec2(h*.85,1.))*.6+nV(vec2(h*2.7,7.))*.4;C*=mix(vec3(1.),mix(vec3(.62,.5,.45),vec3(1.28,1.12,.98),q),band);}}
       vec3 col=mix(mix(A,B,kB),C,kC);col*=.82+.36*n1;
       ${LOW ? '' : `{float yk=(1.-smoothstep(5.,16.,dd))*(1.-kC);if(yk>0.){vec2 q=vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8);vec3 L3=vec3(.333);vec2 qa=q*sz.x*3.3,qb=q*sz.y*3.3;float a=1.,b=1.;if(kB<1.&&ykk.x>0.)a=dot(texture2D(ta,qa).rgb,L3)/max(dot(textureLod(ta,qa,5.5).rgb,L3),.02);if(kB>0.&&ykk.y>0.)b=dot(texture2D(tb,qb).rgb,L3)/max(dot(textureLod(tb,qb,5.5).rgb,L3),.02);col*=mix(1.,clamp(mix(a,b,kB),.45,1.8),yk*.75);}yk=1.-smoothstep(1.6,6.5,dd);if(yk>.004){vec2 q=mix(p,hx>.5?vWp.zy:vWp.xy,step(.5,kC))*2.9,qx=dFdx(p*2.9),qy=dFdy(p*2.9);if(kC>.5){qx=dFdx(vWp.xy*2.9);qy=dFdy(vWp.xy*2.9);}ayN=(textureGrad(ayT,q,qx,qy).xyz-.5)*yk*.8;col*=1.+ayN.z*1.1;}}`}
       kC*=1.-sk;col=mix(col,vec3(.80,.84,.9),sk*step(.5,snow)*kC);
       float wt=1.-smoothstep(wetY+.05,wetY+.4,vWp.y);
       kW=wt*.75;if(pud>0.&&wn0.y>.985)kW=max(pud*smoothstep(.56,.64,nV(p*.33+11.)*.7+nV(p*1.3)*.3)*smoothstep(.985,.999,wn0.y)*(1.-kC),kW);
       col*=mix(1.,.5,kW);diffuseColor.rgb*=col;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(mix(gl.x,gl.y,kB),.95,kC),.06,kW);')
      .replace('#include <normal_fragment_maps>', `{vec2 t=vec2(.5);if(kC<1.){vec2 t1=vec2(0.),t2=vec2(0.);if(kB<1.)t1=texture2D(na,uv1).xy;if(kB>0.)t2=texture2D(nb,uv3).xy;t=mix(t1,t2,kB);}t=t*2.-1.;${LOW ? '' : `{float yk=1.-smoothstep(5.,16.,length(vViewPosition));if(yk>0.&&kC<1.){vec2 q=vec2(vWp.x*.8-vWp.z*.6,vWp.x*.6+vWp.z*.8)*3.3,d1=vec2(0.),d2=vec2(0.);if(kB<1.&&ykk.x>0.)d1=texture2D(na,q*sz.x).xy*2.-1.;if(kB>0.&&ykk.y>0.)d2=texture2D(nb,q*sz.y).xy*2.-1.;vec2 d=mix(d1,d2,kB);t=t*1.15+vec2(d.x*.8+d.y*.6,-d.x*.6+d.y*.8)*yk*.7;}}`}${LOW ? '' : 't+=ayN.xy*1.3;'}t*=(1.-fr*.5)*(1.-kW*.97);vec3 cn=vec3(0.);if(kC>0.)cn=mix(texture2D(nc,vWp.xy*sz.z).xyz,texture2D(nc,vWp.zy*sz.z).xyz,smoothstep(.35,.65,hx))*2.-1.;
       vec3 wn=wn0;vec3 tx=mix(vec3(1.,0.,0.),vec3(0.,0.,1.),smoothstep(.35,.65,hx));wn=normalize(wn+mix(vec3(t.x,0.,-t.y)*.9,tx*cn.x*1.1+vec3(0.,cn.y*1.1,0.),kC));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
       ${lamp ? '{vec3 D=vD/max(length(vD),1e-3);vec3 wn=(vec4(normal,0.)*viewMatrix).xyz;reflectedLight.directDiffuse+=vL*(max(dot(wn,D),0.)*.85+.15)*material.diffuseColor*RECIPROCAL_PI;vec3 V=normalize(cameraPosition-vWp);reflectedLight.directSpecular+=vL*pow(max(dot(wn,normalize(V+D)),0.),mix(120.,8.,roughnessFactor))*(1.-roughnessFactor)*.6;}' : ''}`);
    if (ayna) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
       if(kW>.03){vec3 nw=normalize((vec4(normal,0.)*viewMatrix).xyz),Rw=reflect(normalize(vWp-cameraPosition),normalize(vec3(nw.x*.5,nw.y,nw.z*.5)));Rw.y=abs(Rw.y)+.004;vec4 y=yansi(vWp,normalize(Rw),1.2,.35+(1.-smoothstep(.03,.8,kW))*3.)*smoothstep(.03,.4,kW);radiance=radiance*(1.-y.a)+y.rgb;}`); // birikintide çevredeki duvarlar, ağaçlar ve askerler
    if (kar) { /* kar: ışık tanelerin içinde dağılır; güneşe dönük kristaller tek tek parlar */
      sacilma(s, '.30,.36,.46', '.05,.07,.10', 'vec3 gp=vWp*170.,gc=floor(gp);float gd=length(vViewPosition);if(gd<9.){vec3 gh=fract(sin(vec3(dot(gc,vec3(127.1,311.7,74.7)),dot(gc,vec3(269.5,183.3,246.1)),dot(gc,vec3(113.5,271.9,124.6))))*43758.5453);vec3 gn=normalize(gh-.5+N*.6),gH=normalize(L.direction+V);float gs=smoothstep(.985,.999,dot(gn,gH))*smoothstep(.5,.2,length(fract(gp)-.5));r.directSpecular+=L.color*(gs*sacM*2.2*clamp(nl,0.,1.)*(1.-smoothstep(4.,9.,gd)));}');
      s.fragmentShader = s.fragmentShader.replace('float roughnessFactor=', 'sacM=(1.-kW)*smoothstep(.22,.5,dot(diffuseColor.rgb,vec3(.333)));float roughnessFactor=');
    }
  }; m.customProgramCacheKey = () => 'zemin' + +lamp + (ayna ? 'y' : '') + (kar ? 'k' : ''); m.userData.u = u; return m;
}

/* ---------- gerilmiş dokular ---------- */
/** Dokunun bir yönde uzadığı ya da çok seyrek kaldığı üçgenlere, yüzeyin baktığı eksenden metre ölçüsünde yeni doku yeri verir. g'nin uv'si metre olmalı. sc: sonradan uygulanacak ölçek */
export function duzUV(g, sc = [1, 1, 1]) {
  const P = g.attributes.position, U = g.attributes.uv; if (!U) return g; const I = g.index, n = I ? I.count : P.count, bad = [], a = new V3(), b = new V3(), c = new V3(), N = new V3(), al = (v, i) => v.set(P.getX(i) * sc[0], P.getY(i) * sc[1], P.getZ(i) * sc[2]);
  for (let t = 0; t < n; t += 3) {
    const i = I ? I.getX(t) : t, j = I ? I.getX(t + 1) : t + 1, k = I ? I.getX(t + 2) : t + 2; al(a, i); al(b, j).sub(a); al(c, k).sub(a); const L = b.length(); if (L < 1e-5) continue; const d = c.dot(b) / L, M = Math.sqrt(Math.max(0, c.lengthSq() - d * d)); if (M < 1e-5) continue;
    const u0 = U.getX(i), v0 = U.getY(i), ux = (U.getX(j) - u0) / L, vx = (U.getY(j) - v0) / L, uy = (U.getX(k) - u0 - ux * d) / M, vy = (U.getY(k) - v0 - vx * d) / M, E = (ux * ux + uy * uy + vx * vx + vy * vy) / 2, D = Math.abs(ux * vy - uy * vx), q = Math.sqrt(Math.max(0, E * E - D * D)), s1 = Math.sqrt(E + q), s2 = Math.sqrt(Math.max(0, E - q));
    if (s2 >= s1 / 1.8 && s1 * s2 > .3) continue; N.crossVectors(b, c); bad.push(t, Math.abs(N.y) >= Math.abs(N.x) && Math.abs(N.y) >= Math.abs(N.z) ? 1 : Math.abs(N.x) > Math.abs(N.z) ? 0 : 2);
  }
  if (!bad.length) return g; const m = bad.length / 2 * 3, src = new Uint32Array(m), ek = P.count, ix = new Uint32Array(n); for (let t = 0; t < n; t++) ix[t] = I ? I.getX(t) : t; for (let q = 0; q < m; q++) { const t = bad[(q / 3 | 0) * 2] + q % 3; src[q] = ix[t]; ix[t] = ek + q; }
  const o = new THREE.BufferGeometry(); for (const k in g.attributes) { const A = g.attributes[k], w = A.itemSize, r = new Float32Array((ek + m) * w); for (let i = 0; i < ek + m; i++) for (let j = 0, s = i < ek ? i : src[i - ek]; j < w; j++) r[i * w + j] = A[GET[j]](s); o.setAttribute(k, new F32(r, w)); }
  for (let q = 0; q < m; q++) { al(a, src[q]); const e = bad[(q / 3 | 0) * 2 + 1]; o.attributes.uv.setXY(ek + q, e == 0 ? a.z : a.x, e == 1 ? a.z : a.y); } o.setIndex(new THREE.BufferAttribute(ix, 1)); return o;
}
/* ---------- ortak geometriler ---------- */
export const DS = THREE.DoubleSide, M4 = THREE.Matrix4, V3 = THREE.Vector3;
const OLC = new V3(), O = new THREE.Object3D(), Y = new V3(0, 1, 0), F32 = THREE.Float32BufferAttribute;
export const mtx = (x, y, z, ry = 0, s = 1, rx = 0, rz = 0) => { O.position.set(x, y, z); O.rotation.set(rx, ry, rz, 'YXZ'); typeof s == 'number' ? O.scale.setScalar(s) : O.scale.set(...s); O.updateMatrix(); return O.matrix.clone(); };
const plain = (g) => { if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color', 'lu', 'li'].includes(k)) g.deleteAttribute(k); return g; };
export const shadeG = (g, f) => { const P = g.attributes.position, c = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const v = f(P.getX(i), P.getY(i), P.getZ(i)); c[i * 3] = v[0] ?? v; c[i * 3 + 1] = v[1] ?? v; c[i * 3 + 2] = v[2] ?? v; } g.setAttribute('color', new F32(c, 3)); return g; };
/** parçaları (geo, matris, renk) tek geometride birleştirir */
export const join = l => mergeGeometries(l.map(([g, m, c = 1]) => shadeG(plain(g.clone()).applyMatrix4(m ?? new M4()), () => c)));
export const boxG = (x, y, z, nx = 1, ny = 1, nz = 1) => { const g = new THREE.BoxGeometry(x, y, z, nx, ny, nz), U = g.attributes.uv, N = g.attributes.normal; for (let i = 0; i < U.count; i++) { const ax = Math.abs(N.getX(i)), ay = Math.abs(N.getY(i)); U.setXY(i, U.getX(i) * (ax > .5 ? z : x), U.getY(i) * (ay > .5 ? z : y)); } return g; }; // UV metre cinsinden
const unit = new THREE.BoxGeometry(1, 1, 1);

/* ---------- mekân ---------- */
const CH = 40; // birleştirilmiş parça uzunluğu (m)
export class World {
  /** @param ortak mekânın bölgeleri arasında paylaşılan malzemeler  @param o { y: tabanın yüksekliği, tohum } */
  constructor(L, path, ortak = new Map(), o = {}) {
    this.L = L; this.path = path; this.len = path.len; this.group = new THREE.Group(); this.kinds = new Map(); this.bins = new Map(); this.chunks = []; this.sol = []; this.col = []; this.lamps = []; this.decks = []; this.dk = 0; this.keeps = []; this.own = 0; this.mats = ortak; this.kendi = !arguments[2]; this.y0 = o.y ?? 0; this.ayak = []; this.iz = { m: new Set(), t: new Set() }; this.tohum = o.tohum ?? 1 + L.id * 7919; this.view = L.view ?? 190; this.yollar = []; this.last = null; this.rooms = [];
    this.sd = this.tohum; lampy = this.lampy = !!L.lamps; U.snow.value = L.snow ?? 0; U.wet.value = L.wet ?? 0; U.grime.value = L.grime ?? .35;
    /* bölgeler: genişlik, eksen kayması ve yan yüzeyler sınırda yumuşak geçer */
    let s = 0; const tot = L.zones.reduce((t, z) => t + z[1], 0), k = this.len / tot; this.zones = L.zones.map(([type, d, o = {}]) => { const z = { type, s0: s, s1: s += d * k, w: 8, c: 0, ...o }; if (typeof z.w == 'number') z.w = [z.w, z.w]; return z; });
    this.ground = this.ground.bind(this); this.floor = this.floor.bind(this);
  }
  rnd = () => { this.sd = (this.sd + 0x6D2B79F5) | 0; let t = Math.imul(this.sd ^ this.sd >>> 15, 1 | this.sd); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  rr = (a, b) => a + this.rnd() * (b - a);
  pick = l => l[this.rnd() * l.length | 0];
  zoneAt(s) { const Z = this.zones; let i = this.zi ?? 0; if (!(Z[i].s0 <= s)) i = 0; while (i < Z.length - 1 && Z[i].s1 <= s) i++; return this.zi = i; }
  /** iki bölge arasındaki geçiş: [bölge, komşu, komşunun payı] */
  mix(s) { if (this.ms1 === s) return this.mr; this.ms1 = s; return this.mr = this.mixAt(s, 7); }
  mixAt(s, T) { const i = this.zoneAt(s), z = this.zones[i], a = this.zones[i - 1], b = this.zones[i + 1]; if (a && s - z.s0 < T) return [z, a, .5 - .5 * sm(0, 1, (s - z.s0) / T)]; if (b && z.s1 - s < T) return [z, b, .5 - .5 * sm(0, 1, (z.s1 - s) / T)]; return [z, z, 0]; }
  /** yürünebilir koridorun sol ve sağ kenarı */
  edges(s) {
    if (this.es === s) return this.er; const [z, y, k] = this.mix(s), f = (q, i) => { const n = q.rough ?? 1.2, sg = i ? 1 : -1, c = typeof q.c == 'function' ? q.c(s) : q.c; return c + sg * (q.w[i] + (fbm(s * .06 + i * 40, 3) - .5) * 2 * n); };
    this.es = s; const e = this.er = [lerp(f(z, 0), f(y, 0), k), lerp(f(z, 1), f(y, 1), k)]; for (const q of this.yollar) { const t = this.yolT(q, s, 7); if (t > 0) { q.x = e[q.i]; e[q.i] += q.g * (q.w + .9) * t; } } return e; // aynı metre peş peşe sorulur (zemin sırası, asker, parçacık)
  }
  /** yan yolun s'deki payı (0..1); T: ağzının uzunluğu */
  yolT(q, s, T) { return sm(q.s0, q.s0 + T, s) * (1 - sm(q.s1 - T, q.s1, s)); }
  /** Ana yoldan ayrılıp yeniden bağlanan yan yol. g: hangi yanda, w: genişlik, h: ana yola göre yükseklik */
  yan(s0, s1, g, w = 3.4, h = 0, tip) { const q = { s0, s1, g, i: g > 0 ? 1 : 0, w, h, tip }; this.yollar.push(q); this.es = NaN; return q; }
  /** yan yolun iç kenarı (ana yolun o noktadaki kenarı) */
  yolIc(q, s) { this.es = NaN; const e = this.edges(s); return e[q.i] - q.g * (q.w + .9) * this.yolT(q, s, 7); }
  /** yürüme sınırı: koridor kenarı, ama kapalı bölümün (tünel, bina) ağzında onun duvarlarını aşmaz */
  lim(s) {
    let [a, b] = this.edges(s); const i = this.zoneAt(s), a0 = a, b0 = b; for (const z of [this.zones[i - 1], this.zones[i], this.zones[i + 1]]) { if (!z?.roofed) continue; const t = clamp(Math.max(z.s0 - s, s - z.s1, 0) / 4, 0, 1); if (t >= 1) continue; const c = typeof z.c == 'function' ? z.c(s) : z.c; a = Math.max(a, lerp(c - z.w[0], a0, t)); b = Math.min(b, lerp(c + z.w[1], b0, t)); } for (const q of this.ayak) { const u = q.giris ? s : this.len - s; if (u < 9) { const t = sm(3, 9, u); a = Math.max(a, lerp(q.l - q.w / 2 + .6, a, t)); b = Math.min(b, lerp(q.l + q.w / 2 - .6, b, t)); } } return [a, b];
  }
  base(s) { return this.y0 + (this.L.base?.(clamp(s, 0, this.len)) ?? 0); }
  /* ---------- içine girilen binalar ---------- */
  /** Binanın yerini ayırır. g: yolun hangi yanında (cephe yola bakar); o.l verilirse koridorun içinde, o ekseninde durur */
  room(name, s, g, o = {}) {
    const src = models['bn' + this.L.id].getObjectByName(name), { w, d } = src.userData; let e = 0; for (let i = -2; i <= 2; i++) e += this.edges(s + i * w / 4)[g > 0 ? 1 : 0] / 5; const l = o.l ?? e + g * (d / 2 + .15 + (o.d ?? 0)), p = this.path.at(s, l), a = p.a - g * Math.PI / 2;
    this.rooms.push({ src, s, l, g, w, d, x: p.x, z: p.z, a, c: Math.cos(a), n: Math.sin(a), R: Math.hypot(w, d) / 2 + 7, pad: o.l == null, y: this.h0(s, e - g * .8) });
  }
  /** (x, z) noktasının bina içindeki yeri; cephe +z yönünde */
  local(r, x, z) { const dx = x - r.x, dz = z - r.z; RL.x = dx * r.c - dz * r.n; RL.z = dx * r.n + dz * r.c; return RL; }
  /** noktayı içeren bina; m: duvarlardan dışa pay, f: cephenin önündeki pay */
  roomAt(s, l, m = 0, f = m) { let p; for (const r of this.rooms) { if (Math.abs(s - r.s) > r.R) continue; p ??= this.path.at(s, l, PB); const q = this.local(r, p.x, p.z); if (Math.abs(q.x) < r.w / 2 + m && q.z > -r.d / 2 - m && q.z < r.d / 2 + f) return r; } return null; }
  /** nokta bir ana binanın yerinde ya da kapısının önünde mi; m: dışa pay, f: kapı önündeki pay */
  ayakta(s, l, m = 0, f = m) { for (const q of this.ayak) { if (Math.abs(s - q.s) > q.R + 6) continue; const p = this.path.at(s, l, PB), dx = p.x - q.x, dz = p.z - q.z, x = dx * q.c - dz * q.n, z = dx * q.n + dz * q.c; if (x > q.x0 - m && x < q.x1 + m && z > q.z0 - (q.giris ? f : m) && z < q.z1 + (q.giris ? m : f)) return true; } return false; }
  /** dizilen bölümün dışı mı: uzun yazılmış sahneler bölüm sınırında kesilir */
  dis(s) { const a = this.alan; return !!a && (s < a[0] || s > a[1]); }
  dolu(s, l, m, f) { return this.dis(s) || !!this.roomAt(s, l, m, f) || this.ayakta(s, l, m, f); }
  get yapi() { return this.rooms.length + this.ayak.length; }
  /** w x d boyundaki kutu bir binaya değiyor mu */
  hits(s, l, w, d, m = .3) { for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (this.dolu(s + i * d / 4, l + j * w / 4, m)) return true; return false; }
  /** yer ayrılan binaları kurar */
  build() {
    for (const r of this.rooms) {
      const m = this.frame(r.s, r.l, { ry: -r.g * Math.PI / 2, ...(r.pad ? { abs: r.y } : {}) }), y0 = m.elements[13]; r.y = y0; const u = r.src.userData, C = Math.cos(r.a), N = Math.sin(r.a), at = (x, z) => [r.x + x * C + z * N, r.z - x * N + z * C];
      const bi = Math.max(0, r.src.parent.children.filter(q => q.userData.w).indexOf(r.src));
      r.src.traverse(o => {
        if (!o.isMesh) return; const n = o.material.name; let g = floats(o.geometry); if (n.startsWith('hit_')) { this.solid(g, m, n.slice(4), r.s); return; }
        const b = n.replace('_ic', ''), lm = o.geometry.attributes._isik && b != 'isik' ? { lm: 1 } : {}; if (lm.lm) { const u = o.geometry.attributes.uv1, v = o.geometry.attributes._isik, N = u.count, a = new Float32Array(N * 2), c = new Float32Array(N * 4); for (let i = 0; i < N; i++) { const x = u.getX(i); a[i * 2] = x > .9995 ? 2 : x / 2; a[i * 2 + 1] = (u.getY(i) + bi) / 2; c.set([v.getX(i), v.getY(i), v.getZ(i), v.getW(i)], i * 4); } g = g.clone(); g.setAttribute('lu', new F32(a, 2)); g.setAttribute('li', new F32(c, 4)); }
        this.add(b == 'isik' ? this.glow : this.mat(b, this.L.snow && (b != n || b == 'cuval') ? { ic: 1, ...lm } : lm), g, m, r.s, { solid: false, shade: 1, uv: b != 'isik' });
      });
      const dk = r.pad ? 0 : y0 - this.h(r.s, r.l); for (const [x, z, hx, hz, tall, ry] of u.col) { const [wx, wz] = at(x, z); this.block(wx, wz, hx, hz, r.a + ry, tall + dk, r.s); } // engel yüksekliği zeminden ölçülür
      for (const [x, y, z, c, R, k, glow] of u.lamps) { const [wx, wz] = at(x, z), hue = new THREE.Color(c); this.lamps.push({ s: r.s, x: wx, y: y0 + y, z: wz, c: hue.clone().multiplyScalar(k * (this.L.lampK ?? 1)), r: R, glow, hue }); }
    }
  }
  /** (s, l) noktasında zemin yüksekliği; binaların altı düzlenir */
  h(s, l) { let y = this.h0(s, l), p; for (const r of this.rooms) { if (!r.pad || Math.abs(s - r.s) > r.R) continue; p ??= this.path.at(s, l, PB); const q = this.local(r, p.x, p.z), d = Math.max(Math.abs(q.x) - r.w / 2, Math.abs(q.z) - r.d / 2); if (d < 4.8) y = lerp(r.y, y, sm(1.8, 4.8, d)); }
    for (const f of this.ayak) { if (Math.abs(s - f.s) > f.R + 12) continue; const q = this.path.at(s, l, PB), dx = q.x - f.x, dz = q.z - f.z, x = dx * f.c - dz * f.n, z = dx * f.n + dz * f.c, ox = Math.max(f.x0 - x, x - f.x1), oz = f.giris ? f.z0 - z : z - f.z1, d = Math.max(ox, oz, 0); if (d < 9) y = lerp(f.y, y, sm(2, 9, d)); if (f.set && ox > .4) y += f.set * sm(.4, 4.5, ox) * (1 - sm(1, 8, oz)) * (.9 + .25 * fbm(s * .15, l * .15)); } return y; }
  h0(s, l) {
    const [a, b] = this.edges(s), b0 = this.base(s), n = this.L.bump ?? .22, inner = (fbm(s * .11, l * .11 + 20) - .5) * n, o = l < a ? a - l : l > b ? l - b : 0; const [z, y, k] = this.mix(s);
    let q = inner; if (z.floor || y.floor) q += lerp(z.floor?.(s, l, a, b) ?? 0, y.floor?.(s, l, a, b) ?? 0, k); for (const w of this.yollar) if (w.h && s > w.s0 && s < w.s1) { const t = this.yolT(w, s, 7), e = (w.i ? b : a) - w.g * (w.w + .9) * t; q += w.h * sm(w.s0 + 5, w.s0 + 13, s) * (1 - sm(w.s1 - 13, w.s1 - 5, s)) * sm(.1, .9, (l - e) * w.g); } if (!o) return b0 + q;
    const i = l > b ? 1 : 0, f = z => (z.side?.[i] ?? this.L.side[i])(s, o, i, this); const yk = this.yollar.length ? 2.5 : 1; return b0 + q * Math.max(0, 1 - o / yk) + lerp(f(z), f(y), k) * (z.floor || y.floor ? Math.min(1, o) : 1);
  }
  /** dünya noktasında zemin yüksekliği (oyun sırasında) */
  ground(x, z) { const p = this.path.project(x, z, this.last?.s ?? 0, PR); return this.h(p.s, p.l); }
  /** köprü ve peron üstü dahil */
  floor(x, z) { const p = this.path.project(x, z, this.last?.s ?? 0, PR); return this.h(p.s, p.l) + this.deck(p.s, p.l); }
  /** kapalı bölümlerde yüzeyler koyulaşır (gökyüzü ışığı içeri girmez) */
  dim(s) { const [z, y, k] = this.mixAt(clamp(s, 0, this.len), 3); return 1 - lerp(z.dark ?? 0, y.dark ?? 0, k); }
  pos(s, l, dy = 0) { const p = this.path.at(s, l); return new V3(p.x, this.h(s, l) + dy, p.z); }
  /** zeminden yüksek yürüme yüzeyi (peron, köprü): üstüne konan nesneler onun yüksekliğinde durur */
  deck(s, l) { const f = this.rooms.length && this.roomAt(s, l) ? .05 : 0; for (const d of this.decks) if (s >= d.s0 && s <= d.s1 && l >= d.l0 && l <= d.l1) return (d.abs != null ? d.abs - this.h(s, l) : d.h) + f; return f; }
  /** o noktada ayağın basacağı yükseklik */
  floor2(s, l) { return this.h(s, l) + this.deck(s, l); }
  frame(s, l, o = {}) { const p = this.path.at(s, l), y = o.abs ?? this.h(s, l) + (this.dk = this.deck(s, l)) + (o.y ?? 0); if (o.abs != null) this.dk = 0; return mtx(p.x, y, p.z, p.a + (o.ry ?? 0), o.sc ?? 1, o.rx, o.rz); }

  mat(n, o = {}) { this.iz.t.add(n);
    const key = n + JSON.stringify(o), ad = n; if (n == 'saman') { o = { ...o, wall: 4, color: 0xd8cfc0 }; n = 'cuval'; } if (this.mats.has(key)) return this.mats.get(key); const { tint, ic, wall, lm, ad: bina, ...rest } = o;
    const m = new THREE.MeshStandardMaterial({ map: tex[`z_${n}_renk`] ?? null, normalMap: tex[`z_${n}_normal`] ?? null, roughness: ROUGH[n] ?? .93, metalness: METAL[n] ?? 0, vertexColors: true, ...rest }), orm = tex[`z_${n}_orm`]; if (orm) { m.roughnessMap = m.aoMap = orm; m.roughness = 1; m.userData.deep = DEEP[n]; m.userData.wall = WALL[n]; } m.userData.wall = wall ?? WALL[n]; if (tint) m.color.set(tint); gained(m.color, n); m.userData.tile = TILE[n] ?? 1; m.userData.doku = n; dress(m, false, ic, lm ? { t: models[bina ?? 'bn' + this.L.id].userData.isik, k: (this.L.lampK ?? 1) * (this.lampy ? 1 : .6) } : null); m.userData.bina = lm ? bina ?? 'bn' + this.L.id : null; this.mats.set(key, m); return m;
  }

  /* ---------- örneklenen nesneler ---------- */
  /** tür kaydı: parts [{geo, mat}], far: görünme uzaklığı, r: engel yarıçapı ya da 'box' */
  kind(name, make) {
    if (this.kinds.has(name)) return this.kinds.get(name); const k = { name, items: [], far: 150, cast: true, surf: 'wood', ...make() }; if (!k.box) { k.box = new THREE.Box3(); for (const p of k.parts) { p.geo.computeBoundingBox(); k.box.union(p.geo.boundingBox); } }
    for (const p of k.parts) { p.geo.boundingSphere ?? p.geo.computeBoundingSphere(); } this.kinds.set(name, k); return k;
  }
  /** paketteki modelden tür */
  model(name, o = {}) {
    return this.kind(name, () => { const parts = []; models[name].traverse(m => { if (m.isMesh) { const mt = m.material.clone(); if (mt.map && !o.keepRough) mt.roughness = Math.max(mt.roughness, .55); if (o.metal != null) mt.metalness = o.metal; if (o.tint) mt.color.set(o.tint); parts.push({ geo: o.cut ? cutLow(m.geometry, o.cut) : m.geometry, mat: dress(mt, true) }); } }); return { parts, ...o }; });
  }
  /** Kapı önü gibi boş kalması gereken alan. Mekân iki kez kurulur: ilk geçiş yalnızca bu alanları toplar */
  hold(s0, s1, l0, l1) { if (this.dry) this.keeps.push([s0, s1, l0, l1]); }
  held(s, l, r = 0) { return this.dolu(s, l, r + .1, 2.6) || !this.own && this.keeps.some(k => s > k[0] - r && s < k[1] + r && l > k[2] - r && l < k[3] + r); }
  reset() { for (const k of this.kinds.values()) k.items = []; this.bins.clear(); this.sol = []; this.col = []; this.lamps = []; this.decks = []; this.sd = this.tohum; this.dry = false; }
  /** Türden bir örnek koyar. o: ry, sc, y, abs, tint, col (false | yarıçap | 'box'), solid, blob */
  put(k, s, l, o = {}) {
    if (typeof k == 'string') { if (!this.kinds.has(k) && !models[k]) { console.warn('eksik model', k); return; } k = this.kinds.get(k) ?? this.model(k); } this.iz.m.add(k.name); if ((o.col ?? k.col ?? 'box') !== false && this.held(s, l, .5) || this.yapi && this.near(k, s, l, o)) return; if (!k.plain && this.inside(s)) k = this.ic(k); const m = this.frame(s, l, o), dk = this.dk, c = new THREE.Color(o.tint ?? 0xffffff), v = (o.shade ?? this.rr(.86, 1.1)) * (o.lit ? 1 : this.dim(s)); c.multiplyScalar(v); const e = m.elements;
    k.items.push({ s, x: e[12], z: e[14], y: e[13], e: Float32Array.from(e), c: [c.r, c.g, c.b] }); if (this.lampy) k.lampy = true;
    const S = typeof (o.sc ?? 1) == 'number' ? [o.sc ?? 1, o.sc ?? 1, o.sc ?? 1] : o.sc, b = k.box, col = o.col ?? k.col ?? 'box';
    if ((o.solid ?? k.solid) !== false) for (const p of k.hit ?? k.parts) this.solid(p.geo, m, k.surf, s);
    if (col !== false && !(o.y > 1.8)) {
      const cx = (b.min.x + b.max.x) / 2 * S[0], cz = (b.min.z + b.max.z) / 2 * S[2], ry = O.rotation.y, C = Math.cos(ry), N = Math.sin(ry), x = e[12] + cx * C + cz * N, z = e[14] - cx * N + cz * C, tall = b.max.y * S[1] + (o.y ?? 0) + dk;
      if (tall > .5) { if (col == 'box') { const q = k.shrink ?? .92; this.block(x, z, (b.max.x - b.min.x) / 2 * S[0] * q, (b.max.z - b.min.z) / 2 * S[2] * q, ry, tall, s); } else this.col.push({ x, z, r: col * S[0], tall, s }); }
    }
    if ((o.blob ?? k.blob ?? true) && !(o.y > .4)) this.blob(s, l, Math.max(b.max.x - b.min.x, 0) * S[0] * .5 + .45, Math.max(b.max.z - b.min.z, 0) * S[2] * .5 + .45, O.rotation.y, o.blobK ?? .8);
    return m;
  }
  /** Türün bir örneğini hazır matrisle koyar (pencere, kapı, sandık gibi yapıya bağlı parçalar): engel ve vuruş yüzeyi eklemez, rastgele sırayı bozmaz */
  place(k, m, s, o = {}) {
    if (this.dis(s)) return;
    if (typeof k == 'string') k = this.kinds.get(k); if (!k) return; this.iz.m.add(k.name); if (this.inside(s)) k = this.ic(k); const e = m.elements, c = new THREE.Color(o.tint ?? 0xffffff).multiplyScalar((o.shade ?? 1) * this.dim(s));
    k.items.push({ s, x: e[12], z: e[14], y: e[13], e: Float32Array.from(e), c: [c.r, c.g, c.b] }); if (this.lampy) k.lampy = true;
  }
  /** nesne bir binanın içine ya da duvarına mı denk geliyor */
  near(k, s, l, o) {
    if (o.y > 9 || !this.rooms.some(r => Math.abs(r.s - s) < r.R + 14) && !this.ayak.some(r => Math.abs(r.s - s) < r.R + 14)) return false; const b = k.box, S = Math.max(...[o.sc ?? 1].flat()), x = Math.max(-b.min.x, b.max.x) * S, z = Math.max(-b.min.z, b.max.z) * S; if (this.dolu(s, l, b.max.y * S > 4 ? Math.min(4.5, Math.max(1.5, Math.max(x, z) * .85)) : .3)) return true; if (Math.max(x, z) < 1.6 || k.blob === false && k.col !== false && k.col < 1) return false;
    const a = o.ry ?? 0, C = Math.cos(a), N = Math.sin(a); for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const p = i * x / 2.2, q = j * z / 2.2; if (this.dolu(s + p * N - q * C, l + p * C + q * N, .1)) return true; } return false;
  }
  /** nesnenin dibindeki yumuşak temas gölgesi */
  blob(s, l, rx, rz, ry, k = .8) { if (this.dis(s) || this.yapi && this.dolu(s, l, .2)) return; if (this.dim(s) < .55) k *= .7; const p = this.path.at(s, l), K = this.kind('_golge', () => ({ parts: [{ geo: new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), mat: blobMat() }], far: 90, cast: false, plain: true })), y = this.h(s, l) + this.deck(s, l); K.items.push({ s, x: p.x, z: p.z, y, e: Float32Array.from(mtx(p.x, y + .035, p.z, ry, [rx, 1, rz]).elements), c: [k, k, k] }); }
  block(x, z, hx, hz, ry, tall, s) { if (this.dis(s)) return; this.col.push({ x, z, r: Math.min(hx, hz), hx, hz, c: Math.cos(ry), n: Math.sin(ry), tall, s }); }
  solid(geo, m, surf, s, extra) { const o = new THREE.Mesh(geo, HITM); o.matrixAutoUpdate = false; o.matrix.copy(m); o.matrixWorld.copy(m); o.userData = { surf, crown: null, ...extra }; geo.boundingSphere ?? geo.computeBoundingSphere(); this.sol.push({ s, r: geo.boundingSphere.radius * m.getMaxScaleOnAxis(), o }); return o; }

  /* ---------- birleştirilmiş yapı ---------- */
  /** geometriyi (dünya ya da çerçeve koordinatında) malzemesine göre 40 metrelik parçalara ekler */
  /** karlı mekânda tünel ve bina içi: kar tutmayan malzeme ve türler */
  inside(s) { return !!this.L.snow && !!this.zones[this.zoneAt(clamp(s, 0, this.len))].roofed; }
  ic(k) { return this.kind(k.name + '_ic', () => ({ ...k, name: k.name + '_ic', items: [], parts: k.parts.map(p => ({ geo: p.geo, mat: p.mat.isMeshStandardMaterial && !k.keep ? dress(p.mat.clone(), true, true) : p.mat })) })); }
  add(mat, geo, m, s, o = {}) {
    if (this.dis(s)) return geo; if (this.dry) { this.rnd(); this.rnd(); o.shade ?? this.rnd(); return geo; } // deneme geçişi: yalnız sayı sırası korunur
    if (typeof mat == 'string') mat = this.mat(mat, this.inside(s) ? { ...o.mat, ic: 1 } : o.mat); let g = plain(geo.clone()); if (mat.map && o.uv !== false) g = duzUV(g, m ? OLC.setFromMatrixScale(m).toArray() : undefined); if (m) g.applyMatrix4(m); const t = 1 / (mat.userData.tile ?? 1), uv = g.attributes.uv, ox = this.rnd(), oy = this.rnd(); if (o.uv !== false) for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * t + ox, uv.getY(i) * t + (o.fixV ? 0 : oy));
    const c = new THREE.Color(o.tint ?? 0xffffff).multiplyScalar((o.shade ?? this.rr(.9, 1.06)) * this.dim(s)); if (g.attributes.color) { const C = g.attributes.color; for (let i = 0; i < C.count; i++) C.setXYZ(i, C.getX(i) * c.r, C.getY(i) * c.g, C.getZ(i) * c.b); } else shadeG(g, () => [c.r, c.g, c.b]);
    if (o.as) { if (o.solid !== false) this.solid(g, new M4(), o.surf ?? 'rock', s, o.extra); return g; } // görünüşü Blender parçasından gelir, burada yalnızca vuruş yüzeyi kalır
    const key = (s / CH | 0) + '|' + mat.uuid; if (!this.bins.has(key)) this.bins.set(key, { mat, s: ((s / CH | 0) + .5) * CH, l: [], cast: o.cast ?? true }); this.bins.get(key).l.push(g);
    if (o.solid !== false) this.solid(g, new M4(), o.surf ?? 'rock', s, o.extra); return g;
  }
  /** kutu: [genişlik (l), yükseklik, boy (s)]; tabanı y yüksekliğinde */
  box(mat, s, l, [x, y, z], o = {}) {
    if (o.col !== false && this.held(s, l, .5) || this.yapi && this.dolu(s, l, .2)) return;
    const n = v => this.lampy ? Math.min(12, Math.ceil(v / 1.6)) : 1, m = this.frame(s, l, o).multiply(new M4().makeTranslation(0, y / 2, 0)), dk = this.dk, ry = O.rotation.y; this.add(mat, boxG(x, y, z, n(x), n(y), n(z)), m, s, { solid: false, ...o, ...(o.as && { solid: false }) }); if (o.as?.length > 1) this.place(o.as, m.clone().multiply(new M4().makeTranslation(0, -y / 2, 0)).multiply(new M4().makeScale(x, y, z)), s, o); if (o.solid !== false) this.solid(unit, m.clone().multiply(new M4().makeScale(x, y, z)), o.surf ?? 'rock', s);
    const yy = o.y ?? 0; if (o.col !== false && yy < 1.7 && yy + y > .5 && !o.rx && !o.rz) this.block(m.elements[12], m.elements[14], x / 2, z / 2, ry, yy + y + dk, s); if (o.blob) this.blob(s, l, x / 2 + .4, z / 2 + .4, ry, .75); return m;
  }
  /** Duvar: yerel x boyunca len, yükseklik h. open: [[x, genişlik, alt, üst]] boşluklar; ruin: 0..1 üst kenarın kırıklığı */
  wall(mat, s, l, ry, len, h, o = {}) {
    if (o.col !== false && this.held(s, l, .5)) return; const { t = .32, open = [], ruin = 0, step = .42 } = o, H = len / 2, top = x => { if (!ruin) return h; const q = fbm(x * .35 + s * 1.7 + l, s * .37 + ry) * 1.25 - .1 + (hash(Math.floor(x / step) + s, l) - .5) * .22; return Math.max(.35, h * (1 - ruin * clamp(1.15 - q * 1.25, 0, 1))); };
    const doors = open.filter(q => q[2] < .1).sort((a, b) => a[0] - b[0]), S = new THREE.Shape(); S.moveTo(-H, 0); for (const [x, w, , y1] of doors) { S.lineTo(x - w / 2, 0); S.lineTo(x - w / 2, y1); S.lineTo(x + w / 2, y1); S.lineTo(x + w / 2, 0); } S.lineTo(H, 0);
    const full = doors.map(q => [...q]), over = x => { let m = 0; for (const [dx, w, , y1] of doors) if (Math.abs(x - dx) < w / 2 + step) m = y1 + .3; return m; }, T = [];
    if (ruin) { const n = Math.ceil(len / step); for (let i = n; i > 0; i--) { const x0 = H - (n - i) * len / n, x1 = x0 - len / n, y = Math.max(over((x0 + x1) / 2), Math.round(top((x0 + x1) / 2) / .14) * .14); S.lineTo(x0, y); S.lineTo(x1, y); T.push([(x0 + x1) / 2, y]); } } else { S.lineTo(H, h); S.lineTo(-H, h); }
    const at = x => ruin ? Math.min(...T.filter(q => Math.abs(q[0] - x) < 1).map(q => q[1]), h) : h; for (const [x, w, y0, y1] of open) if (y0 >= .1) { const mn = Math.min(at(x - w / 2), at(x), at(x + w / 2)); if (y1 + .2 < mn) { const p = new THREE.Path(); p.moveTo(x - w / 2, y0); p.lineTo(x - w / 2, y1); p.lineTo(x + w / 2, y1); p.lineTo(x + w / 2, y0); p.closePath(); S.holes.push(p); full.push([x, w, y0, y1]); } }
    const g = new THREE.ExtrudeGeometry(S, { depth: t, bevelEnabled: false }).translate(0, 0, -t / 2), m = this.frame(s, l, { ...o, ry }), dk = this.dk, r = O.rotation.y; shadeG(g, (x, y) => .72 + .28 * sm(0, .9, y)); this.add(mat, g, m, s, o);
    if (o.col !== false && !(o.y > 1.8)) { let x0 = -H; const seg = (a, b) => { if (b - a < .15) return; const c = (a + b) / 2, v = new V3(c, 0, 0).applyMatrix4(m); let hh = h; if (ruin) { const q = T.filter(k => k[0] > a - .3 && k[0] < b + .3).map(k => k[1]); hh = Math.max(...q); } this.block(v.x, v.z, (b - a) / 2, t / 2, r, hh + dk, s); }; for (const [x, w] of doors) { seg(x0, x - w / 2); x0 = x + w / 2; } seg(x0, H); }
    m.holes = full; m.t = t; return m;
  }
  /** Kesiti yol boyunca uzatır. prof: [[l, y], ...] ya da s => prof; yükseklikler tabana göre */
  sweep(mat, prof, s0, s1, o = {}) {
    const st = o.step ?? 2; if (typeof mat == 'string') mat = this.mat(mat, { side: DS, ...o.mat, ...(this.inside((s0 + s1) / 2) ? { ic: 1 } : {}) });
    for (let a = s0; a < s1 - .01; a += 20) {
      const b = Math.min(s1, a + 20), n = Math.max(1, Math.round((b - a) / st)), p = [], uv = [], ix = [], col = []; let N = 0;
      for (let i = 0; i <= n; i++) { const s = lerp(a, b, i / n), P = typeof prof == 'function' ? prof(s) : prof, y0 = o.flat ? this.base(s) : this.base(s); let u = 0; N = P.length; P.forEach(([l, y, c = 1], j) => { const q = this.path.at(s, l, PT); if (j) u += Math.hypot(l - P[j - 1][0], y - P[j - 1][1]); p.push(q.x, y0 + y, q.z); uv.push(o.swap ? u : s, o.swap ? s : u); col.push(c, c, c); }); }
      const flip = o.flip; for (let i = 0; i < n; i++) for (let j = 0; j < N - 1; j++) { const q = i * N + j, r = q + N; flip ? ix.push(q, q + 1, r, q + 1, r + 1, r) : ix.push(q, r, q + 1, q + 1, r, r + 1); }
      let g = new THREE.BufferGeometry(); g.setAttribute('position', new F32(p, 3)); g.setAttribute('uv', new F32(uv, 2)); g.setAttribute('color', new F32(col, 3)); g.setIndex(ix); if (o.hard) { g = g.toNonIndexed(); } g.computeVertexNormals(); this.add(mat, g, null, Math.min(a + 10, this.len + 55), { fixV: true, ...o });
    }
  }
  /** boru: (l, y) ekseninde yol boyunca */
  pipe(mat, l, y, r, s0, s1, o = {}) { const n = r > .3 ? 14 : 8; this.sweep(mat, Array.from({ length: n + 1 }, (_, i) => { const a = i / n * Math.PI * 2; return [l + Math.cos(a) * r, y + Math.sin(a) * r]; }), s0, s1, { swap: true, step: 4, ...o }); }

  /* ---------- lambalar ---------- */
  /** dünya ışığı: kabuklara pişer, oyuncunun silahını da aydınlatır. o: r menzil, k güç, c renk, glow: hale boyu */
  lamp(s, l, y, o = {}) { if (this.dis(s) || this.yapi && this.dolu(s, l, .3)) return; const p = this.path.at(s, l), c = new THREE.Color(o.c ?? 0xffc27a).multiplyScalar((o.k ?? 9) * (this.L.lampK ?? 1)); this.lamps.push({ s, x: p.x, y: (o.abs ?? this.h(s, l)) + (o.abs != null ? 0 : y), z: p.z, c, r: o.r ?? 13, glow: o.glow ?? 1.1, hue: new THREE.Color(o.c ?? 0xffc27a) }); }
  light(x, y, z, s, L = this.lamps) { // -> [renk, yön]
    let i = this.li ?? 0; while (i > 0 && L[i - 1].s > s - 34) i--; while (i < L.length && L[i].s < s - 34) i++; this.li = i; const r = LR; r.fill(0); for (; i < L.length && L[i].s < s + 34; i++) { const q = L[i], dx = q.x - x, dy = q.y - y, dz = q.z - z, d = Math.hypot(dx, dy, dz) || .01; if (d > q.r) continue; const k = (1 - d / q.r) ** 2 / (1 + d * d * .09), w = k * (q.c.r + q.c.g + q.c.b) / d; r[0] += q.c.r * k; r[1] += q.c.g * k; r[2] += q.c.b * k; r[3] += dx * w; r[4] += dy * w; r[5] += dz * w; } return r;
  }
  bake(g, s, m) { if (!this.lampy && !g.attributes.lu) return g; const P = g.attributes.position, a = new Float32Array(P.count * 3), b = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const r = this.light(P.getX(i), P.getY(i), P.getZ(i), s); a.set(r.subarray(0, 3), i * 3); b.set(r.subarray(3, 6), i * 3); } g.setAttribute('aL', new F32(a, 3)); g.setAttribute('aD', new F32(b, 3)); return g; }

  /* ---------- zemin ---------- */
  *terrain() {
    const L = this.L, F0 = this.ayak.find(f => f.giris), F1 = this.ayak.find(f => !f.giris), b0 = F0 ? -(F0.z1 - F0.z0) / 2 : -8, b1 = F1 ? this.len + (F1.z1 - F1.z0) / 2 : this.len + 10, n1 = Math.round((b1 - b0) / (LOW ? 2 : 1.6)), st = (b1 - b0) / n1, son = b1, IN = L.cols ?? 9, OUT = L.out ?? [.45, 1, 1.7, 2.6, 3.8, 5.4, 7.5, 10.5, 14.5, 20, 28, 38, 52], n = n1 + Math.ceil(46 / st), p = [], B = [], ix = [], uv = [], C = [], K = IN + OUT.length * 2; const mat = this.gmat = groundMat(L);
    for (let i = 0; i <= n; i++) {
      if (i % 6 == 5) yield; const s = b0 + i * st, [a, b] = this.edges(s), ls = [...OUT.map(o => a - o).reverse(), ...Array.from({ length: IN }, (_, k) => lerp(a, b, k / (IN - 1))), ...OUT.map(o => b + o)], [z, y, k] = this.mix(s), dm = this.dim(s);
      for (const l of ls) { const q = this.path.at(s, l, PT); p.push(q.x, this.h(s, l) - (this.rooms.length && this.roomAt(s, l, -.5) ? .45 : 0), q.z); uv.push(0, 0); const f = z => z.verge?.(s, l, a, b) ?? L.verge(s, l, a, b), v = lerp(f(z), f(y), k); B.push(v); const o = Math.max(a - l, l - b, 0), d = L.edgeDark ? 1 - L.edgeDark * Math.exp(-(((o - .2) / .9) ** 2)) : 1, D = d * dm; C.push(D, D, D); }
      if (i) for (let j = 1; j < K; j++) { const c = i * K + j, d = c - K; ix.push(d - 1, d, c - 1, d, c, c - 1); }
    }
    { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (let i = 0; i < p.length; i += 3) { a = Math.min(a, p[i]); c = Math.max(c, p[i]); b = Math.min(b, p[i + 2]); d = Math.max(d, p[i + 2]); } const H = this.hor = new Horizon(a, b, c, d); for (let i = 1; i <= n; i++) for (let j = 1; j < K; j++) { const q = i * K + j; H.quad(p, q, q - 1, q - K, q - K - 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new F32(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const N = g.attributes.normal.array, rows = Math.round(CH / st);
    for (let i = 0; i < n; i += i < n1 && i + rows > n1 ? n1 - i : rows) {
      yield; const e = Math.min(n, i + rows, i < n1 ? n1 : n), q = new THREE.BufferGeometry(), cut = (a, w) => a.slice(i * K * w, (e + 1) * K * w), id = []; for (let r = 0; r < e - i; r++) for (let j = 1; j < K; j++) { const c = (r + 1) * K + j, d = c - K; id.push(d - 1, d, c - 1, d, c, c - 1); }
      q.setAttribute('position', new F32(cut(p, 3), 3)); q.setAttribute('normal', new F32(cut(N, 3), 3)); q.setAttribute('uv', new F32(cut(uv, 2), 2)); q.setAttribute('color', new F32(cut(C, 3), 3)); q.setAttribute('aB', new F32(cut(B, 1), 1)); q.setIndex(id); const s = b0 + (i + e) / 2 * st; this.bake(q, s);
      const c = this.ayak.length ? kes(q, this.ayak) : q, arka = s > son; const m = new THREE.Mesh(c, mat); m.renderOrder = ORDER.land; m.receiveShadow = true; if (L.landShadow) casting(m); this.group.add(m); this.chunks.push({ s, m, arka }); if (!arka) this.solid(c, new M4(), L.surf ?? 'sand', s, { ground: true });
    }
  }
  /** yerleştirme bitti: ağları kur */
  *finish() {
    this.lamps.sort((a, b) => a.s - b.s); lampy = this.lampy; yield* this.terrain(); for (const c of this.col) if (c.y1 == null) { const p = this.path.project(c.x, c.z, c.s, PR); c.y1 = this.h(p.s, p.l) + c.tall; c.y0 = -1e3; } yield;
    for (const { mat, s, l, cast } of this.bins.values()) { const g = mergeGeometries(l.map(q => { const c = plain(q); return c; })); if (!g) { console.error('birleşmedi', mat); continue; } this.bake(g, s); const m = new THREE.Mesh(g, mat); if (cast) casting(m); m.receiveShadow = true; this.group.add(m); this.chunks.push({ s, m }); yield; } this.bins.clear();
    for (const k of this.kinds.values()) {
      yield; k.items.sort((a, b) => a.s - b.s); let cap = 1, j = 0; const I = k.items; if (LOW && k.far < 60) k.far *= .7; for (let i = 0; i < I.length; i++) { while (I[i].s - I[j].s > k.far * 2 + 4) j++; cap = Math.max(cap, i - j + 1); } k.s = Float32Array.from(I, e => e.s); k.B = spheres([...k.parts, ...(k.uzak ?? [])].map(p => p.geo), I.map(e => e.e));
      if (k.lampy && !k.plain) { for (const e of I) { const r = this.light(e.x, e.y + 1, e.z, e.s); e.L = Float32Array.from(r); } }
      // uzaklık basamakları: 0 tam model, sonrakiler sade kopya
      const tri = k.parts.reduce((a, p) => a + (p.geo.index?.count ?? 0) / 3, 0), size = Math.max(...k.box.getSize(new THREE.Vector3()).toArray()), many0 = !k.plain && k.lod !== false && !k.uzak, H = k.bas = many0 ? ortak(k.parts.map(p => p.geo)) : null, many = !H && many0 && tri > 390 && I.length > 14 && k.parts.every(p => p.geo.index);
      for (const e of I) e.z2 = Math.hypot(e.e[0], e.e[1], e.e[2]); const top = LOW && tri > 6000 && k.parts.every(p => p.geo.index) ? Math.min(.3, 9000 / tri) : 1; k.steps = H ? H.map((_, i) => i) : k.uzak ? [1, 0] : many ? !LOW && /^ot\d/.test(k.name) ? GRASS : !LOW && tri > 40000 ? TREE : tri > 8000 ? [top, .22, .05] : [1, .4, .12] : [top]; if (H) k.R = Math.max(...k.parts.map(p => yaricap(p.geo))); else for (const f of k.steps) if (f && f < 1) for (const { geo } of k.parts) if (geo.index.count > 180) { simple(geo, f); yield; } const miss = k.steps.map(() => 0); let leaf = false; k.fade = false;
      const dyn = w => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * w), w); a.setUsage(THREE.DynamicDrawUsage); return a; };
      k.levels = k.steps.map((f, lv) => { const M4s = dyn(16), Cs = dyn(3), lamp = k.lampy && !k.plain ? [dyn(3), dyn(3)] : null, hit = k.parts.some(p => p.geo.attributes.aSway) ? new THREE.InstancedBufferAttribute(new Float32Array(cap), 1) : null; return (f || H ? k.parts : k.uzak).map(({ geo, mat }, pi) => { // basamağın bütün parçaları aynı örnek verisini kullanır
        if (H) { const q = H[lv].g[pi], w = new THREE.BufferGeometry(); w.attributes = geo.attributes; w.index = q == geo ? geo.index : new THREE.BufferAttribute(q.index.array, 1); w.boundingSphere = geo.boundingSphere; geo = w; } else
        if (f && f < 1 && geo.index.count > 180) { geo = simple(geo, f); const i = k.steps.indexOf(f); if (geo.userData.thin) leaf = true; else miss[i] = Math.max(miss[i], geo.userData.err); }
        if (many && (mat.alphaTest > 0 || mat.alphaToCoverage)) { k.fade = true; faded(mat); }
        const g = new THREE.BufferGeometry(); g.index = geo.index; for (const n in geo.attributes) g.attributes[n] = geo.attributes[n]; g.boundingSphere = geo.boundingSphere; const sway = geo.attributes.aSway, m = new THREE.InstancedMesh(g, sway ? lv ? lite(mat) : near(mat) : mat, 0); if (sway) { m.renderOrder = ORDER.leaf(lv); if (!k.cast) m.layers.set(UFAK); } m.instanceMatrix = M4s; m.instanceColor = Cs; m.frustumCulled = false; m.receiveShadow = !k.plain; m.count = 0; m.visible = false;
        if (geo.attributes.aSway) g.setAttribute('aHit', hit); if (lamp) { g.setAttribute('aL', lamp[0]); g.setAttribute('aD', lamp[1]); }
        if (k.plain) m.renderOrder = 1; this.group.add(m); return m;
      }); }); k.meshes = k.levels.flat(); if (!LOW && !k.plain && (L => L.water || L.ground.puddle > 0)(this.L)) k.levels[0].forEach((m, pi) => { if (!(m.layers.mask & 1)) return; const V = k.levels.map(l => l[pi]); if (V.every(Boolean)) for (const c of aynaKopya(V, m.geometry.attributes.aSway ? 2 : 1)) { this.group.add(c); k.meshes.push(c); } });
      /* gölge verenler ayrı listede: kadraj dışındaki ağacın da gölgesi düşer */
      if (k.cast) k.shade = k.levels.map(l => { const M = dyn(16); return l.map(o => { const g = new THREE.BufferGeometry(); g.index = o.geometry.index; for (const n of ['position', 'normal', 'uv']) if (o.geometry.attributes[n]) g.attributes[n] = o.geometry.attributes[n]; g.boundingSphere = o.geometry.boundingSphere; const m = new THREE.InstancedMesh(g, o.material, 0); m.instanceMatrix = M; m.frustumCulled = false; m.castShadow = true; m.layers.set(STAT); m.visible = false; this.group.add(m); return m; }); });
      // geçiş uzaklığı (ölçek 1 için): sapma ekranda bir pikselin altına inince; seyrelen yapraklar yumuşak geçişle
      if (H) k.sw = null; else if (k.uzak) k.sw = [34]; else if (many) { const q = leaf ? size * (LOW ? 4.6 : 6.5) : 0, u = PX * (k.fade ? 1.4 : 2), f = 1 * (LOW ? .75 : 1), a = Math.max(miss[1] * u, size * 3.2 * f, q), b = Math.max(miss[2] * u, size * 7 * f, q * 2.4, a * 1.5); k.sw = [a, b]; if (k.steps == GRASS) k.sw = GRASS_AT; else if (k.steps == TREE) k.sw = TREE_AT.map(t => t * size * (MAXTEX < 4096 ? .7 : 1)); }
      if (k.fade) for (const l of k.levels) { const a = dyn(1); for (const m of l) m.geometry.setAttribute('aF', a); }
    }
    for (const n of DOLU) for (const e of [...this.kinds.get(n)?.items ?? []].sort((a, b) => a.y - b.y)) this.hor.solid(e.e, this.kinds.get(n).box); this.hor.close();
    yield; for (const e of this.sol) { yield* hazirBvh(e.o); yield; } this.sol.sort((a, b) => a.s - b.s); this.col.sort((a, b) => a.s - b.s); if (this.lamps.length) this.group.add(this.halos = halo(this.lamps)); this.group.updateMatrixWorld(true); this.group.matrixWorldAutoUpdate = false; this.hazir = true;
  }
  /* ---------- akış ---------- */
  update(cam, yaw, force) {
    const p = this.path.project(cam.x, cam.z, this.last?.s ?? 0, {}), s = p.s, was = this.last; if (!was || force || Math.abs(was.w - s) > 4) {
      this.yakinS = this.sol.filter(e => Math.abs(e.s - s) < 85 + Math.min(40, e.r)).map(e => e.o); this.yakinC = this.col.filter(c => Math.abs(c.s - s) < 80); this.yakinF = this.sol.filter(e => !e.o.userData.ground && Math.abs(e.s - s) < 10 + e.r).map(e => e.o); for (const c of this.chunks) c.m.visible = Math.abs(c.s - s) < this.view + CH && !(c.arka && this.kesik); p.w = s; this.degisti = true;
    } else p.w = was.w;
    if (look(camera, !was || force)) this.fill(s, view.x, view.z, this.path.at(s, 0, PT).a); this.last = p; return p;
  }
  /** Örneğin uzaklık basamağı; geçişteyse iki basamak birden: FI ilk basamak, FW ilk basamağın payı */
  step(k, e, d, b, st) {
    FI = 0; FW = 1; if (k.bas) { const B = k.B, z = e.z2; FI = kac(k.bas, (Math.hypot(B[b] - view.x, B[b + 1] - view.y, B[b + 2] - view.z) / z - k.R * .8) / view.px); if (st) FI = Math.max(FI, kac(k.bas, st / z)); return; } const S = k.sw; if (S) for (let j = 0; j < S.length; j++) { const r = k.fade ? S[j] * e.z2 : Math.max(14 + j * 14, S[j] * e.z2); if (d < r) break; if (k.fade && d < r * 1.18) { FI = j; FW = 1 - (d - r) / (r * .18); break; } FI = j + 1; }
    if (st) FW = 1; // geçişteki örneğin yalnız ince hâli gölge verir: iki hâli üst üste binmez
    if (st && k.fade && !FI && k.steps[1] == .5) FI = 1; // gölgede yaprağın kıvrımı görünmez: dış çizgisi aynı kalan düz yaprak yeter
  }
  /** s çevresindeki örnek aralığı */
  span(k, s, far) { const S = k.s; let a = 0, b = S.length; while (a < b) { const m = a + b >> 1; S[m] < s - far ? a = m + 1 : b = m; } SA = a; b = S.length; while (a < b) { const m = a + b >> 1; S[m] < s + far ? a = m + 1 : b = m; } SB = a; }
  /** kadraja giren örnekler; yakından uzağa doğru, önde duran arkadakini örtsün diye */
  fill(s, cx, cz, a) {
    const P = view.P, hor = this.hor; hor.scan(); const up = -Math.sin(a) * P[12] - Math.cos(a) * P[14] > 0;
    for (const k of this.kinds.values()) {
      if (!k.items.length) continue; const I = k.items, B = k.B, far = Math.min(k.far, this.view), f2 = far * far, V = k.levels; this.span(k, s, far); for (const l of V) l.n = 0;
      for (let q = SA; q < SB; q++) {
        const i = up ? q : SA + SB - 1 - q, e = I[i], dx = e.x - cx, dz = e.z - cz, d2 = dx * dx + dz * dz; if (d2 > f2) continue; const b = i * 4; if (!seen(B[b], B[b + 1], B[b + 2], B[b + 3]) || d2 > 100 && hor.hides(B[b], B[b + 1], B[b + 2], B[b + 3])) continue;
        const d = Math.sqrt(d2), g = far < 100 ? Math.min(1, (far - d) / (far * .14)) : 1; this.step(k, e, d, b); // sınıra yakın küçük nesneler birden belirmesin, büyüyerek gelsin
        for (let t = 0; t < (FW < 1 ? 2 : 1); t++) {
          const l = V[FI + t], n = l.n++, m = l[0], C = m.instanceColor.array, E = m.instanceMatrix.array, A = m.geometry.attributes; E.set(e.e, n * 16); if (g < 1) for (let j = 0; j < 11; j++) E[n * 16 + j] *= g; C.set(e.c, n * 3);
          if (k.fade) A.aF.array[n] = FW < 1 ? t ? -FW : FW : 0; if (e.L) { const L = A.aL?.array, D = A.aD?.array; if (L) for (let j = 0; j < 3; j++) { L[n * 3 + j] = e.L[j]; D[n * 3 + j] = e.L[j + 3]; } }
        }
      }
      for (const l of V) {
        const n = l.n, was = l[0].count; for (const m of l) { m.count = n; m.visible = n > 0; } if (!n && !was) continue; const m = l[0], A = m.geometry.attributes;
        sent(m.instanceMatrix, n); sent(m.instanceColor, n); if (A.aL) { sent(A.aL, n); sent(A.aD, n); } if (k.fade) sent(A.aF, n);
      }
    }
  }
  /** Gölge penceresine giren örnekler. @param inside küre sınaması */
  casters = inside => {
    const cx = camera.position.x, cz = camera.position.z, s = this.last?.s ?? 0;
    for (const k of this.kinds.values()) {
      const V = k.shade; if (!V || !k.items.length) continue; const I = k.items, B = k.B, far = Math.min(k.far, this.view), f2 = far * far; this.span(k, s, far); for (const l of V) l.n = 0;
      for (let i = SA; i < SB; i++) {
        const e = I[i], dx = e.x - cx, dz = e.z - cz, d2 = dx * dx + dz * dz, b = i * 4; if (d2 > f2 || !inside(B[b], B[b + 1], B[b + 2], B[b + 3])) continue;
        const d = Math.sqrt(d2), g = far < 100 ? Math.min(1, (far - d) / (far * .14)) : 1; this.step(k, e, d, b, view.st);
        for (let t = 0; t < (FW < 1 ? 2 : 1); t++) { const l = V[FI + t], n = l.n++, E = l[0].instanceMatrix.array; E.set(e.e, n * 16); if (g < 1) for (let j = 0; j < 11; j++) E[n * 16 + j] *= g; }
      }
      for (const l of V) { const n = l.n; for (const m of l) { m.count = n; m.visible = n > 0; } if (n) sent(l[0].instanceMatrix, n); }
    }
  };
  dispose() {
    this.yazi?.dispose(); this.yaziMat?.dispose(); scene.remove(this.group); this.group.traverse(o => o.geometry?.dispose()); for (const { m } of this.chunks) m.geometry.dispose(); for (const k of this.kinds.values()) for (const m of [...k.meshes ?? [], ...k.shade?.flat() ?? []]) { m.geometry.dispose(); m.dispose(); if (!k.keep) m.material.userData.shared || m.material.dispose(); }
    this.gmat?.dispose(); if (this.kendi) for (const m of this.mats.values()) m.dispose(); this.halos?.material.dispose(); this.halos?.geometry.dispose(); this.sol = []; this.col = [];
  }
}
/** Zeminden binaların oturduğu dikdörtgenleri keser: bodruma toprak girmesin. Köşe verileri kesim yerinde ara değer alır */
function kes(g, F) {
  const A = Object.entries(g.attributes), W = A.map(([, a]) => a.itemSize), n = W.reduce((x, y) => x + y, 0), I = g.index.array, V = [], D = [], ix = [], P = g.attributes.position; let var1 = false; const oku = i => { const v = new Float64Array(n); let o = 0; for (const [, a] of A) for (let j = 0; j < a.itemSize; j++) v[o++] = a.array[i * a.itemSize + j]; return v; }, map = new Map(), eski = i => { if (!map.has(i)) { map.set(i, V.length); V.push(oku(i)); } return map.get(i); }, p0 = A.findIndex(([k]) => k == 'position'), po = W.slice(0, p0).reduce((x, y) => x + y, 0);
  const R = F.flatMap(f => f.g.map(q => ({ f, q: [q[0] + .12, q[1] - .12, q[2] + .12, q[3] - .12] }))), yer = (f, x, z) => { const dx = x - f.x, dz = z - f.z; return [dx * f.c - dz * f.n, dx * f.n + dz * f.c]; };
  for (let t = 0; t < I.length; t += 3) {
    let poly = [[I[t], I[t + 1], I[t + 2]]], cut = false; for (const { f, q } of R) { const L = [0, 1, 2].map(j => yer(f, P.getX(I[t + j]), P.getZ(I[t + j]))); if (Math.max(...L.map(v => v[0])) <= q[0] || Math.min(...L.map(v => v[0])) >= q[1] || Math.max(...L.map(v => v[1])) <= q[2] || Math.min(...L.map(v => v[1])) >= q[3]) continue; if (!cut) { cut = true; poly = [[oku(I[t]), oku(I[t + 1]), oku(I[t + 2])]]; } const out = [];
      for (let g of poly) for (const [e, sg, lim] of [[0, -1, q[0]], [0, 1, q[1]], [1, -1, q[2]], [1, 1, q[3]]]) { if (g.length < 3) break; const dis = v => (yer(f, v[po], v[po + 2])[e] - lim) * sg, a = [], b = []; for (let i = 0; i < g.length; i++) { const u = g[i], w = g[(i + 1) % g.length], du = dis(u), dw = dis(w); (du >= 0 ? a : b).push(u); if (du * dw < 0) { const k = du / (du - dw), m = u.map((x, j) => x + (w[j] - x) * k); a.push(m); b.push(m); } } if (a.length > 2) out.push(a); g = b; }
      poly = out; }
    if (!cut) { ix.push(eski(I[t]), eski(I[t + 1]), eski(I[t + 2])); continue; } var1 = true; for (const g of poly) { const b = V.length; V.push(...g); for (let i = 2; i < g.length; i++) ix.push(b, b + i - 1, b + i); }
  }
  if (!var1) return g; const r = new THREE.BufferGeometry(); let o = 0; A.forEach(([k], i) => { const w = W[i], a = new Float32Array(V.length * w); V.forEach((v, q) => { for (let j = 0; j < w; j++) a[q * w + j] = v[o + j]; }); r.setAttribute(k, new F32(a, w)); o += w; }); r.setIndex(ix); return r;
}
/** bir metrenin bir metre öteden kapladığı piksel (yaklaşık): sapma × PX = farkın bir piksele indiği uzaklık */
const PX = LOW ? 560 : 700;
/** modelin tabanındaki toprak plakasını atar */
function cutLow(g, y) { const P = g.attributes.position, I = g.index.array, k = []; for (let i = 0; i < I.length; i += 3) if (Math.max(P.getY(I[i]), P.getY(I[i + 1]), P.getY(I[i + 2])) > y) k.push(I[i], I[i + 1], I[i + 2]); const n = new THREE.BufferGeometry(); for (const a in g.attributes) n.setAttribute(a, g.attributes[a]); n.setIndex(k); return n; }
/** sıkıştırılmış köşe verisini birleştirmeye uygun kayan noktaya açar */
const GET = ['getX', 'getY', 'getZ', 'getW'], FL = new WeakMap(); export function floats(g) { if (FL.has(g)) return FL.get(g); const n = new THREE.BufferGeometry(), P = g.attributes.position.count, f = (a, w, k) => { const r = new Float32Array(P * w); for (let i = 0; i < P; i++) for (let j = 0; j < w; j++) r[i * w + j] = a[GET[j]](i) * k; return new F32(r, w); }; for (const [a, w, k] of [['position', 3, 1], ['normal', 3, 1], ['uv', 2, 1], ['color', 3, 255 / 200]]) if (g.attributes[a]) n.setAttribute(a, f(g.attributes[a], w, k)); n.setIndex(Array.from(g.index.array)); if (g.userData.bas) n.userData.bas = g.userData.bas; /* köşe sırası aynı: hazır basamaklar geçerli */ FL.set(g, n); return n; }
/** örnek verisinin yalnızca dolu kısmını ekran kartına yollar */
const sent = (a, n) => { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; };
const DOLU = ['kont', 'silo']; // içi dolu, arkasını bütünüyle kapatan türler
let FI = 0, FW = 1, SA = 0, SB = 0;
const PB = {}, RL = {}, PR = {}, PT = {}, LR = new Float32Array(6); export const HITM = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
let bm; function blobMat() {
  if (bm) return bm; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), im = x.createImageData(64, 64); for (let i = 0; i < 4096; i++) { const u = Math.abs((i % 64) / 31.5 - 1), v = Math.abs((i >> 6) / 31.5 - 1), d = Math.max(0, 1 - Math.pow(Math.pow(u, 3) + Math.pow(v, 3), 1 / 3)); const k = Math.min(1, d * 1.7); im.data[i * 4 + 3] = 255 * k * k * (3 - 2 * k); } x.putImageData(im, 0, 0);
  bm = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); bm.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.a*=vColor.r*.72;\ndiffuseColor.rgb=vec3(0.);').replace('#include <opaque_fragment>', 'float fd=1.-smoothstep(45.,85.,length(vWpp));gl_FragColor=vec4(0.,0.,0.,diffuseColor.a*fd);').replace('void main() {', 'varying vec3 vWpp;\nvoid main() {').replace('#include <tonemapping_fragment>', ''); s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vWpp;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvWpp=mvPosition.xyz;'); }; bm.defines = { USE_COLOR: '' }; bm.userData.shared = true; return bm;
}
/* lamba haleleri: tek nokta bulutu */
export function halo(L) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new F32(L.flatMap(q => [q.x, q.y, q.z]), 3)); g.setAttribute('color', new F32(L.flatMap(q => [q.hue.r, q.hue.g, q.hue.b]), 3)); g.setAttribute('sz', new F32(L.map(q => q.glow), 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, ...PARLA, uniforms: { h: { value: innerHeight } }, vertexShader: 'attribute vec3 color;attribute float sz;varying vec3 c;varying float f;uniform float h;void main(){c=color;vec4 m=modelViewMatrix*vec4(position,1.);f=exp(min(m.z,0.)*.012);m.xyz*=1.-.25/max(.3,length(m.xyz));gl_Position=projectionMatrix*m;gl_PointSize=min(sz*h*projectionMatrix[1][1]/max(.3,-m.z),h*.8);}', fragmentShader: 'varying vec3 c;varying float f;void main(){float d=length(gl_PointCoord-.5)*2.;float a=pow(max(0.,1.-d),3.)*.55+pow(max(0.,1.-d*3.5),2.)*1.6;gl_FragColor=vec4(c*a*f,1.);}' });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 4; return p;
}
/** Bitki türleri: ada bölümlerinin bitki örtüsü */
export function plantKinds(W) {
  const K = foliageKit(), add = (n, parts, o) => W.kind(n, () => ({ parts: parts.map(p => ({ geo: p.g ?? p[0], mat: p.m ?? p[1] })), keep: true, blob: false, ...o }));
  K.palms.forEach((p, i) => add('palm' + i, [[p.trunk, K.bark], [p.live, K.leaf], [p.dead, K.dry]], { far: 210, col: .42, hit: [{ geo: p.trunk }], blob: false }));
  K.trees.forEach((l, i) => add('agac' + i, l, { far: 130, col: .24, hit: [{ geo: l[0].g }] })); K.herbs.forEach((l, i) => add('bitki' + i, l, { far: 60, cast: false, col: false, solid: false })); K.shrubs.forEach((l, i) => add('cali' + i, l, { far: 80, cast: false, col: false, solid: false }));
  K.ferns.forEach((g, i) => add('egrelti' + i, [[g, K.fern]], { far: 55, cast: false, col: false, solid: false })); K.grassG.forEach((g, i) => add('ot' + i, [[g, K.grass]], { far: LOW ? 38 : 52, cast: false, col: false, solid: false }));
}
