/* Görüntü işleme: ortam gölgesi (GTAO), güneş huzmeleri, hacimsel ışık, parlama, hareket bulanıklığı, ton eşleme ve renk düzeni */
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { SIS } from './yansima.js';

const VERT = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
/* Tek bir bozuk piksel (sonsuz ya da tanımsız) parlama bulanıklığıyla bütün ekrana yayılıp görüntüyü karartır.
   Denetim bit düzeyinde: ekran kartı derleyicisi karşılaştırmayı atabilir, bunu atamaz */
const SAFE = `
vec3 safe(vec3 c){uvec3 b=floatBitsToUint(c)&0x7f800000u;return vec3(b.x==0x7f800000u?1.:clamp(c.x,0.,64.),b.y==0x7f800000u?1.:clamp(c.y,0.,64.),b.z==0x7f800000u?1.:clamp(c.z,0.,64.));}
`;
THREE.ShaderChunk.opaque_fragment = THREE.ShaderChunk.opaque_fragment.replace('gl_FragColor = vec4( outgoingLight, diffuseColor.a );', '{ uvec3 bz = floatBitsToUint( outgoingLight ) & 0x7f800000u; if ( bz.x == 0x7f800000u || bz.y == 0x7f800000u || bz.z == 0x7f800000u ) outgoingLight = diffuseColor.rgb * .2; }\ngl_FragColor = vec4( clamp( outgoingLight, 0., 64. ), diffuseColor.a );');
const quadMat = (uniforms, fragmentShader) => new THREE.ShaderMaterial({ uniforms, vertexShader: VERT, fragmentShader, depthTest: false, depthWrite: false, toneMapped: false });
/* derinlikten görüş uzayı konumu; proj: (tan*en/boy, tan, yakın, uzak) */
const DEPTH = `uniform sampler2D tDepth;uniform vec4 proj;varying vec2 u;
float zAt(vec2 q){float d=texture2D(tDepth,q).x;return proj.z*proj.w/(proj.w-d*(proj.w-proj.z));}
vec3 pAt(vec2 q){float z=zAt(q);return vec3((q*2.-1.)*proj.xy*z,-z);}`;

/** @param low telefon: yalnız parlama ve renk düzeni */
export function createPost(renderer, scene, camera, low) {
  const half = { type: THREE.HalfFloatType, depthBuffer: false }, byte = { depthBuffer: false };
  const hdr = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: low ? 2 : 4 });
  if (!low) { hdr.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); hdr.depthTexture.minFilter = hdr.depthTexture.magFilter = THREE.NearestFilter; }
  const mixed = low ? null : new THREE.WebGLRenderTarget(4, 4, half), aoA = new THREE.WebGLRenderTarget(4, 4, byte), aoB = new THREE.WebGLRenderTarget(4, 4, byte), ray = new THREE.WebGLRenderTarget(4, 4, byte), volA = low ? null : new THREE.WebGLRenderTarget(4, 4, half), volB = low ? null : new THREE.WebGLRenderTarget(4, 4, half);
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .3, .45, 1.7), proj = { value: new THREE.Vector4() }, tDepth = { value: hdr.depthTexture ?? null };
  { const m = bloom.materialHighPassFilter; m.fragmentShader = SAFE + m.fragmentShader.replace('vec4 texel = texture2D( tDiffuse, vUv );', 'vec4 texel = vec4( safe( texture2D( tDiffuse, vUv ).rgb ), 1. );'); m.needsUpdate = true; }
  const quad = new FullScreenQuad(), S = { ao: !low, rays: !low, vol: !low, bulanik: !low, bloom: true };

  const aoMat = quadMat({ tDepth, proj, px: { value: new THREE.Vector2() } }, `${DEPTH}uniform vec2 px;
  void main(){float z=zAt(u);if(z>120.){gl_FragColor=vec4(1.);return;}
   vec3 P=pAt(u),a=pAt(u+vec2(px.x,0.))-P,b=P-pAt(u-vec2(px.x,0.)),c=pAt(u+vec2(0.,px.y))-P,d=P-pAt(u-vec2(0.,px.y));
   vec3 N=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d)),V=normalize(-P);
   float rad=min(.85,z*.42),sr=clamp(rad/(z*proj.y*2.),0.,.22); // dünya yarıçapı -> ekran
   float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),n2=fract(n*7.13+.37),occ=0.;
   for(int s=0;s<3;s++){float ph=(float(s)+n)*1.0471976;vec2 w=vec2(cos(ph),sin(ph));
    vec3 D=vec3(w,0.),O=D-dot(D,V)*V,X=normalize(cross(D,V)),pN=N-X*dot(N,X);float ln=length(pN)+1e-5,cs=clamp(dot(pN,V)/ln,-1.,1.),g=sign(dot(O,pN))*acos(cs);
    vec2 h=vec2(-1.);
    for(int k=0;k<4;k++){float t=(float(k)+n2)/4.;t=t*t*sr+px.y*1.2;vec2 o=w*t*vec2(proj.y/proj.x,1.);
     vec3 q=pAt(u+o)-P;float l=length(q);h.x=max(h.x,mix(dot(q/l,V),-1.,smoothstep(rad*.35,rad,l)));
     q=pAt(u-o)-P;l=length(q);h.y=max(h.y,mix(dot(q/l,V),-1.,smoothstep(rad*.35,rad,l)));}
    float hx=g+min(acos(h.x)-g,1.5708),hy=g+max(-acos(h.y)-g,-1.5708),sg=sin(g);
    occ+=ln*.25*((-cos(2.*hx-g)+cs+2.*hx*sg)+(-cos(2.*hy-g)+cs+2.*hy*sg));}
   float ao=clamp(occ/3.,0.,1.);gl_FragColor=vec4(mix(ao,1.,smoothstep(60.,120.,z)),0.,0.,1.);}`);
  const blurMat = quadMat({ tDepth, proj, tAO: { value: null }, dir: { value: new THREE.Vector2() } }, `${DEPTH}uniform sampler2D tAO;uniform vec2 dir;
  void main(){float z=zAt(u),w=0.;vec4 s=vec4(0.);for(int i=-3;i<=3;i++){vec2 q=u+dir*float(i);float k=exp(-float(i*i)*.12)*max(0.,1.-abs(zAt(q)-z)/(z*.03+.03));s+=texture2D(tAO,q)*k;w+=k;}gl_FragColor=w>0.?s/w:texture2D(tAO,u);}`);
  /* güneşten dışa doğru, gökyüzünün göründüğü yerlerden gelen ışık */
  const rayMat = quadMat({ tDepth, proj, sun: { value: new THREE.Vector3() }, asp: { value: 1 } }, `${DEPTH}uniform vec3 sun;uniform float asp;
  void main(){vec2 d=sun.xy-u;float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.,l=length(d*vec2(asp,1.));d*=min(1.,.75/max(l,1e-3))/24.;vec2 q=u+d*n;float w=0.,k=1.;
   for(int i=0;i<24;i++){s+=k*step(.99999,texture2D(tDepth,clamp(q,0.,1.)).x);w+=k;k*=.965;q+=d;}
   gl_FragColor=vec4(s/w*exp(-l*2.1)*sun.z);}`);
  /* Hacimsel ışık: bakış ışını boyunca güneşin gölge haritası örneklenir; ışık yalnızca tozlu, sisli havanın güneş gören yerinde parlar, duvarın ve ağacın arkasında huzmeler ayrılır.
     Lambaların çevresindeki ışıltı kapalı biçimde hesaplanır: nokta ışığın ışın boyunca toplamı. Havanın yoğunluğu yavaşça sürüklenen üç boyutlu gürültüdür */
  const LN = 6, volU = { tDepth, proj, sh: { value: null }, sm: { value: new THREE.Matrix4() }, cw: { value: new THREE.Matrix4() }, sv: { value: new THREE.Vector3() }, gun: { value: 0 }, yog: { value: 1 }, time: { value: 0 }, lp: { value: Array.from({ length: LN }, () => new THREE.Vector4(0, 0, 0, 0)) }, lc: { value: Array.from({ length: LN }, () => new THREE.Vector3()) } };
  const volMat = quadMat(volU, `precision highp sampler2DShadow;${DEPTH}uniform sampler2DShadow sh;uniform highp mat4 sm,cw;uniform vec3 sv;uniform float gun,yog,time;uniform vec4 lp[${LN}];uniform vec3 lc[${LN}];
  float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float n3(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1.,0.,0.)),f.x),mix(h3(i+vec3(0.,1.,0.)),h3(i+vec3(1.,1.,0.)),f.x),f.y),mix(mix(h3(i+vec3(0.,0.,1.)),h3(i+vec3(1.,0.,1.)),f.x),mix(h3(i+vec3(0.,1.,1.)),h3(i+1.),f.x),f.y),f.z);}
  void main(){float z=zAt(u);vec3 V=vec3((u*2.-1.)*proj.xy,-1.);float L=length(V);V/=L;float D=z*L;vec4 o=vec4(0.);
   if(gun>0.){float T=min(D,34.),dt=T/18.,n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=0.;vec3 a=(cw*vec4(0.,0.,0.,1.)).xyz,d=(cw*vec4(V,0.)).xyz;
    for(int i=0;i<18;i++){float t=(float(i)+n)*dt;vec3 p=a+d*t;vec4 q=sm*vec4(p,1.);q.xyz/=q.w;float l=q.x<0.||q.x>1.||q.y<0.||q.y>1.||q.z>1.?1.:textureLod(sh,vec3(q.xy,q.z-.0012),0.);
     if(l>0.)s+=l*(.45+1.1*n3(p*.42+vec3(time*.16,-time*.05,time*.09)))*exp(-t*.05)*smoothstep(34.,24.,t);}
    float c=dot(V,sv);o.a=s*dt*gun*yog*(.035+.17*.91/pow(max(1.09-.6*c,.01),1.5));} // ileri saçılma: güneşe bakınca belirginleşir
   for(int i=0;i<${LN};i++){float r=lp[i].w;if(r<=0.)continue;float b=dot(lp[i].xyz,V),h=sqrt(max(dot(lp[i].xyz,lp[i].xyz)-b*b,0.)+.09);if(h>r)continue;float k=1.-h/r;o.rgb+=lc[i]*(k*k*(atan((D-b)/h)+atan(b/h))/h);}
   o.rgb*=yog;gl_FragColor=o;}`);
  const mixMat = quadMat({ tDiffuse: { value: hdr.texture }, tAO: { value: aoA.texture }, tRay: { value: ray.texture }, tVol: { value: volA?.texture ?? null }, volC: { value: new THREE.Color() }, volK: { value: 0 }, vpx: { value: new THREE.Vector2() }, tDepth, proj, rayC: { value: new THREE.Color() }, aoK: { value: 1 } }, `${SAFE}${DEPTH}uniform sampler2D tDiffuse,tAO,tRay,tVol;uniform vec3 rayC,volC;uniform float aoK,volK;uniform vec2 vpx;
  vec4 vol(){vec2 p=u/vpx-.5,b=floor(p),f=p-b;float z=zAt(u),w=0.;vec4 s=vec4(0.);for(int j=0;j<2;j++)for(int i=0;i<2;i++){vec2 o=vec2(float(i),float(j)),q=(b+o+.5)*vpx,g=mix(1.-f,f,o);float k=(g.x*g.y+.002)/(1.+abs(zAt(q)-z)/(z*.02+.02));s+=texture2D(tVol,q)*k;w+=k;}return s/w;} // dörtte bir çözünürlükten derinliğe bakarak büyütme
  void main(){vec3 c=safe(texture2D(tDiffuse,u).rgb);float a=texture2D(tAO,u).r,l=dot(c,vec3(.2126,.7152,.0722));
   a=mix(1.,a,aoK*(1.-.55*smoothstep(.35,1.6,l))); // doğrudan güneş alan yer daha az koyulur
   vec3 al=clamp(c*.8,0.,.8),m=max(vec3(a),((a*(2.0404*al-.3324)+(-4.7951*al+.6417))*a+(2.7552*al+.6903))*a); // sekme rengi
   c=c*m+rayC*texture2D(tRay,u).r;if(volK>0.){vec4 v=vol();c+=v.rgb+volC*v.a;}gl_FragColor=vec4(c,1.);}`);
  const grade = quadMat({ tDiffuse: { value: null }, exposure: { value: 1 }, look: { value: 1.2 }, lift: { value: new THREE.Vector3() }, gain: { value: new THREE.Vector3(1, 1, 1) }, sat: { value: 1.1 }, con: { value: 1.05 }, vig: { value: .32 }, hurt: { value: 0 }, hit: { value: 0 }, time: { value: 0 }, asp: { value: 1 }, px: { value: new THREE.Vector2() }, tDepth, proj, mbM: { value: new THREE.Matrix4() }, mbK: { value: 0 }, sharp: { value: low ? .18 : .3 } },
    `${SAFE}${low ? 'varying vec2 u;' : DEPTH + 'uniform highp mat4 mbM;uniform float mbK;'}uniform sampler2D tDiffuse;uniform float exposure,look,sat,con,vig,hurt,hit,time,asp,sharp;uniform vec2 px;uniform vec3 lift,gain;
  /* AgX: Blender'ın görüntü dönüşümü; parlak renkler yanmak yerine film gibi solar (three.js uyarlaması) */
  vec3 agx(vec3 c){c=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956)*c*exposure;
   c=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859)*c;
   c=clamp((log2(max(c,1e-10))+12.47393)/16.5,0.,1.);vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
   c=pow(max(c,0.),vec3(look));float l=dot(c,vec3(.2126,.7152,.0722));c=l+1.22*(c-l);
   c=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405)*c;
   c=pow(max(c,0.),vec3(2.2));return clamp(mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187)*c,0.,1.);}
  float L(vec2 q){float l=dot(safe(texture2D(tDiffuse,q).rgb),vec3(.2126,.7152,.0722));return l/(1.+l);}
  void main(){vec2 q=(u-.5)*vec2(mix(1.,asp,.35),1.);float r=dot(q,q);
   vec3 c;vec2 k=(u-.5)*r*(.005+hit*.03);vec3 m=texture2D(tDiffuse,u).rgb;c.r=texture2D(tDiffuse,u-k).r;c.g=m.g;c.b=texture2D(tDiffuse,u+k).b; // kenarlarda çok hafif renk kayması
   c=safe(c);float l0=dot(safe(m),vec3(.2126,.7152,.0722));l0/=1.+l0;float df=l0-(L(u+vec2(px.x,0.))+L(u-vec2(px.x,0.))+L(u+vec2(0.,px.y))+L(u-vec2(0.,px.y)))*.25;c*=1.+clamp(df/(l0+.05),-.45,.45)*sharp*2.; // keskinleştirme
   ${low ? '' : `/* hareket bulanıklığı: pikselin bir önceki karedeki yeri derinlikten bulunur, pozlama süresi boyunca örneklenir. Eldeki silah (z<.9) net kalır */
   if(mbK>0.){float z=zAt(u);if(z>.9){vec4 e=mbM*vec4(pAt(u),1.);vec2 v=(u-(e.xy/e.w*.5+.5))*mbK;float ln=length(v*vec2(asp,1.)),pk=ln/px.y;if(pk>.75){v*=min(1.,.03/ln);float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5,w=1.;vec3 s=c;
    for(int i=0;i<8;i++){vec2 q=clamp(u+v*((float(i)+n+.5)/8.-.5),px,1.-px);if(zAt(q)>.9){s+=safe(texture2D(tDiffuse,q).rgb);w+=1.;}}c=mix(c,s/w,smoothstep(.75,2.,pk));}}}`}
   c=agx(c*gain);c+=lift*(1.-c)*(1.-c);
   float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sat*(1.-hurt*.55));c=(c-.42)*con+.42;c=max(c,0.);
   c*=1.-vig*smoothstep(.12,.75,r*1.6);
   c=pow(clamp(c,0.,1.),vec3(1./2.2));
   c+=(fract(sin(dot(gl_FragCoord.xy+fract(time)*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.016;
   gl_FragColor=vec4(c,1.);}`);

  const gl = renderer.getContext(), COL = [gl.COLOR_ATTACHMENT0], run = (mat, target) => { quad.material = mat; renderer.setRenderTarget(target); if (target) gl.invalidateFramebuffer(gl.FRAMEBUFFER, COL); /* tamamı yeniden çizilecek: eski içerik karo belleğine okunmasın */ quad.render(renderer); }, sv = new THREE.Vector3(), fwd = new THREE.Vector3(), onceki = new THREE.Matrix4(), yer = new THREE.Vector3(), yon = new THREE.Vector3(), O = new THREE.Vector3(); let basladi = false;
  return {
    S, bloom, grade: grade.uniforms, rayC: mixMat.uniforms.rayC.value, volC: mixMat.uniforms.volC.value, vol: volU, derin: tDepth, proj,
    /** sahneden sonra derinliğe bakılarak çizilen duman ve kıvılcım (THREE.Points) */ sis: null,
    resize(w, h, scale) {
      const W = Math.max(2, w * scale | 0), H = Math.max(2, h * scale | 0), W2 = W >> 1, H2 = H >> 1; hdr.setSize(W, H); mixed?.setSize(W, H); aoA.setSize(W2, H2); aoB.setSize(W2, H2); ray.setSize(W >> 2, H >> 2); volA?.setSize(W >> 2, H >> 2); volB?.setSize(W >> 2, H >> 2); mixMat.uniforms.vpx.value.set(1 / (W >> 2), 1 / (H >> 2)); this.yansi?.(W, H); bloom.setSize(W2, H2);
      grade.uniforms.asp.value = rayMat.uniforms.asp.value = w / h; grade.uniforms.px.value.set(1 / W, 1 / H); aoMat.uniforms.px.value.set(1 / W2, 1 / H2);
    },
    /** @param sunDir güneşin yönü  @param dt son karenin süresi (sn) */
    render(sunDir, dt = 1 / 60) {
      renderer.setRenderTarget(hdr); renderer.clear(); renderer.render(scene, camera); let out = hdr; const old = renderer.autoClear; renderer.autoClear = false;
      if (mixed) {
        const t = Math.tan(camera.fov * Math.PI / 360) / camera.zoom; proj.value.set(t * camera.aspect, t, camera.near, camera.far); out = mixed;
        if (S.ao) { run(aoMat, aoA); const d = blurMat.uniforms; d.tAO.value = aoA.texture; d.dir.value.set(1 / aoA.width, 0); run(blurMat, aoB); d.tAO.value = aoB.texture; d.dir.value.set(0, 1 / aoA.height); run(blurMat, aoA); }
        const facing = camera.getWorldDirection(fwd).dot(sunDir), on = S.rays && facing > .15; mixMat.uniforms.aoK.value = S.ao ? 1 : 0;
        if (on) { sv.copy(sunDir).multiplyScalar(500).add(camera.position).project(camera); rayMat.uniforms.sun.value.set(sv.x * .5 + .5, sv.y * .5 + .5, THREE.MathUtils.smoothstep(facing, .15, .6)); run(rayMat, ray); }
        else { renderer.setRenderTarget(ray); renderer.setClearColor(0, 0); renderer.clear(); }
        const vol = S.vol && (volU.gun.value > 0 || volU.lp.value.some(q => q.w > 0)); mixMat.uniforms.volK.value = vol ? 1 : 0;
        if (vol) { volU.cw.value.copy(camera.matrixWorld); volU.sv.value.copy(sunDir).transformDirection(camera.matrixWorldInverse); run(volMat, volA); const d = blurMat.uniforms; d.tAO.value = volA.texture; d.dir.value.set(1 / volA.width, 0); run(blurMat, volB); d.tAO.value = volB.texture; d.dir.value.set(0, 1 / volA.height); run(blurMat, volA); }
        run(mixMat, mixed); if (this.sis) { const m = camera.layers.mask; camera.layers.set(SIS); renderer.setRenderTarget(mixed); try { renderer.render(this.sis, camera); } finally { camera.layers.mask = m; } }
        /* hareket bulanıklığı: son iki karenin kamera farkı. Işınlanma ve bölüm değişimi bulanıklaşmaz */
        const e = camera.matrixWorld.elements, M = grade.uniforms.mbM.value; O.set(e[12], e[13], e[14]); fwd.set(e[8], e[9], e[10]); const sakin = basladi && O.distanceTo(yer) < 1.5 && fwd.dot(yon) > .82; grade.uniforms.mbK.value = S.bulanik && sakin ? .36 * Math.min(1.6, 1 / 60 / Math.max(dt, 1 / 125)) : 0;
        M.multiplyMatrices(camera.projectionMatrix, onceki).multiply(camera.matrixWorld); onceki.copy(camera.matrixWorldInverse); yer.copy(O); yon.copy(fwd); basladi = true;
      }
      if (S.bloom) bloom.render(renderer, null, out, 0, false);
      grade.uniforms.tDiffuse.value = out.texture; run(grade, null); renderer.autoClear = old;
    },
  };
}
