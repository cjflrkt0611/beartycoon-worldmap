"""여덟 곳 최종 목록 → 철거_목록.npz(p: x,y,z / 전·후 상태 번호, keys). 겉흙 풀림·덩굴·눈 마무리 포함. 읽기만"""
import sys,json,collections; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source')]
import numpy as np, b31_io as io, b94_lib as L, importlib; C=importlib.import_module('12-13_공통')
def ps(s):
    n,_,q=s.strip().partition('['); return io.REG.get(n,**dict(t.split('=') for t in q[:-1].split(','))) if q else io.REG.get(n)
PP=[];QA=[];QT=[]
for N in range(1,9):
    if N<8:
        d=np.load(WS/f'Editing/23-0/철거_{N}.npz'); g=np.array([ps(str(k)) for k in d['keys']]); A=g[d['A']]; T=g[d['T']]; P=g[d['P']]; M=d['M']; O=d['O']; o=d['o']
    else:
        c=json.load(open(WS/'Editing/16-0/소재다시/영묘던전_칸.json',encoding='utf8')); c=c['칸'] if isinstance(c,dict) else c; q=np.array([(t['x'],t['y']-80,t['z']) for t in c]); o=q.min(0)-20; hi=q.max(0)+21; o[1]=max(o[1],-63); hi[1]+=20
        A=C.load_box(L.AR,*[int(t) for t in(o[0],hi[0],o[2],hi[2],o[1],hi[1])]); mem={s:ps(s) for s in {t['전'] for t in c}}; T=A.copy(); ix=(q[:,1]-o[1],q[:,2]-o[2],q[:,0]-o[0]); T[ix]=[mem[t['전']] for t in c]; M=np.zeros(A.shape,bool); M[ix]=1
        last=np.array([ps(t['후']) for t in c]); w=A[ix]!=last; nm=np.array(io.REG.names); print(8,'칸',len(c),'지금≠기록',int(w.sum()),collections.Counter(zip(nm[last[w]].tolist(),nm[A[ix][w]].tolist())).most_common(8)); O=np.zeros(A.shape,bool); P=A
    nm=np.array(io.REG.names); ex={}
    # 기록 밖: 눌려 흙이 된 풀, 던전 돌에 자란 덩굴, 입구 계단 조각
    for y,z,x in np.argwhere(O):
        a,b=nm[P[y,z,x]],nm[A[y,z,x]]
        up=nm[T[y+1,z,x]] if y+1<T.shape[0] else 'air'
        if a=='grass_block' and b=='dirt' and (up.endswith('air') or C.PLANT(up) or up=='snow') and (A[max(y-1,0):y+3,max(z-1,0):z+2,max(x-1,0):x+2]!=T[max(y-1,0):y+3,max(z-1,0):z+2,max(x-1,0):x+2]).any(): ex[y,z,x]=P[y,z,x]
        elif b=='vine' and (A[y,max(z-1,0):z+2,max(x-1,0):x+2]!=T[y,max(z-1,0):z+2,max(x-1,0):x+2]).any(): ex[y,z,x]=P[y,z,x]
        elif N==6 and b in('mossy_stone_brick_stairs','air'): ex[y,z,x]=P[y,z,x]
    for k,v in ex.items(): T[k]=v
    # 눈: 되돌린 겉면에 둘레처럼 한 겹
    sn=0
    if N==3:
        S=io.REG.get('snow',layers='1'); GS=io.REG.get('grass_block',snowy='true')
        col=(A!=T).any(0); air=np.array([n.endswith('air') for n in nm])
        for z,x in np.argwhere(col):
            y=int(np.nonzero(~air[T[:,z,x]])[0].max())
            n=nm[T[y,z,x]]
            if n in('grass_block','stone','dirt','podzol','gravel','andesite','coarse_dirt','calcite','diorite') and y+1<T.shape[0]:
                T[y+1,z,x]=S; sn+=1
                if n=='grass_block': T[y,z,x]=GS
    dif=np.argwhere(A!=T); a=A[A!=T]; t=T[A!=T]; p=dif[:,[2,0,1]]+o
    print(N,'바꿀 칸',len(p),'상자',p.min(0),p.max(0),'마무리',len(ex),'눈',sn,'남는 것',collections.Counter(nm[t].tolist()).most_common(14))
    # 되돌린 뒤 남는 던전풍 재료·빈 굴
    bad=np.array([any(s in n for s in('deepslate_tile','deepslate_brick','blackstone','mud_brick','cut_copper','redstone','iron_door','lantern','chest','barrel','button','lever','pressure','bookshelf','sandstone_stairs','prismarine','bulb')) for n in nm]); r=np.argwhere(bad[T]); print('   남은 던전 재료',len(r),collections.Counter(nm[T[bad[T]]].tolist()).most_common(8),(r[:3][:,[2,0,1]]+o).tolist() if len(r) else '')
    PP.append(p);QA.append(a);QT.append(t)
    np.savez_compressed(WS/f'Editing/23-0/결과_{N}.npz',A=A,T=T,o=o,keys=np.array(io.REG.keys))
p=np.concatenate(PP); u=np.unique(p,axis=0); print('합',len(p),'겹침',len(p)-len(u)); np.savez_compressed(WS/'Editing/23-0/철거_목록.npz',c=p,b=np.concatenate(QA),a=np.concatenate(QT),keys=np.array(io.REG.keys))
