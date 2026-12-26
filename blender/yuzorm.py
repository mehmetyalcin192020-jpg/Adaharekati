from yuzey2 import P;from PIL import Image;import numpy as np
R=dict(pas=.72,sac=.55,oluklu=.55,asfalt=.92,beton=.82)
for n,k in P.items():
    f=lambda s:np.asarray(Image.open(f'dl/pht4/{k}_{s}.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS)).astype(float)
    a=f('arm');h=np.asarray(Image.open(f'dl/pht4/{k}_Displacement.jpg').convert('L').resize((2048,2048),Image.LANCZOS)).astype(float)
    lo,hi=np.percentile(h,[1.5,98.5]);h=np.clip((h-lo)/(hi-lo+1e-6),0,1)*255;g=a[...,1];g=np.clip((g-g.mean())*1.15+R.get(n,.92)*255,30,255)
    Image.fromarray(np.dstack([a[...,0],g,h]).astype(np.uint8)).save(f'c3/story/z_{n}_orm.webp',quality=86,method=4)
