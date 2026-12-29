/* Dokuları ekran kartında sıkıştırır: renkler ASTC 4×4 (4K yüzey renkleri 6×6), saydam yapraklar saydamlıklı ASTC 4×4, kabartmalar EAC RG11. Çözünürlük ve bütün küçültme katmanları aynı kalır, bellekteki yer dörtte bire iner.
   Yüklenen her görüntü ekran kartına geçince ana bellekten silinir. Desteklemeyen cihazda dokular olduğu gibi yüklenir. */
import * as THREE from 'three';

let R, gl, A, E, on = false, viaCPU = false, fb, out, pbo, lut, progs, vao; const SIDE = 1024, done = new WeakMap(), olur = {}; // olur: ek biçimler bu cihazda doğru çalışıyor mu
export const stat = { n: 0, bytes: 0, raw: 0, liste: new Set() }; // liste: ekran kartındaki dokular { ad, w, h, tur, b }

/* ---------- ASTC sayı tabloları: 192 basamaklı uç değerler (3'lü + 6 bit) ve beş 3'lünün 8 bitlik kodu ---------- */
function tables() {
  const d = new Uint8Array(256 * 12), un = []; for (let q = 0; q < 192; q++) { const m = q & 63, a = m & 1 ? 511 : 0, f = m >> 5, B = (m >> 1) << 4 | f; un[q] = a & 128 | ((q >> 6) * 5 + B ^ a) >> 2; }
  for (let v = 0; v < 256; v++) { let b = 0; for (let q = 1; q < 192; q++) if (Math.abs(un[q] - v) < Math.abs(un[b] - v)) b = q; d[v * 4] = b; d[v * 4 + 1] = un[b]; }
  for (let T = 255; T >= 0; T--) { const b = (i, n = 1) => T >> i & (1 << n) - 1; let C, t0, t1, t2, t3, t4; if (b(2, 3) == 7) { C = b(5, 3) << 2 | b(0, 2); t4 = t3 = 2; } else { C = b(0, 5); if (b(5, 2) == 3) { t4 = 2; t3 = b(7); } else { t4 = b(7); t3 = b(5, 2); } } const c = (i, n = 1) => C >> i & (1 << n) - 1;
    if (c(0, 2) == 3) { t2 = 2; t1 = c(4); t0 = c(3) << 1 | c(2) & ~c(3) & 1; } else if (c(2, 2) == 3) { t2 = 2; t1 = 2; t0 = c(0, 2); } else { t2 = c(4); t1 = c(2, 2); t0 = c(1) << 1 | c(0) & ~c(1) & 1; } d[(t0 + 3 * t1 + 9 * t2 + 27 * t3 + 81 * t4) * 4 + 2] = T; }
  for (let T = 127; T >= 0; T--) { const b = (i, n = 1) => T >> i & (1 << n) - 1; let q0, q1, q2, C; if (b(1, 2) == 3 && !b(5, 2)) { q2 = b(0) << 2 | (b(4) & ~b(0)) << 1 | b(3) & ~b(0); q1 = q0 = 4; } else { if (b(1, 2) == 3) { q2 = 4; C = b(3, 2) << 3 | (~b(5, 2) & 3) << 1 | b(0); } else { q2 = b(5, 2); C = b(0, 5); } if ((C & 7) == 5) { q1 = 4; q0 = C >> 3; } else { q1 = C >> 3; q0 = C & 7; } } d[(q0 + 5 * q1 + 25 * q2) * 4 + 3] = T; } // üç 5'linin 7 bitlik kodu
  for (const [y, n, c] of [[1, 80, 13], [2, 48, 22]]) { const u = []; for (let q = 0; q < n; q++) { const m = q & 15, a = m & 1 ? 511 : 0, B = (m >> 1) << 6 | (n == 80 ? m >> 2 : m >> 1); u[q] = a & 128 | ((q >> 4) * c + B ^ a) >> 2; } for (let v = 0; v < 256; v++) { let b = 0; for (let q = 1; q < n; q++) if (Math.abs(u[q] - v) < Math.abs(u[b] - v)) b = q; d[(y * 256 + v) * 4] = b; d[(y * 256 + v) * 4 + 1] = u[b]; } } // 80 ve 48 basamaklı uç değerler
  return d;
}
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp sampler2D;precision highp usampler2D;uniform sampler2D src;uniform int lod;uniform ivec2 size;out uvec4 o;
vec4 px(int i){ivec2 p=min(ivec2(gl_FragCoord.xy)*4+ivec2(i&3,i>>2),size-1);return texelFetch(src,p,lod);}
`;
const ASTC = HEAD + `uniform usampler2D lut;uniform bool srgb;
uint bq(float v){return uint(clamp(v+.5,0.,255.));}
uint hi,lo;void put(uint v,int at,int n){if(at<32){lo|=v<<at;if(at+n>32)hi|=v>>(32-at);}else hi|=v<<(at-32);}
void main(){vec3 c[16];vec3 m=vec3(0.);for(int i=0;i<16;i++){vec3 v=px(i).rgb;if(srgb)v=mix(v*12.92,1.055*pow(max(v,vec3(1e-6)),vec3(1./2.4))-.055,step(vec3(.0031308),v));c[i]=v*255.;m+=c[i];}m/=16.;
 vec3 a=vec3(0.),b=vec3(0.);for(int i=0;i<16;i++){vec3 d=c[i]-m;a+=d*d;b+=d*d.yzx;} // a: xx yy zz · b: xy yz zx
 vec3 d=a.x>=a.y&&a.x>=a.z?vec3(a.x,b.x,b.z):a.y>=a.z?vec3(b.x,a.y,b.y):vec3(b.z,b.y,a.z);if(dot(d,d)<1e-6)d=vec3(1.);
 for(int k=0;k<6;k++){d/=max(max(abs(d.x),abs(d.y)),abs(d.z));d=vec3(a.x*d.x+b.x*d.y+b.z*d.z,b.x*d.x+a.y*d.y+b.y*d.z,b.z*d.x+b.y*d.y+a.z*d.z);if(dot(d,d)<1e-9){d=vec3(1.);break;}}d=normalize(d);
 float t0=1e9,t1=-1e9;for(int i=0;i<16;i++){float t=dot(c[i]-m,d);t0=min(t0,t);t1=max(t1,t);}vec3 p=clamp(m+d*t0,0.,255.),q=clamp(m+d*t1,0.,255.);
 vec3 bp=p,bq_=q;float be=1e20;uint W[16];uvec3 cp,cq;
 for(int k=0;k<3;k++){uvec3 ip=uvec3(bq(p.x),bq(p.y),bq(p.z)),iq=uvec3(bq(q.x),bq(q.y),bq(q.z));uvec2 l0=texelFetch(lut,ivec2(ip.x,0),0).xy,l1=texelFetch(lut,ivec2(ip.y,0),0).xy,l2=texelFetch(lut,ivec2(ip.z,0),0).xy,h0=texelFetch(lut,ivec2(iq.x,0),0).xy,h1=texelFetch(lut,ivec2(iq.y,0),0).xy,h2=texelFetch(lut,ivec2(iq.z,0),0).xy;
  uvec3 up=uvec3(l0.y,l1.y,l2.y),uq=uvec3(h0.y,h1.y,h2.y),kp=uvec3(l0.x,l1.x,l2.x),kq=uvec3(h0.x,h1.x,h2.x);if(up.x+up.y+up.z>uq.x+uq.y+uq.z){uvec3 s=up;up=uq;uq=s;s=kp;kp=kq;kq=s;}
  vec3 P=vec3(up),D=vec3(uq)-P;float L=dot(D,D),e=0.,aa=0.,ab=0.,bb=0.;vec3 x0=vec3(0.),x1=vec3(0.);uint w[16];
  for(int i=0;i<16;i++){float t=L>0.?clamp(dot(c[i]-P,D)/L,0.,1.):0.;uint u=uint(t*15.+.5);w[i]=u;uint g=u<<2|u>>2;if(g>32u)g++;float f=float(g)/64.;vec3 r=c[i]-P-D*f;e+=dot(r,r);float z=1.-f;aa+=z*z;ab+=z*f;bb+=f*f;x0+=c[i]*z;x1+=c[i]*f;}
  if(e<be){be=e;W=w;cp=kp;cq=kq;}float det=aa*bb-ab*ab;if(det<1e-4)break;p=clamp((x0*bb-x1*ab)/det,0.,255.);q=clamp((x1*aa-x0*ab)/det,0.,255.);}
 lo=0x242u|8u<<13;hi=0u;uint v[6]=uint[6](cp.x,cq.x,cp.y,cq.y,cp.z,cq.z);uint T=texelFetch(lut,ivec2(int((v[0]>>6)+3u*(v[1]>>6)+9u*(v[2]>>6)+27u*(v[3]>>6)+81u*(v[4]>>6)),0),0).z;
 put(v[0]&63u|(T&3u)<<6,17,8);put(v[1]&63u|(T>>2&3u)<<6,25,8);put(v[2]&63u|(T>>4&1u)<<6,33,7);put(v[3]&63u|(T>>5&3u)<<6,40,8);put(v[4]&63u|(T>>7)<<6,48,7);put(v[5]&63u|(v[5]>>6)<<6,55,8);
 uint r[2]=uint[2](0u,0u);for(int i=0;i<16;i++){uint u=W[i];u=(u&1u)<<3|(u&2u)<<1|(u&4u)>>1|u>>3;r[i>>3]|=u<<(28-4*(i&7));}o=uvec4(lo,hi,r[1],r[0]);}`;
/* ortak: sRGB'ye çevirme, ana eksen, bit yazma */
const ORT = `uniform usampler2D lut;uniform bool srgb;vec3 oku(vec3 v){if(srgb)v=mix(v*12.92,1.055*pow(max(v,vec3(1e-6)),vec3(1./2.4))-.055,step(vec3(.0031308),v));return v*255.;}
vec3 eksen(vec3 a,vec3 b){vec3 d=a.x>=a.y&&a.x>=a.z?vec3(a.x,b.x,b.z):a.y>=a.z?vec3(b.x,a.y,b.y):vec3(b.z,b.y,a.z);if(dot(d,d)<1e-6)d=vec3(1.);for(int k=0;k<6;k++){d/=max(max(abs(d.x),abs(d.y)),abs(d.z));d=vec3(a.x*d.x+b.x*d.y+b.z*d.z,b.x*d.x+a.y*d.y+b.y*d.z,b.z*d.x+b.y*d.y+a.z*d.z);if(dot(d,d)<1e-9){d=vec3(1.);break;}}return normalize(d);}
uvec2 q1(float v,int y){return texelFetch(lut,ivec2(int(clamp(v+.5,0.,255.)),y),0).xy;}uint B0,B1,B2,B3;void put(uint v,int at,int n){int k=at>>5,s=at&31;uint a=v<<s,b=s+n>32?v>>(32-s):0u;if(k==0){B0|=a;B1|=b;}else if(k==1){B1|=a;B2|=b;}else if(k==2){B2|=a;B3|=b;}else B3|=a;}
const float Wk[4]=float[4](0.,21./64.,43./64.,1.);
`;
const ASTC6 = HEAD.replace(/vec4 px[\s\S]*/, 'vec4 px(int i){ivec2 p=min(ivec2(gl_FragCoord.xy)*6+ivec2(i%6,i/6),size-1);return texelFetch(src,p,lod);}\n') + ORT + `
void main(){vec3 c[36];vec3 m=vec3(0.);for(int i=0;i<36;i++){c[i]=oku(px(i).rgb);m+=c[i];}m/=36.;vec3 a=vec3(0.),b=vec3(0.);for(int i=0;i<36;i++){vec3 d=c[i]-m;a+=d*d;b+=d*d.yzx;}vec3 d=eksen(a,b);
 float t0=1e9,t1=-1e9;for(int i=0;i<36;i++){float t=dot(c[i]-m,d);t0=min(t0,t);t1=max(t1,t);}float da=(t1-t0)*.04;vec3 p=clamp(m+d*(t0+da),0.,255.),q=clamp(m+d*(t1-da),0.,255.);float be=1e20;uint W[36];uvec3 cp,cq;
 for(int k=0;k<4;k++){uvec2 l0=q1(p.x,1),l1=q1(p.y,1),l2=q1(p.z,1),h0=q1(q.x,1),h1=q1(q.y,1),h2=q1(q.z,1);uvec3 up=uvec3(l0.y,l1.y,l2.y),uq=uvec3(h0.y,h1.y,h2.y),kp=uvec3(l0.x,l1.x,l2.x),kq=uvec3(h0.x,h1.x,h2.x);if(up.x+up.y+up.z>uq.x+uq.y+uq.z){uvec3 s=up;up=uq;uq=s;s=kp;kp=kq;kq=s;}
  vec3 P=vec3(up),D=vec3(uq)-P;float L=dot(D,D),e=0.,aa=0.,ab=0.,bb=0.;vec3 x0=vec3(0.),x1=vec3(0.);uint w[36];
  for(int i=0;i<36;i++){float t=L>0.?clamp(dot(c[i]-P,D)/L,0.,1.):0.;uint u=uint(t*3.+.5);w[i]=u;float f=Wk[u];vec3 r=c[i]-P-D*f;e+=dot(r,r);float z=1.-f;aa+=z*z;ab+=z*f;bb+=f*f;x0+=c[i]*z;x1+=c[i]*f;}
  if(e<be){be=e;W=w;cp=kp;cq=kq;}float det=aa*bb-ab*ab;if(det<1e-3)break;p=clamp((x0*bb-x1*ab)/det,0.,255.);q=clamp((x1*aa-x0*ab)/det,0.,255.);}
 B0=0x108u|8u<<13;uint v[6]=uint[6](cp.x,cq.x,cp.y,cq.y,cp.z,cq.z);int at=17;for(int j=0;j<2;j++){uint x=v[j*3],y=v[j*3+1],z=v[j*3+2],Q=texelFetch(lut,ivec2(int((x>>4)+5u*(y>>4)+25u*(z>>4)),0),0).w;put(x&15u|(Q&7u)<<4,at,7);put(y&15u|(Q>>3&3u)<<4,at+7,6);put(z&15u|(Q>>5)<<4,at+13,6);at+=19;}
 for(int i=0;i<36;i++){uint u=W[i];put((u&1u)<<1|u>>1,126-2*i,2);}o=uvec4(B0,B1,B2,B3);}`;
/* saydamlık ayrı düzlemde: yaprak kenarı renkten bağımsız kalır. Saydamlığı değişmeyen bloklar ASTC (renk) ile yazılır */
const ASTCA = HEAD + ORT + `
void main(){vec3 c[16];float A[16],g[16];vec3 m=vec3(0.);float gt=0.,a0=1e9,a1=-1e9;for(int i=0;i<16;i++){vec4 v=px(i);c[i]=oku(v.rgb);A[i]=v.a*255.;a0=min(a0,A[i]);a1=max(a1,A[i]);g[i]=.06+v.a;m+=c[i]*g[i];gt+=g[i];}m/=gt;
 vec3 a=vec3(0.),b=vec3(0.);for(int i=0;i<16;i++){vec3 d=c[i]-m;a+=d*d*g[i];b+=d*d.yzx*g[i];}vec3 d=eksen(a,b);float t0=1e9,t1=-1e9;for(int i=0;i<16;i++){float t=dot(c[i]-m,d);t0=min(t0,t);t1=max(t1,t);}vec3 p=clamp(m+d*t0,0.,255.),q=clamp(m+d*t1,0.,255.);float be=1e20;uint W[16];uvec3 cp,cq;
 for(int k=0;k<4;k++){uvec2 l0=q1(p.x,2),l1=q1(p.y,2),l2=q1(p.z,2),h0=q1(q.x,2),h1=q1(q.y,2),h2=q1(q.z,2);uvec3 up=uvec3(l0.y,l1.y,l2.y),uq=uvec3(h0.y,h1.y,h2.y),kp=uvec3(l0.x,l1.x,l2.x),kq=uvec3(h0.x,h1.x,h2.x);if(up.x+up.y+up.z>uq.x+uq.y+uq.z){uvec3 s=up;up=uq;uq=s;s=kp;kp=kq;kq=s;}
  vec3 P=vec3(up),D=vec3(uq)-P;float L=dot(D,D),e=0.,aa=0.,ab=0.,bb=0.;vec3 x0=vec3(0.),x1=vec3(0.);uint w[16];
  for(int i=0;i<16;i++){float t=L>0.?clamp(dot(c[i]-P,D)/L,0.,1.):0.;uint u=uint(t*3.+.5);w[i]=u;float f=Wk[u];vec3 r=c[i]-P-D*f;e+=dot(r,r)*g[i];float z=1.-f;aa+=z*z*g[i];ab+=z*f*g[i];bb+=f*f*g[i];x0+=c[i]*z*g[i];x1+=c[i]*f*g[i];}
  if(e<be){be=e;W=w;cp=kp;cq=kq;}float det=aa*bb-ab*ab;if(det<1e-3)break;p=clamp((x0*bb-x1*ab)/det,0.,255.);q=clamp((x1*aa-x0*ab)/det,0.,255.);}
 uvec2 A0=q1(a0,2),A1=q1(a1,2);float u0=float(A0.y),ud=float(A1.y)-u0;B0=0x442u|12u<<13;uint v[8]=uint[8](cp.x,cq.x,cp.y,cq.y,cp.z,cq.z,A0.x,A1.x);
 uint T=texelFetch(lut,ivec2(int((v[0]>>4)+3u*(v[1]>>4)+9u*(v[2]>>4)+27u*(v[3]>>4)+81u*(v[4]>>4)),0),0).z,U=texelFetch(lut,ivec2(int((v[5]>>4)+3u*(v[6]>>4)+9u*(v[7]>>4)),0),0).z;
 put(v[0]&15u|(T&3u)<<4,17,6);put(v[1]&15u|(T>>2&3u)<<4,23,6);put(v[2]&15u|(T>>4&1u)<<4,29,5);put(v[3]&15u|(T>>5&3u)<<4,34,6);put(v[4]&15u|(T>>7)<<4,40,5);put(v[5]&15u|(U&3u)<<4,45,6);put(v[6]&15u|(U>>2&3u)<<4,51,6);put(v[7]&15u|(U>>4&1u)<<4,57,5);put(3u,62,2);
 for(int i=0;i<16;i++){uint u=W[i],w=ud>0.?uint(clamp((A[i]-u0)/ud,0.,1.)*3.+.5):0u;put((u&1u)<<1|u>>1,126-4*i,2);put((w&1u)<<1|w>>1,124-4*i,2);}o=uvec4(B0,B1,B2,B3);}`;
const EAC = HEAD + `uniform bool unit;const ivec4 M[16]=ivec4[16](ivec4(2,5,8,14),ivec4(2,6,9,12),ivec4(1,4,7,12),ivec4(1,3,5,12),ivec4(2,5,7,11),ivec4(2,6,8,10),ivec4(3,6,7,10),ivec4(2,4,7,10),ivec4(1,5,7,9),ivec4(1,4,7,9),ivec4(1,3,7,9),ivec4(1,4,6,9),ivec4(2,3,6,9),ivec4(0,1,2,9),ivec4(3,5,7,8),ivec4(2,4,6,8));
uint sw(uint v){return v<<24|(v&0xff00u)<<8|v>>8&0xff00u|v>>24;}
uvec2 enc(float c[16]){float a=1e9,b=-1e9;for(int i=0;i<16;i++){a=min(a,c[i]);b=max(b,c[i]);}float be=1e20;uvec2 r=uvec2(0u);
 for(int t=0;t<16;t++){vec4 m=vec4(M[t]);float R=2.*m.w+1.,k0=(b-a)/(R*8.);for(int s=0;s<2;s++){float k=clamp(floor(k0)+float(s),1.,15.),B=clamp(floor(((a+b)*.5+k*4.-4.)/8.+.5),0.,255.),z=B*8.+4.,h=k*8.,e=0.;vec4 g=m+.5;vec3 q=(g.xyz+g.yzw)*.5;
  for(int i=0;i<16;i++){float d=(c[i]-z)/h+.5,x=abs(d);float n=x<q.x?g.x:x<q.y?g.y:x<q.z?g.z:g.w,f=clamp(z+((d<0.?-n:n)-.5)*h,0.,2047.)-c[i];e+=f*f;if(e>=be)break;}
  if(e<be){be=e;uint H=uint(B)<<24|uint(k)<<20|uint(t)<<16,L=0u;for(int i=0;i<16;i++){float d=(c[(i&3)*4+(i>>2)]-z)/h+.5,x=abs(d);uint j=(x<q.x?0u:x<q.y?1u:x<q.z?2u:3u)|(d<0.?0u:4u);int at=45-3*i;if(at>=32)H|=j<<(at-32);else{L|=j<<at;if(at>29)H|=j>>(32-at);}}r=uvec2(H,L);}}}return uvec2(sw(r.x),sw(r.y));}
void main(){float x[16],y[16];for(int i=0;i<16;i++){vec3 n=px(i).xyz*2.-1.;if(unit)n=normalize(n+vec3(0.,0.,1e-6));x[i]=(n.x*.5+.5)*2047.;y[i]=(n.y*.5+.5)*2047.;}o=uvec4(enc(x),enc(y));}`;

function program(fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\nvoid main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0.,1.);}'], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error('doku: ' + gl.getProgramInfoLog(p) + gl.getAttachedShaders(p).map(s => gl.getShaderInfoLog(s))); const u = {}; for (const n of ['src', 'lod', 'size', 'lut', 'srgb', 'unit']) u[n] = gl.getUniformLocation(p, n); return { p, u };
}
const filters = (mag, min) => { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, mag); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, min); };
/** src dokusundaki bütün katmanları sıkıştırılmış yeni dokuya yazar */
function encode(src, w, h, levels, kind, srgb) {
  const normal = kind == 'kabartma' || kind == 'duz', K = kind == 'genis' ? 6 : 4, fmt = normal ? E.COMPRESSED_RG11_EAC : (srgb ? 0x93D0 : 0x93B0) + (K == 6 ? 4 : 0), { p, u } = progs[normal ? 1 : kind == 'genis' ? 2 : kind == 'saydam' ? 3 : 0], dst = gl.createTexture();
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, dst); gl.texStorage2D(gl.TEXTURE_2D, levels, fmt, w, h); gl.useProgram(p); gl.bindVertexArray(vao); gl.uniform1i(u.src, 0); if (u.lut) gl.uniform1i(u.lut, 1); if (u.srgb) gl.uniform1i(u.srgb, +srgb); if (u.unit) gl.uniform1i(u.unit, +(kind == 'kabartma')); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, lut); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); gl.disable(gl.SCISSOR_TEST); gl.disable(gl.CULL_FACE); gl.disable(gl.STENCIL_TEST); gl.colorMask(true, true, true, true); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); let n = 0;
  for (let l = 0; l < levels; l++) {
    const W = Math.max(1, w >> l), H = Math.max(1, h >> l), a = Math.ceil(W / K), b = Math.ceil(H / K), S = a * b * 16; n += S; gl.viewport(0, 0, a, b); gl.uniform1i(u.lod, l); gl.uniform2i(u.size, W, H); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.activeTexture(gl.TEXTURE2);
    if (viaCPU) { const d = new Uint32Array(a * b * 4); gl.readPixels(0, 0, a, b, gl.RGBA_INTEGER, gl.UNSIGNED_INT, d); gl.compressedTexSubImage2D(gl.TEXTURE_2D, l, 0, 0, W, H, fmt, new Uint8Array(d.buffer)); }
    else { gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.readPixels(0, 0, a, b, gl.RGBA_INTEGER, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, pbo); gl.compressedTexSubImage2D(gl.TEXTURE_2D, l, 0, 0, W, H, fmt, S, 0); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); }
    gl.activeTexture(gl.TEXTURE0);
  }
  stat.bytes += n; dst.b = n; return dst;
}
/** cihaz gerçekten doğru sıkıştırıp doğru okuyor mu: bilinen bir deseni dolaştırıp karşılaştırır */
function check() {
  const N = 32, d = new Uint8Array(N * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) d.set([40 + x * 3 + y * 2, 220 - x * 3 - y * 2, 40 + x + y, 255], (y * N + x) * 4);
  const rb = gl.createTexture(), f2 = gl.createFramebuffer(), show = program('#version 300 es\nprecision highp float;uniform sampler2D src;out vec4 o;void main(){o=texelFetch(src,ivec2(gl_FragCoord.xy),0);}'); let ok = true;
  for (const kind of E ? ['renk', 'duz', 'genis', 'saydam'] : ['renk', 'genis', 'saydam']) { const ek = kind == 'genis' || kind == 'saydam'; if (kind == 'saydam') for (let i = 0; i < N * N; i++) d[i * 4 + 3] = i % N * 8;
    const s = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, s); gl.texStorage2D(gl.TEXTURE_2D, 6, gl.RGBA8, N, N); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, N, N, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.generateMipmap(gl.TEXTURE_2D); const t = encode(s, N, N, 6, kind, false);
    gl.bindTexture(gl.TEXTURE_2D, rb); if (kind == 'renk') gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, N, N); gl.bindFramebuffer(gl.FRAMEBUFFER, f2); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, rb, 0); gl.bindTexture(gl.TEXTURE_2D, t); filters(gl.LINEAR, gl.LINEAR_MIPMAP_LINEAR); gl.useProgram(show.p); gl.uniform1i(show.u.src, 0); gl.viewport(0, 0, N, N); gl.drawArrays(gl.TRIANGLES, 0, 3);
    const r = new Uint8Array(N * N * 4); gl.readPixels(0, 0, N, N, gl.RGBA, gl.UNSIGNED_BYTE, r); for (let i = 0; i < r.length; i += 4) for (let c = 0; c < (kind == 'saydam' ? 4 : kind == 'duz' ? 2 : 3); c++) if (Math.abs(r[i + c] - d[i + c]) > (ek ? 14 : 6)) if (ek) olur[kind] = false; else ok = false; gl.deleteTexture(s); gl.deleteTexture(t);
  }
  gl.deleteTexture(rb); gl.deleteFramebuffer(f2); gl.deleteProgram(show.p); return ok && !gl.getError();
}
export function initTextures(renderer) {
  R = renderer; gl = R.getContext(); A = gl.getExtension('WEBGL_compressed_texture_astc'); E = gl.getExtension('WEBGL_compressed_texture_etc'); renderer.domElement.addEventListener('webglcontextrestored', () => location.reload()); // görüntüler ana bellekte tutulmuyor
  if (!A) return; while (gl.getError()); try {
    vao = gl.createVertexArray(); progs = [ASTC, EAC, ASTC6, ASTCA].map(program); olur.genis = olur.saydam = true; gl.activeTexture(gl.TEXTURE0); lut = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, lut); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8UI, 256, 3); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 256, 3, gl.RGBA_INTEGER, gl.UNSIGNED_BYTE, tables()); filters(gl.NEAREST, gl.NEAREST);
    out = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, out); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32UI, SIDE, SIDE); filters(gl.NEAREST, gl.NEAREST); fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, out, 0); pbo = gl.createBuffer(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, pbo); gl.bufferData(gl.PIXEL_PACK_BUFFER, SIDE * SIDE * 16, gl.STREAM_COPY); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
    on = check(); if (!on) { viaCPU = true; while (gl.getError()); on = check(); }
  } catch (e) { on = false; console.warn(e); } stat.on = on; stat.olur = olur; stat.kab = !!E; stat.cpu = viaCPU; stat.bytes = 0; R.resetState();
}
/** resim ve bitmap ekran kartında aynı pikselleri veriyor mu (havuz.js) */
export function same(im, bmp) {
  while (gl.getError()); // başka bir işten kalmış hata sonucu bozmasın
  const w = im.width, h = im.height, f = gl.createFramebuffer(), px = [im, bmp].map(s => {
    const t = gl.createTexture(), d = new Uint8Array(w * h * 4); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, s == im); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, s); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.deleteTexture(t); return d; });
  gl.deleteFramebuffer(f); R.resetState(); let worst = 0; for (let i = 0; i < px[0].length; i++) worst = Math.max(worst, Math.abs(px[0][i] - px[1][i])); stat.fark = worst; return worst <= 1 && !gl.getError() && bmp.width == w && bmp.height == h;
}
const WRAP = { [THREE.RepeatWrapping]: 10497, [THREE.ClampToEdgeWrapping]: 33071, [THREE.MirroredRepeatWrapping]: 33648 };
/** görüntünün ana bellekteki yerini bırakır (boyutu kalır) */
function free(t) { const i = t.image, w = i.width, h = i.height; if (i instanceof HTMLCanvasElement) i.width = i.height = 0; else i.close?.(); t.source.data = { width: w, height: h }; }
/** Dokuyu ekran kartına yükler. kind: 'renk' | 'kabartma' (z yeniden kurulur, küçük katmanlar birim boya getirilir) | 'duz' (kabartma, ham x ve y) | 'ham' (sıkıştırma) */
export function send(t, kind = 'renk') {
  const im = t.image; if (!R || !im?.width || done.has(t.source)) { if (R && done.has(t.source)) adopt(t, done.get(t.source)); return t; } const w = im.width, h = im.height, levels = t.generateMipmaps ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1; let use = on && kind != 'ham' && (E || kind == 'renk' || kind == 'genis') && levels > 1 && w >= 64 && h >= 64 && w <= SIDE * 4 && h <= SIDE * 4, alpha = false; if (kind == 'genis' && !olur.genis) kind = 'renk';
  if (use) {
    const srgb = t.colorSpace == THREE.SRGBColorSpace, src = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, src); gl.texStorage2D(gl.TEXTURE_2D, levels, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, w, h); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, t.flipY); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D); filters(gl.NEAREST, gl.NEAREST_MIPMAP_NEAREST);
    if (kind == 'renk') { const f = gl.createFramebuffer(), l = Math.max(0, levels - 7), W = Math.max(1, w >> l), H = Math.max(1, h >> l), d = new Uint8Array(W * H * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, src, l); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, d); gl.deleteFramebuffer(f); for (let i = 3; i < d.length; i += 4) if (d[i] < 255) { if (olur.saydam) kind = 'saydam'; else alpha = true; break; } } // saydam yaprak ve ot: saydamlıklı biçim yoksa olduğu gibi kalır
    {
      const g = alpha ? src : encode(src, w, h, levels, kind, srgb); if (!alpha) gl.deleteTexture(src); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g); filters(gl.LINEAR, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, WRAP[t.wrapS]); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, WRAP[t.wrapT]);
      const X = gl.getExtension('EXT_texture_filter_anisotropic'); if (X && t.anisotropy > 1) gl.texParameterf(gl.TEXTURE_2D, X.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(t.anisotropy, R.capabilities.getMaxAnisotropy())); alpha ? stat.raw++ : stat.n++; const s = { g, n: 0 }; free(t); done.set(t.source, s); stat.liste.add(s.k = { ad: im.ad ?? '', w, h, tur: alpha ? 'ham' : kind, b: alpha ? Math.round(w * h * 16 / 3) : g.b }); adopt(t, s);
    }
    R.resetState();
  }
  if (!use) { R.initTexture(t); free(t); stat.raw++; const k = { ad: im.ad ?? '', w, h, tur: 'ham', b: Math.round(w * h * 4 * (levels > 1 ? 4 / 3 : 1)) }; stat.liste.add(k); t.addEventListener('dispose', () => stat.liste.delete(k)); } return t;
}
function adopt(t, s) {
  const p = R.properties.get(t); if (p.__webglTexture == s.g) return; s.n++; p.__webglTexture = s.g; p.__webglInit = true; p.__version = t.version; R.info.memory.textures++;
  const drop = () => { t.removeEventListener('dispose', drop); if (--s.n == 0) { gl.deleteTexture(s.g); stat.liste.delete(s.k); } R.properties.remove(t); R.info.memory.textures--; }; t.addEventListener('dispose', drop);
}
/* EAC yalnızca x ve y taşır; üçüncü bileşen birim boydan bulunur (sıkıştırılmamış kabartmada mavi hiç sıfır olmaz) */
const CH = THREE.ShaderChunk; CH.normalmap_pars_fragment = 'vec3 nmXYZ(vec4 t){vec3 n=t.xyz*2.-1.;if(t.z==0.)n.z=sqrt(max(0.,1.-dot(n.xy,n.xy)));return n;}\n' + CH.normalmap_pars_fragment;
CH.normal_fragment_maps = CH.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = nmXYZ( texture2D( normalMap, vNormalMapUv ) );');
