import glob,os;from PIL import Image;from yuzey2 import P;import concurrent.futures as cf
def f(a):
    n,k=a;Image.open(f'dl/pht4/{k}_nor_gl.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS).save(f'c3/story/z_{n}_normal.webp',quality=78,method=4)
    im=Image.open(f'c3/story/z_{n}_renk.webp');im.save(f'c3/story/z_{n}_renk.webp',quality=82,method=4)
if __name__=='__main__':
    with cf.ProcessPoolExecutor(2) as e:list(e.map(f,P.items()))
