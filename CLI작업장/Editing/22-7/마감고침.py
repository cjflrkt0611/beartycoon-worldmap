"""독립 검토 재확인 A·B: 드러난 땅속 물 옆 새 빈칸과 서쪽 다리 앞 틈을 목록에서 빼 백업 블록으로 되돌림.  앞 목록 QA/22-7/이전/2차 → 새 목록 QA/22-7.  python 마감고침.py"""
import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L; from scipy import ndimage as N
def mod(n,p): s=importlib.util.spec_from_file_location(n,WS/p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C=mod('C','Source/12-13_공통.py'); W=mod('W','Source/22-7_배열쓰기.py')
ball=np.array([[[a*a+b*b+c*c<=6.3 for c in range(-2,3)] for b in range(-2,3)] for a in range(-2,3)]); Y0,Y1=-10,190
def expo(FL,air): # 빈칸 옆(여섯 쪽)이 물인 빈칸
    e=np.zeros_like(air); e[:-1]|=FL[1:]; e[1:]|=FL[:-1]; e[:,1:]|=FL[:,:-1]; e[:,:-1]|=FL[:,1:]; e[:,:,1:]|=FL[:,:,:-1]; e[:,:,:-1]|=FL[:,:,1:]; return e&air
for n in ('바람서','바람북서','바람북동','바람남','바람남동','바람가운데','새벽녘'):
    d=np.load(WS/f'QA/22-7/이전/2차/{n}.npz'); c=d['c'].astype(int); i=W.ids(d['keys']); bf,af=i[d['b']],i[d['a']]; keep=np.ones(len(c),bool)
    if n=='바람가운데': keep&=~((c[:,0]>=4738)&(c[:,0]<=4762)&(c[:,2]>=1885)&(c[:,2]<=1902+np.round(1.6*np.sin(c[:,0]/2.3))))
    print(n,'다리 앞 되돌림',(~keep).sum())
    x0,z0=c[:,0].min()-4,c[:,2].min()-4; x1,z1=c[:,0].max()+5,c[:,2].max()+5; T_=0; left=0; pil=0
    for X in range(x0,x1,250):
        for Z in range(z0,z1,250):
            m=(c[:,0]>=X-8)&(c[:,0]<X+258)&(c[:,2]>=Z-8)&(c[:,2]<Z+258)&(c[:,1]>=Y0)&(c[:,1]<Y1)
            if not m.any(): continue
            V=C.load_box(L.AR,X-8,X+258,Z-8,Z+258,Y0,Y1); T=C.tables(); q=c[m]; ix=(q[:,1]-Y0,q[:,2]-Z+8,q[:,0]-X+8); V[ix]=af[m]   # 다시 돌려도 같게: 앞 판 상태로 맞춤
            FL=T['fluid'][V]; new=np.zeros(V.shape,bool); solid_b=~(T['air'][bf[m]]|T['plant'][bf[m]]|T['fluid'][bf[m]]); new[ix]=T['air'][af[m]]&solid_b&keep[m]
            fil=np.zeros(V.shape,bool); fil[ix]=(T["air"][af[m]]|T["plant"][af[m]])&solid_b&keep[m]; e=expo(FL,new)
            if not e.any(): continue
            r=N.binary_dilation(e,ball)&new
            for y in range(len(r)-2,-1,-1): r[y]|=r[y+1]&fil[y]   # 밑을 바닥까지 채워 혹이 아니라 기둥이 되게
            A=r.copy(); lo=np.zeros(V.shape,bool); lo[:-1]=r[1:]; so=~(T['air'][af[m]]|T['plant'][af[m]]|T['fluid'][af[m]]); k=A[ix]|(lo[ix]&so&solid_b);
            S=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); lab,nl=N.label(A); tch=np.unique(lab[N.binary_dilation(S)&A]); print('   되돌린 덩이',nl,'벽에 붙음',len(tch)); g=np.flatnonzero(m); core=(q[:,0]>=X)&(q[:,0]<X+250)&(q[:,2]>=Z)&(q[:,2]<Z+250)
            keep[g[k]]=False; T_+=int((e[ix]&core).sum()); left+=int(expo(FL,new&~A).sum())
            for y,z,x in np.argwhere(e)[::12]: print('   물 옆',x+X-8,y+Y0,z+Z-8) if n!='새벽녘' else None
    print('  드러난 자리(빈칸)',T_,'되돌린 칸 합',(~keep).sum(),'남음',left)
    o={k:d[k] for k in d.files}; [o.__setitem__(k,o[k][keep]) for k in ('c','b','a')]; np.savez_compressed(WS/f'QA/22-7/{n}.npz',**o)
