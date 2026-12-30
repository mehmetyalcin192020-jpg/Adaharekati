import { $, clamp, isTouch } from './utils.js';
import { G, P } from './state.js';
import { renderer } from './scene.js';
import { reload, pause, lock, setDesk, swapGun } from './game.js';
import { throwNade } from './grenade.js';
import { absorb } from './recoil.js';

addEventListener('keydown',e=>{G.keys[e.code]=true;if(!G.desk&&!fingers.size)setDesk(true);if(G.state!='play')return;if(e.code=='KeyR')reload();if(e.code=='KeyC')P.aim=true;if(e.code=='KeyV'&&!e.repeat)swapGun();if(e.code=='KeyG'&&!e.repeat)throwNade();if(e.code=='KeyX'&&!e.repeat)P.low=!P.low;
 if(e.code=='Escape'||e.code=='KeyP')pause();if(e.code=='Space'){e.preventDefault();if(!e.repeat)P.taps++;}});
addEventListener('keyup',e=>{G.keys[e.code]=false;if(e.code=='KeyC')P.aim=false;});
document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement&&G.desk)pause();});
addEventListener('blur',()=>{if(G.state=='play')pause();});
function look(dx,dy,s){const k=s*(P.aim?.55:1);P.yaw-=dx*k;P.lookX-=dx*k;P.lookY-=dy*k;P.pitch=clamp(P.pitch+absorb(-dy*k),-1.3,1.3);}
let drag=false;
const cv=renderer.domElement;
cv.addEventListener('mousedown',e=>{if(G.state!='play'||isTouch)return;if(!document.pointerLockElement)lock();drag=true;if(e.button==0)P.fire=true;if(e.button==2)P.aim=true;});
addEventListener('mouseup',e=>{if(isTouch)return;drag=false;if(e.button==0)P.fire=false;if(e.button==2)P.aim=false;});
addEventListener('mousemove',e=>{if(G.state=='play'&&!isTouch&&(document.pointerLockElement||drag))look(e.movementX,e.movementY,.0022);});
addEventListener('contextmenu',e=>e.preventDefault());

/* ---------- iPad: klavye + trackpad ----------
   Safari'de fare kilidi olmayabilir: o zaman imlecin gezdiği yol bakışı döndürür, ekran kenarına dayanınca dönüş sürer.
   Klavyeye ya da trackpad'e dokunulunca bu düzene, oyun sırasında ekrana parmakla dokununca düğmelere geçilir. */
const cur={x:0,y:0,on:false,live:false,out:0,b:0,n:0},fingers=new Set();let fingerAt=-1e4;
const ghost=e=>fingers.size>0||e.timeStamp-fingerAt<700; // iPadOS parmak dokunuşunun ardından sahte fare olayı yollayabiliyor
function buttons(b){const d=b^cur.b;cur.b=b;if(G.state!='play')return;if(d&1)P.fire=!!(b&1);if(d&2)P.aim=!!(b&2);}
function mouse(e){
 if(e.type=='pointerup'||e.type=='pointercancel'){buttons(e.type=='pointerup'?e.buttons:0);return;}
 if(ghost(e))return;
 const down=e.type=='pointerdown';let dx=0,dy=0;
 if(document.pointerLockElement){dx=e.movementX;dy=e.movementY;}
 else{if(cur.on){dx=e.clientX-cur.x;dy=e.clientY-cur.y;}cur.x=e.clientX;cur.y=e.clientY;}
 cur.on=cur.live=true;cur.out=0;
 if(!G.desk){if(dx||dy)cur.n++;if(!down&&cur.n<3)return;cur.n=0;setDesk(true);}
 else if(down&&G.state=='play'&&!document.pointerLockElement)lock();
 if(down||e.button>=0||e.buttons&~cur.b)buttons(e.buttons); // ikinci tuş, basılı tuş varken pointermove ile gelir
 if(G.state=='play'){e.stopImmediatePropagation();if(dx||dy)look(dx,dy,document.pointerLockElement?.0022:.0034);}
}
function finger(e){
 fingerAt=e.timeStamp;
 if(e.type=='pointerdown'){if(e.isPrimary&&e.pointerType=='touch')G.birak(); /* ekranda başka parmak yok: kalkışı kaybolmuş eski kayıtlar silinir */fingers.add(e.pointerId);cur.n=0;if(G.desk&&G.state=='play')setDesk(false);}
 else if(e.type!='pointermove')fingers.delete(e.pointerId);
}
if(isTouch){
 for(const t of['pointerdown','pointermove','pointerup','pointercancel'])addEventListener(t,e=>(e.pointerType=='mouse'?mouse:finger)(e),true);
 document.documentElement.addEventListener('pointerleave',e=>{if(e.pointerType=='mouse')cur.on=false;});
}
/** v ekranın kenar şeridinde ne kadar derinde: -1..1, ortada 0 */
function edge(v,size){const z=Math.max(36,size*.08),d=v<z?v-z:v>size-1-z?v-(size-1-z):0,k=clamp(d/z,-1,1);return k*Math.abs(k);}
/** Kilitsiz imleç kenardayken dönmeyi sürdürür; imleç sayfadan çıktıysa kısa süre sonra durur */
export function updateLook(dt){
 if(!isTouch||!G.desk||!cur.live||G.state!='play'||document.pointerLockElement)return;
 if(!cur.on&&(cur.out+=dt)>1.2){cur.live=false;return;}
 const x=edge(cur.x,innerWidth),y=edge(cur.y,innerHeight);if(x||y)look(x*2.8*dt,y*1.3*dt,1);
}

const move=G.move;let moveId=null,moveStart=null;const lookIds=new Map();
const T=$('touch');
T.addEventListener('pointerdown',e=>{
 e.preventDefault();const id=e.target.id;
 if(id=='bPause'){pause();return;}if(id=='bAim'){P.aim=!P.aim;return;}if(id=='bReload'){reload();return;}if(id=='bGun'){swapGun();return;}if(id=='bNade'){throwNade();return;}if(id=='bDuck'){P.low=!P.low;return;}
 if(id=='bJump'){G.keys.Space=true;P.taps++;jumpId=e.pointerId;return;}
 if(id=='bIsle'){G.keys.KeyE=true;isleId=e.pointerId;return;}
 try{T.setPointerCapture(e.pointerId);}catch(_){}
 if(id=='bFire'){P.fire=true;lookIds.set(e.pointerId,{x:e.clientX,y:e.clientY,fire:true});return;}
 if(e.clientX<innerWidth*.42&&moveId===null){moveId=e.pointerId;moveStart={x:e.clientX,y:e.clientY};}
 else lookIds.set(e.pointerId,{x:e.clientX,y:e.clientY});
});
T.addEventListener('pointermove',e=>{
 if(e.pointerId===moveId){let x=(e.clientX-moveStart.x)/50,y=(e.clientY-moveStart.y)/50;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l;}
  move.x=x;move.y=y;$('knob').style.transform=`translate(${x*34}px,${y*34}px)`;return;}
 const p=lookIds.get(e.pointerId);if(p){look(e.clientX-p.x,e.clientY-p.y,.006);p.x=e.clientX;p.y=e.clientY;}
});
let jumpId=null,isleId=null;
/** Menü açılınca, düzen değişince ve sayfa arkaya geçince parmaklar bırakılmış sayılır. Kalkış olayı kaybolursa hareket çubuğu eski parmağı bekler, karakter sonraki bölümde yürümez */
G.birak=()=>{if(jumpId!==null)G.keys.Space=false;if(isleId!==null)G.keys.KeyE=false;jumpId=isleId=moveId=null;lookIds.clear();fingers.clear();move.x=move.y=0;P.fire=false;$('knob').style.transform='';};
document.addEventListener('visibilitychange',()=>{if(document.hidden)G.birak();});
function up(e){if(e.pointerId===jumpId){jumpId=null;G.keys.Space=false;}if(e.pointerId===isleId){isleId=null;G.keys.KeyE=false;}if(e.pointerId===moveId){moveId=null;move.x=move.y=0;$('knob').style.transform='';}
 if(lookIds.get(e.pointerId)?.fire)P.fire=false;lookIds.delete(e.pointerId);}
for(const t of['pointerup','pointercancel'])addEventListener(t,up);T.addEventListener('lostpointercapture',up);
