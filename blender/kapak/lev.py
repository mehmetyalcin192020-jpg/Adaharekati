import numpy as np,sys,os;from goz import *;from PIL import Image
I=[]
for f in sys.argv[1:]:
    p=plaka(f+'.npz',3,yog=.12 if f[0]=='p' else .10)
    H,W=p.shape[:2];x=np.linspace(0,1,W);y=np.linspace(0,1,H)[:,None];m=np.clip(np.minimum(x,1-x)/.1,0,1)*np.clip(y/.12,0,1);m=(m*m*(3-2*m))[...,None];p=p*m;np.save(f+'.npy',p.astype('f4'))
    c=p[...,:3]+np.array([.10,.09,.085])*(1-p[...,3:]);I.append(Image.fromarray((ton(c)*255).astype('u1')).resize((480,480*H//W)))
o=Image.new('RGB',(480*len(I),max(i.height for i in I)))
for k,i in enumerate(I):o.paste(i,(480*k,0))
o.save('../shot/gz.jpg')
