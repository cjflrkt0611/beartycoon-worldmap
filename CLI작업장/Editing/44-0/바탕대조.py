"""시안의 바탕(A)이 지금 정본과 같은지, 판독 코드를 달리해(12-2/c12) 한 칸씩 맞춰 봄. 읽기만. python 바탕대조.py [후] [이름…] (후 = 꾸민 뒤 V 와 맞춤, 가 볼 자리 높이도 읽음)"""
import os,sys,json; H=os.path.dirname(os.path.abspath(__file__)); os.environ['C12_REGION']=os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')
sys.path[:0]=[H+'/../12-2',H+'/../../Source']
def 대(a_):
    k,후=a_
    import numpy as np, c12
    d=np.load(f'{H}/본/_{k}.npz',allow_pickle=True); A=d['V' if 후 else 'A']; x,y,z=map(int,d['O']); a=[str(q).replace('minecraft:','') for q in d['keys']]; ny,nz,nx=A.shape; B=np.zeros_like(A); 이름=[]; 표={q:i for i,q in enumerate(a)}; 못=0
    for rx in range(x//512,(x+nx-1)//512+1):
        for rz in range(z//512,(z+nz-1)//512+1):
            ax,az,V,K=c12._region_vol((rx,rz,x,z,x+nx,z+nz,y,y+ny)); L=np.array([표.get(str(q).replace('minecraft:',''),-9) for q in K]); B[:,az-z:az-z+V.shape[1],ax-x:ax-x+V.shape[2]]=L[V]
    n=A!=B; import collections
    if 후:
        N=np.array([q.split('[')[0] for q in a]+['?']); 빈=np.array([q in('air','cave_air','short_grass','tall_grass','fern','large_fern','bush','leaf_litter','snow','short_dry_grass','tall_dry_grass','dead_bush','dandelion','poppy','oxeye_daisy','azure_bluet','cornflower','wildflowers','allium','pale_moss_carpet','moss_carpet') for q in N])
        import math; E=json.load(open(f'{H}/본/{k}_눈.json',encoding='utf8')) if os.path.exists(f'{H}/본/{k}_눈.json') else __import__('보기').N3.get(k,{}); g=[]
        for s_,((ex,ez),(lx,ly,lz),_f) in E.items():
            best=None
            for r in range(9):
                for i in range(-r,r+1):
                    for j in range(-r,r+1):
                        if max(abs(i),abs(j))!=r or best: continue
                        c=N[B[:,ez+j-z,ex+i-x]]; em=빈[B[:,ez+j-z,ex+i-x]]; t=len(c)-1-int(np.argmax(~em[::-1]))
                        if c[t] in('water','lava','ice','?') or c[t].endswith(('_leaves','_fence','_wall')): continue
                        best=(ex+i,y+t+1,ez+j,c[t])
                if best: break
            if best: g.append(f"{s_} /tp @s {best[0]} {best[1]} {best[2]} {round(math.degrees(math.atan2(-(lx-best[0]),lz-best[2])))} {round(-math.degrees(math.atan2(ly-best[1]-1.6,math.hypot(lx-best[0],lz-best[2]))))} ({best[3]})")
        return k,int(A.size),'설계와 다름',int(n.sum()),collections.Counter((a[i],a[j] if j>=0 else '?') for i,j in zip(A[n][:200000],B[n][:200000])).most_common(4),' | '.join(g)
    return k,int(A.size),int(n.sum()),collections.Counter((a[i],a[j] if j>=0 else '?') for i,j in zip(A[n][:200000],B[n][:200000])).most_common(3)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    후=sys.argv[1:2]==['후']; T=sys.argv[2 if 후 else 1:] or '들밀밭 바람언덕 비버못 주막터 눈녹은못 고사리숲 얼음못 눈솔숲 꽃바위 호박밭 반딧불못 안개숲 온천단 꺼진굴 등대터 나룻배못 버섯둔덕 마른못 묻힌기둥 바람돌 골짜기샘 개미탑들 물마시는곳 이끼문 돌탑골 옛목장 개울목 금빛나무 나무꾼'.split()
    T=[t for t in T if os.path.exists(f'{H}/본/_{t}.npz') or print('없음',t)]
    with ProcessPoolExecutor(5) as e:
        for r in e.map(대,[(t,후) for t in T]): print(*r,flush=True)
