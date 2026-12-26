/* Oyun akışı: bölümler, dalgalar, ateş etme, hasar ve menü */
import { suppress, warm } from './tactics.js';
import * as THREE from 'three';
import { $, rand, isTouch, LOW, toggleQuality } from './utils.js';
import { EASE, G, NADES, P } from './state.js';
import { scene, camera, renderer } from './scene.js';
import { part as modelPart } from './assets.js';
import { LEVELS, buildLevel } from './island.js';
import { gunFired, RELOAD } from './gun.js';
import { RC, spread, fireRecoil, resetRecoil } from './recoil.js';
import { audio, sfx } from './audio.js';
import { impact, blood, groundBlood, splat, armorSpark, resetEffects } from './effects.js';
import { ray, reactHit, die } from './enemies.js';
import { cast } from './bvh.js';
import { warm as prime } from './isinma.js';
import { hitMarker, damageFrom, scorePop } from './hud.js';
import { explode, refillTubes } from './tubes.js';
import { closeStory, restartPlace, storyGo } from './story.js';

export function msg(t,s=2){$('msg').textContent=t;$('msg').style.opacity=1;G.msgT=s;}
export function clearActors(){G.enemies.forEach(e=>{scene.remove(e.g);e.body.dispose();});G.enemies=[];G.pickups.forEach(p=>scene.remove(p));G.pickups=[];G.nades=[];G.fx.forEach(f=>f.o.removeFromParent());G.fx=[];resetEffects();resetRecoil();}
export function startLevel(i){
 G.level=i;G.wave=0;cover(Math.min(i+1,2));closeStory();clearActors();buildLevel(i);warm();
 Object.assign(P,{hp:100,ammo:30,reload:0,yaw:0,pitch:0,y:1.7,vy:0,air:false,ground:0,jet:0,jetUsed:false,taps:0,tapAt:-9,nades:NADES.start,toss:0,duck:0,low:false});camera.position.set(0,1.7,0);
 G.colliders=G.colliders.filter(c=>Math.hypot(c.x,c.z)>c.r+1);
 G.queue=[];G.slow=G.stop=0;G.breakT=3;prime();msg(`BÖLÜM ${i+1}: ${LEVELS[i].name}`,3);
}
export function startWave(){
 G.wave++;const n=G.level*3+G.wave;G.diff=1+n*.09;
 G.queue=[];
 const add=(t,c)=>{for(let i=0;i<c;i++)G.queue.push(t);};
 add('rusher',2+G.level+G.wave);add('gunner',1+G.level+G.wave);add('heavy',G.level+(G.wave==3?1:0));
 refillTubes();
 G.queue.sort(()=>Math.random()-.5);
 if(G.level==2&&G.wave==3)G.queue.unshift('boss');
 G.spawnT=0;msg(G.level==2&&G.wave==3?'SON DALGA: KOMUTAN GELİYOR!':`DALGA ${G.wave} / 3`);sfx.tone(220,440,.4,.12,'sawtooth');
}
const buzz=ms=>{if(isTouch)try{navigator.vibrate?.(ms);}catch(e){}};
/** @param src saldıranın konumu: ekranda yön göstergesi ve o yöne sarsıntı */
export function hurt(d,src){
 if(G.state!='play')return;P.hp-=d*EASE.damage;P.hurt=1;P.since=0;P.shake=Math.max(P.shake,.16);sfx.hurt();buzz(35);
 if(src){const a=Math.atan2(src.x-camera.position.x,src.z-camera.position.z)-P.yaw;damageFrom(src);RC.punch.kick(-Math.cos(a)*.5);RC.tilt.kick(Math.sin(a)*.8);}
 if(P.hp<=0){P.hp=0;if(G.story){showMenu('dead','YARALANDIN','Son güvenli noktadan sürdürürsün. Temizlediğin düşmanlar geri gelmez.','Sürdür');return;}saveBest();showMenu('dead','ŞEHİT DÜŞTÜN','Bu adayı yeniden deneyebilirsin. Skor sıfırdan başlar.','Bölümü tekrar oyna');}
}
export function saveBest(){G.best=Math.max(G.best,G.score);try{localStorage.setItem('adaBest',G.best);}catch(e){}}
/* sağlık çantası: küçük askerî sandık, üstünde ve yanlarında yeşil zeminde beyaz artı */
let crossT;
function medkit(){
 if(!crossT){const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');x.fillStyle='#1f7a45';x.beginPath();x.roundRect(4,4,120,120,18);x.fill();x.fillStyle='#f3f1e6';x.fillRect(50,24,28,80);x.fillRect(24,50,80,28);crossT=new THREE.CanvasTexture(c);crossT.colorSpace=THREE.SRGBColorSpace;crossT.anisotropy=4;}
 const g=new THREE.Group(),m=modelPart('sandik2');m.geometry.computeBoundingBox();const s=m.geometry.boundingBox.getSize(new THREE.Vector3()),c=m.geometry.boundingBox.getCenter(new THREE.Vector3()),k=.62/Math.max(s.x,s.z);
 const box=new THREE.Mesh(m.geometry,m.material);box.scale.setScalar(k);box.position.copy(c).multiplyScalar(-k);box.castShadow=box.receiveShadow=true;g.add(box);
 const mat=new THREE.MeshStandardMaterial({map:crossT,transparent:true,roughness:.7,emissive:0xffffff,emissiveMap:crossT,emissiveIntensity:.25,polygonOffset:true,polygonOffsetFactor:-2}),q=Math.min(s.x,s.z)*k*.8,top=new THREE.Mesh(new THREE.PlaneGeometry(q,q),mat);top.rotation.x=-Math.PI/2;top.position.y=s.y*k/2+.012;g.add(top);
 const h=s.y*k*.62;for(const r of [0,1]){const o=new THREE.Mesh(new THREE.PlaneGeometry(h,h),mat);const z=s.x>s.z;o.rotation.y=(z?0:Math.PI/2)+r*Math.PI;o.position.set(z?0:(r?-1:1)*(s.x*k/2+.014),0,z?(r?-1:1)*(s.z*k/2+.014):0);g.add(o);}
 return g;}
export function kill(e,part,dir,blast=0,src=null){
 const headshot=part=='head',pts=e.t.score*(headshot?2:1);G.score+=pts;die(e,dir,part,blast,src);scorePop(pts,headshot);
 const sq=G.story?.squad;if(sq)sq.kills++;
 if(sq?!sq.left:!G.queue.length&&!G.enemies.some(o=>!o.dead))G.slow=.7; // dalganın son düşmanı: ağır çekim
 sfx.kill(headshot);RC.fov.kick(headshot?-16:-9);G.stop=Math.max(G.stop,headshot?.085:.05); // kısacık donma: vuruşun ağırlığı
 if(headshot)msg('KAFADAN!',.7);
 if(Math.random()<(sq?.3:.22)){const g=medkit();
  g.userData.y=G.floorY(e.g.position.x,e.g.position.z);g.position.set(e.g.position.x,g.userData.y+.5,e.g.position.z);scene.add(g);G.pickups.push(g);}
}
const dir=new THREE.Vector3(),dir2=new THREE.Vector3(),nrm=new THREE.Vector3(),end=new THREE.Vector3();
export function shoot(){
 if(P.cool>0||P.reload>0||P.toss>0)return;
 if(P.ammo<=0){sfx.dry();reload();return;}
 P.ammo--;P.cool=Math.max(P.cool,-.03)+.1;P.kick=1;
 const s=spread(),a=rand(0,6.283),r=s*Math.sqrt(Math.random());
 dir.set(Math.cos(a)*r,Math.sin(a)*r,-1).normalize().applyQuaternion(camera.quaternion);
 ray.set(camera.position,dir);ray.far=200;
 const live=G.enemies.filter(e=>!e.dead);live.forEach(e=>e.g.updateMatrixWorld(true));
 const wall=cast(G.solids,camera.position,dir,200);if(wall)ray.far=wall.distance;const h=ray.intersectObjects(live.flatMap(e=>e.parts),false)[0]??wall;
 if(h)end.copy(h.point);else end.copy(camera.position).addScaledVector(dir,100);
 sfx.shot(RC.heat,P.ammo);gunFired(end);fireRecoil();suppress(camera.position,dir,h?h.distance:100);
 if(h){const e=h.object.userData.enemy;
  if(e){const part=h.object.userData.part,head=part=='head',armor=!head&&(e.type=='heavy'||e.type=='boss');
   e.hp-=34*(head?2.5:1);const metal=reactHit(e,h.point,dir,part,h.object.parent);G.stop=Math.max(G.stop,.022);
   if(metal||armor)armorSpark(h.point,dir);if(!metal||e.hp<=0){blood(h.point,dir,head);groundBlood(e.g.position.x,e.g.position.z,dir,(head?rand(1.5,2.1):rand(.9,1.4))*(armor?.75:1));}
   if(head)sfx.headshot(metal);else sfx.hit(h.point,armor);
   if(!armor||e.hp<=0){dir2.copy(dir);dir2.x+=rand(-.12,.12);dir2.y-=rand(.02,.3);dir2.z+=rand(-.12,.12);const b=cast(G.solids,h.point,dir2.normalize(),4.5);if(b&&b.object.userData.surf!='sand')splat(b.point,nrm.copy(b.face.normal).transformDirection(b.object.matrixWorld),dir2,head?rand(.7,1.1):rand(.35,.7));} // arkaya sıçrayan kan
   if(e.hp<=0)kill(e,part,dir);buzz(e.hp<=0?22:8);hitMarker(e.hp<=0?'kill':head?'head':'body');}
  else{const u=h.object.userData;nrm.copy(h.face.normal).transformDirection(h.object.matrixWorld);impact(h.point,nrm,u.surf);sfx.impact(h.point,u.surf);
   if(u.crown)u.crown.userData.hit=1;if(u.tube){hitMarker('body');explode(u.tube);}}
 }
 if(P.ammo==0)reload();
}
export function reload(){if(P.reload>0||P.toss>0||P.ammo==30)return;P.reload=RELOAD;}

/* ---------- menü ---------- */
export const cover=l=>{const c=$('cover'),f=`./assets/ui/${typeof l=='number'?'kapak'+l:l}`;if(c.dataset.l==l)return;c.dataset.l=l;c.srcset=`${f}-k.webp 1200w, ${f}.webp 1920w`;c.src=f+'.webp';};
/** Menüdeki ada sırası, skorlar ve kapak görseli */
export function menuInfo(){
 const s=G.state,W=G.story,now=s=='win'?3:s=='next'?G.level+1:G.level,num=n=>n.toLocaleString('tr'),st=[];
 $('route').innerHTML=LEVELS.map((l,i)=>`<li class="${i<now?'done':i==now?'now':''}"${i==now?' aria-current="step"':''}>${l.name}</li>`).join('');
 $('route').hidden=!!W||!['menu','pause','dead','next','win'].includes(s);
 if(W){const q=W.squad;if(s=='yer')st.push(['Düşman',q.total],['Yol',`${W.W.len} m`]);if(s=='pause'||s=='dead'||s=='bitti')st.push(['Düşman',`${q.kills} / ${q.total}`]);if(s=='pause'||s=='dead')st.push(['Yol',`${Math.round(W.s)} / ${W.W.len} m`]);}else if($('route').hidden);else{if(s!='menu')st.push(['Skor',num(G.score)]);if(s=='pause')st.push(['Dalga',`${Math.max(G.wave,1)} / 3`]);}if(!$('route').hidden&&G.best>0)st.push(['En iyi skor',num(G.best)]);
 $('mStat').innerHTML=st.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
 if(!$('route').hidden&&s!='pause'&&s!='dead'||s=='hikaye')cover(Math.min(now,2));
}
const help=v=>{$('menu').classList.toggle('help',v);$('helpBtn').setAttribute('aria-expanded',v);$('helpBtn').textContent=v?'Kontrolleri kapat':'Kontroller';};
$('kalite').textContent='Görüntü: '+(LOW?'Performans':'Yüksek kalite');$('kalite').title='Değiştirince sayfa yeniden açılır';$('kalite').onclick=toggleQuality;
$('helpBtn').onclick=()=>help(!$('menu').classList.contains('help'));
export function showMenu(s,title,text,btn){
 G.state=s;$('mTitle').textContent=title;$('mText').textContent=text;$('go').textContent=btn;$('menu').dataset.s=s;menuInfo();help(false);$('menu').style.display='';$('hud').style.display='none';$('menu').scrollTop=0;
 $('restart').hidden=!['pause','dead','next','win'].includes(s);$('go').hidden=s=='hikaye';$('storyBtn').hidden=!['menu','hikaye','yer','bitti'].includes(s)&&!(G.story&&(s=='pause'||s=='dead'));$('storyBtn').textContent=s=='menu'?'Hikâye bölümü':s=='hikaye'?'Ana menü':'Mekânlar';if(s!='hikaye')$('yerler').textContent='';$('touch').style.display='none';P.fire=false;if(G.desk)P.aim=false;G.keys={};
 if(document.pointerLockElement)document.exitPointerLock();
}
export function play(){
 $('menu').style.display='none';$('hud').style.display='';G.state='play';if(G.desk)lock();else $('touch').style.display='block';
}
export function lock(){try{renderer.domElement.requestPointerLock()?.catch?.(()=>{});}catch(e){}}
/* kontroller: [tuşlar, ne yaptığı] */
const TIP='Kırmızı tüpler vurulunca patlar. Kafadan vuruş 2,5 kat hasar verir.',WASD=['W A S D','Yürü'],
 KEYS=[['Shift','Koş'],['Boşluk','Zıpla'],['2 × Boşluk','Jetpack, basılı tut: yavaş in'],['C','Basılı tut: nişan al'],['X','Çömel ya da kalk'],['G','El bombası'],['R','Şarjör']],
 HELP_DESK=[WASD,['Sol tık','Ateş'],...KEYS,['Esc','Duraklat']],
 HELP_EDGE=[WASD,['Trackpad','Parmağını gezdir: bak'],['Tıkla','Ateş'],...KEYS,['P','Duraklat']],
 HELP_TOUCH=[['Sol taraf','Sürükle: yürü'],['Sağ taraf','Sürükle: bak'],['ATEŞ','Basılıyken sürükleyip bakabilirsin'],['ZIPLA','Çift dokun: jetpack, basılı tut: yavaş in'],['NİŞAN','Nişan al ya da bırak'],['BOMBA','El bombası at'],['ÇÖMEL','Çömel ya da kalk'],['ŞARJÖR','Şarjör değiştir']];
function showHelp(rows,tip){$('mHelp').innerHTML=rows.map(([k,t])=>`<div><span>${(k==WASD[0]?k.split(' '):[k]).map(x=>`<kbd>${x}</kbd>`).join('')}</span> ${t}</div>`).join('')+`<p>${tip}</p>`;}
/** Klavye-fare ve dokunmatik düzen arasında geçiş (yalnızca dokunmatik ekranlı cihazda) */
export function setDesk(v){
 G.desk=v;P.fire=P.aim=false;G.move.x=G.move.y=0;document.body.classList.toggle('desk',v);
 if(v)showHelp(isTouch?HELP_EDGE:HELP_DESK,TIP+(isTouch?'':' Fare kilitlenmezse basılı tutup sürükle.'));
 else showHelp(HELP_TOUCH,TIP+(Math.min(screen.width,screen.height)>=700?' Klavye bağlıysa WASD ile yürü, trackpad\'de parmağını gezdirerek bak.':' Telefonu yan tutman önerilir.'));
 if(G.state!='play')return;$('touch').style.display=v?'none':'block';if(v)lock();else if(document.pointerLockElement)document.exitPointerLock();
}
setDesk(G.desk);
$('go').onclick=()=>{audio();if(storyGo())return;
 if(G.state=='menu'){G.score=0;startLevel(G.level);}else if(G.state=='dead'){G.score=0;startLevel(G.level);}
 else if(G.state=='next')startLevel(G.level+1);else if(G.state=='win'){G.score=0;startLevel(0);}
 play();};
$('restart').onclick=()=>{audio();if(G.story){restartPlace();play();return;}G.score=0;startLevel(0);play();};
export function pause(){if(G.state=='play')showMenu('pause','DURAKLATILDI',G.story?G.story.place.name:`Bölüm ${G.level+1}: ${LEVELS[G.level].name}`,'Devam et');}
