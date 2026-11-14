from atlas3 import *
from verify3 import vcol,vox
from terrain import STORE
def applied():
    M=arrays();trees=np.load(STORE/'trees.npy');ok=Counter();ex=[]
    for x,y,z,ht,k,seed in trees:
        if M['mode'][z,x] not in (3,4) and M['island'][z,x]!=11:continue
        y=int(M['elevation'][z,x]);v=vcol(x,z)
        ok['planted']+=1
        if names[v[y+65]]!=['oak_log','spruce_log','birch_log'][k]:ok['root_missing']+=1
        if names[v[y+64]] in ('air','water'):ok['root_unsupported']+=1;ex.append([int(x),y,int(z)])
    old=np.asarray(js(E/'routes.json')[3]['points_xz']);(x0,z0),(x1,z1)=old.min(0)-15,old.max(0)+16;s=np.s_[z0:z1,x0:x1]
    z,x=np.mgrid[z0:z1,x0:x1];dist=cKDTree(old).query(np.stack([x,z],-1))[0]
    sel=(dist<14)&(field_owner()[s]==0)&(field('road')[s]>-32000)&(actual('topid')[s]==getid('dirt_path'))
    dry=sel&~np.isin(M['mode'][s],[5,6])
    qsave('ecology_access.json',{'trees':dict(ok),'unsupported_examples':ex,'old_wind_approach_path_cells_excluding_shared_final_roads':int(dry.sum()),'old_path_cells_still_path':int((dry&(final('topid')[s]==getid('dirt_path'))).sum())})
def detail():
    from atlas import label,BG,GOLD,MUT
    atlas.actual=final;w=684;ht=315;pad=32;gutter=18;left=pad;top=118
    specs=[('남쪽 해안과 군도',(1950,3680,5750,5890)),('툰드라 남동문과 바람 고원 서쪽',(3650,1110,5170,2600)),('황혼 북쪽 수목선',(1960,645,3530,1230)),('학원 석교와 초지',(1645,4330,1950,4518))]
    im=Image.new('RGB',(2*w+2*pad+gutter,top+4*(ht+62)+22),BG);d=ImageDraw.Draw(im)
    label(d,(pad,17),'해안과 접경의 변화',34,b=True);label(d,(pad,74),'W02   /   기존 월드',21,GOLD,True);label(d,(pad+w+gutter,74),'W03   /   최종 저장본',21,GOLD,True)
    for j,(title,box) in enumerate(specs):
        y=top+j*(ht+62);x0,z0,x1,z1=box
        for i,reader in enumerate([actual,final]):
            atlas.actual=reader;step=2 if j==0 else 1;t=atlas.read_img(box,step,'W02',True)[1]
            t.thumbnail((w,ht),Image.Resampling.LANCZOS)
            # Resize small crops to comparable screen resolution, keeping aspect ratio.
            ratio=min(w/t.width,ht/t.height);t=t.resize((int(t.width*ratio),int(t.height*ratio)),Image.Resampling.LANCZOS)
            xx=pad+i*(w+gutter)+(w-t.width)//2;im.paste(t,(xx,y+(ht-t.height)//2))
        label(d,(pad,y+ht+6),title,21,b=True);label(d,(im.width-pad,y+ht+12),f'X {x0}–{x1}   ·   Z {z0}–{z1}',15,MUT,anchor='rt')
    im.save(P/'W02_W03_접경비교.jpg',quality=92)
if __name__=='__main__':applied();detail()
