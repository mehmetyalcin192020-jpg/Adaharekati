# Koyu taranmış dokuların renk dengesini 8 bitlik kayıttan önce uygular (sonradan çarpmak sıkıştırma gürültüsünü renkli leke yapıyordu)
from yuzey2 import P;from PIL import Image;import numpy as np,json,sys,concurrent.futures as cf
G=dict(asfalt=[1.85,2.4,2.45],beton=[2.4,2.25,2.2],camur=[2,2.1,2.4],tas=[3,4.3,7],sac=[4.5,5.8,10],tahta=[2,2.2,2.2],tugla=[1.5,1.45,1.4],siva=[1.6,1.7,1.9],ftugla=[1.1,1.2,1.3],kizil=[1.5,1.5,1.4],kar=[1.6,1.6,1.65],kaya=[1.3,1.5,1.7])
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def f(n):
    im=Image.open(f'dl/pht4/{P[n]}_Diffuse.jpg').convert('RGB');x=np.dstack([np.asarray(c.convert('F').resize((2048,2048),Image.BOX)) for c in im.split()])
    o=np.asarray(Image.open(f'bk/assets20/story/z_{n}_renk.webp').convert('RGB')).astype(float).mean((0,1));x=lin(np.clip(x*o/x.mean((0,1)),0,255)/255)*np.array(G[n])
    if n=='sac':y=x@[.3,.6,.1];x=x*.35+y[...,None]*.65
    k=max(1,float(np.percentile(x.max(2),99.3)));Image.fromarray((srgb(np.clip(x/k,0,1))*255+.5).astype(np.uint8)).save(f'c3/story/z_{n}_renk.webp',quality=84,method=4);return n,round(k,2)
if __name__=='__main__':
    with cf.ProcessPoolExecutor(2) as e:print(dict(e.map(f,G)))
