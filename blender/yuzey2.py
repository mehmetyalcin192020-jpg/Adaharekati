from PIL import Image;import numpy as np,concurrent.futures as cf
P=dict(camur='brown_mud_02',kar='snow_02',asfalt='worn_asphalt',parke='cobblestone_floor_04',beton='concrete_floor_worn_001',cakilz='gravel_floor_02',kizil='red_sand',kaya='rock_face_03',tugla='red_brick_03',siva='worn_plaster_wall',bduvar='concrete_wall_008',oluklu='corrugated_iron',pas='rusty_metal_02',tahta='weathered_planks',kiremit='clay_roof_tiles_02',cuval='hessian_230',sac='metal_plate',ftugla='factory_brick',tas='rock_wall_10')
Q=dict(kum='coast_sand_01',cim='leafy_grass',orman='forest_leaves_02',kabuk='palm_tree_bark');A='/home/user/ada-harekati/public/assets/'
def is_(a):
    n,k,old,yeni,orm=a;q=[]
    for m,s in(('renk','Diffuse'),('normal','nor_gl')):
        im=Image.open(f'dl/pht4/{k}_{s}.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS);o=Image.open(f'{old}_{m}.webp').convert('RGB');x=np.asarray(im).astype(float);y=np.asarray(o).astype(float);q+=[o.size[0],x.mean((0,1)).round(),y.mean((0,1)).round()]
        if m=='renk':x=x*(y.mean((0,1))/x.mean((0,1)));im=Image.fromarray(np.clip(x,0,255).astype(np.uint8))
        im.save(f'{yeni}_{m}.webp',quality=86 if m=='renk' else 88,method=4)
    if orm:Image.open(f'dl/pht4/{k}_arm.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS).save(f'{yeni}_orm.webp',quality=82,method=4)
    print(n,*q,flush=True)
J=[(n,k,f'{A}story/z_{n}',f'c3/story/z_{n}',1) for n,k in P.items()]+[(n,k,f'{A}tex/{n}',f'c3/tex/{n}',0) for n,k in Q.items()]
if __name__=='__main__':
    with cf.ProcessPoolExecutor(2) as e:list(e.map(is_,J))
