import sys,json,collections; from pathlib import Path; H=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(H)); sys.argv=['x']
import os; os.chdir(H); import 입구쓰기 as I, numpy as np; io=I.io; from scipy import ndimage as ND
def load(k,N=48,Y0=30,Y1=50):
    I.ga('파랑',I.SITE[k][3]); L=json.load(open(f'입구_{k}.json',encoding='utf8')); sx,sy,sz,_=I.SITE[k]; A=I.C.load_box(I.L.AR,sx-N,sx+N+1,sz-N,sz+N+1,sy-Y0,sy+Y1); B=A.copy(); KI={q:i for i,q in enumerate(io.REG.keys)}
    for c in L: B[c['y']-sy+Y0,c['z']-sz+N,c['x']-sx+N]=KI[c['후']]
    nn=np.array([q.split(':')[-1] for q in io.REG.names]); return L,A,B,nn[A],nn[B],(sx,sy,sz)
if __name__=='__main__':
    L,A,B,NA,NB,(sx,sy,sz)=load(13); N,Y0=48,30
    hi=[c for c in L if c['y']>sy+28]; print('13: 몸체보다 높은 데서 바뀌는 칸',len(hi),collections.Counter((c['전'].split('[')[0],c['후'].split('[')[0]) for c in hi).most_common(8)); 
    if hi: print('  자리',[(f(c['x'] for c in hi),f(c['y'] for c in hi),f(c['z'] for c in hi)) for f in(min,max)])
    for x,z in((-19,20),(-18,22),(-17,22)):
        col=[(c['y'],c['전'].split(':')[1].split('[')[0],c['후'].split(':')[1].split('[')[0]) for c in L if (c['x'],c['z'])==(sx+x,sz+z)]; col.sort(); print('  기둥',(sx+x,sz+z),len(col),col[:3],col[-3:]); print('   전 세로줄', [str(v) for v in NA[25:80:3,z+N,x+N]])
    st=[c for c in L if c['후'].endswith(('stone','dirt')) and c['전'].split(':')[-1].split('[')[0] in('air','cave_air') and c['y']>sy+3]; print('  공중에 새로 생기는 돌·흙',len(st))
    t=[c for c in L if '_wood' in c['전']]; print('  사라지는 나무',[(f(c['x'] for c in t),f(c['y'] for c in t),f(c['z'] for c in t)) for f in(min,max)],sx,sy,sz)
    for k in(12,15,16,17):
        L,A,B,NA,NB,(sx,sy,sz)=load(k); print(k,[(c['x'],c['y'],c['z'],c['전'].split(':')[1],c['후'].split(':')[1]) for c in L if 'cobblestone' in c['전'] and 'mossy' not in c['전'] or 'dirt_path' in c['전']])
        P=(NA=='dirt_path'); q=np.argwhere(P); print('  길 칸',len(q),'x',(q[:,2].min()+sx-48,q[:,2].max()+sx-48) if len(q) else '','z',(q[:,1].min()+sz-48,q[:,1].max()+sz-48) if len(q) else '')
    # 두 칸 풀의 반쪽
    for k in range(3,21):
        L,A,B,NA,NB,(sx,sy,sz)=load(k); 
        for nm in('tall_grass','large_fern','lilac','peony','rose_bush','sunflower','tall_dry_grass_x','pitcher_plant'):
            a=NB==nm; 
            if not a.any(): continue
            keys=np.array(io.REG.keys)[B]; up=np.char.find(keys.astype(str),'half=upper')>=0; 
            u=a&up; l=a&~up; bad=int((u[1:]&~l[:-1]).sum()+(l[:-1]&~u[1:]).sum()); a0=NA==nm; k0=np.array(io.REG.keys)[A]; up0=np.char.find(k0.astype(str),'half=upper')>=0; u0=a0&up0; l0=a0&~up0; b0=int((u0[1:]&~l0[:-1]).sum()+(l0[:-1]&~u0[1:]).sum())
            if bad>b0: print(k,nm,'반쪽만 남는 풀',bad,'(전',b0,')')
        # 나무: 바뀐 뒤 잎이 줄기 없이 뜨는 것
        lf=np.char.endswith(NB.astype(str),'_leaves'); lg=np.isin(NB,[n for n in np.unique(NB) if n.endswith(('_log','_wood','_stem'))]); lb,n=ND.label(lf|lg,np.ones((3,3,3))); has=set(np.unique(lb[lg])); ed=set(np.unique(lb[:,0]))|set(np.unique(lb[:,-1]))|set(np.unique(lb[:,:,0]))|set(np.unique(lb[:,:,-1]))|set(np.unique(lb[-1])); near=ND.binary_dilation(A!=B,iterations=2); r=[(int((lb==i).sum())) for i in np.unique(lb[near&(lb>0)]) if i not in has and i not in ed]
        if r: print(k,'줄기 없이 남는 잎 덩이',r)
        wd=np.isin(NA,[n for n in np.unique(NA) if n.endswith(('_log','_wood','_stem'))]); 
