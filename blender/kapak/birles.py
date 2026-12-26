# arka.exr + asker.exr -> kapak0(-k).webp, asker(-k).webp
import numpy as np,sys;from oku import exr;from goz import *;from PIL import Image,ImageDraw
D=sys.argv[1];a=np.nan_to_num(exr('arka.exr')[...,:3]);s=np.nan_to_num(exr('asker.exr'));H,W=a.shape[:2];k=W/1920;q=np.random.default_rng(12)
# arka: iz mermileri, kıvılcımlar ve savrulan parçalar
L=Image.new('F',(W,H));P=Image.new('F',(W,H));d=ImageDraw.Draw(L);e=ImageDraw.Draw(P)
cx,cy=.70*W,.12*H
for i in range(260):
    t=q.uniform(0,6.283);r=abs(q.normal(.12,.13))*W;x,y=cx+np.cos(t)*r,cy+np.sin(t)*r*.8+(r/W)**2*W*.5;l=q.uniform(3,17)*k;vx,vy=np.cos(t),np.sin(t)*.8+r/W*1.4;m=np.hypot(vx,vy);d.line([x,y,x-vx/m*l,y-vy/m*l],fill=float(q.uniform(1,7)),width=max(1,int(q.uniform(.6,1.6)*k)))
for i in range(110):
    x=q.uniform(0,W);y=q.beta(1.6,1.6)*H*.95;l=q.uniform(2,11)*k;t=q.normal(-1.2,.5);d.line([x,y,x+np.cos(t)*l,y+np.sin(t)*l],fill=float(q.uniform(.6,4)),width=max(1,int(q.uniform(.6,1.3)*k)))
for x,y,t,l in((.30,.30,-.16,.10),(.47,.245,-.16,.07),(.12,.335,-.16,.05),(.56,.41,.09,.05)):d.line([x*W,y*H,(x+l*np.cos(t))*W,y*H+l*W*np.sin(t)],fill=5.,width=int(1.3*k))
for i in range(70):
    t=q.uniform(-3.1,.1);r=q.uniform(.07,.26)*W;x,y=cx+np.cos(t)*r,cy+np.sin(t)*r*.75+(r/W)**2*W*.9;z=q.uniform(2,8)*k;e.polygon([(x+np.cos(b)*z*q.uniform(.5,1.3),y+np.sin(b)*z*q.uniform(.4,1.1)) for b in np.linspace(0,6.283,6)[:-1]],fill=1.)
P=gf(np.asarray(P),1.1*k)[...,None];a=a*(1-P*.93);L=gf(np.asarray(L),.8*k);a+=(L+gf(L,5*k)*.8)[...,None]*np.array([1,.46,.13])
g=son(a)-a;al=np.clip(s[...,3:],0,1);A=a+g
wrap=gf(al[...,0],14*k)[...,None];S=s[...,:3]+al*(1-wrap)*np.stack([gf(np.clip(a[...,i],0,2.2)*(1-al[...,0]),16*k) for i in range(3)],-1)*.22+al*g*.06
sb=son(np.where(al>0,S,0))-S*(al>0);S=S+np.maximum(sb,0)*al*.4
B=bitir(A);C=S/np.maximum(al,1e-3);n=C.mean(-1);C=C+(n-gf(n*al[...,0],2*k)/np.maximum(gf(al[...,0],2*k),1e-2))[...,None]*.35;T=bitir(C)
kb=(B*255).astype('u1');ka=np.dstack([(T*255).astype('u1'),(al[...,0]*255).round().astype('u1')])
for w,ek,qq in((2560,'',90),(1200,'-k',88)):
    h=w*9//16;Image.fromarray(kb).resize((w,h),3).save(f'{D}/kapak0{ek}.webp',quality=qq,method=6);Image.fromarray(ka).resize((w,h),3).save(f'{D}/asker{ek}.webp',quality=qq+4,alpha_quality=95,method=6)
o=Image.fromarray(kb).convert('RGBA');o.alpha_composite(Image.fromarray(ka));o.convert('RGB').resize((1600,900),3).save('../shot/kap.jpg',quality=92)
