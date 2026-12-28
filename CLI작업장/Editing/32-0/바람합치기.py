"""여섯 고원 벽손질 목록과 폭포 굴 입구·출구 넷을 한 목록으로 → 합_바람벽.npz"""
from 도구 import *; t0=time.time()
pk=lambda c:(c[:,0].astype(np.int64)<<40)|(c[:,2].astype(np.int64)<<20)|(c[:,1].astype(np.int64)+512)
C_,B_,A_,O_=[],[],[],[]
for n in('서','남동','남','북서','북동','가운데'):
    d=np.load(f'벽손_바람{n}.npz'); k=ids(d['keys']); C_.append(d['c']); B_.append(k[d['b']]); A_.append(k[d['a']]); O_.append(np.where(k[d['a']]==AIR,0,1)); print(n,len(d['c']))
for n in('①입','①출','②입','②출'):
    d=np.load(f'_굴입구_{n}.npz'); k=ids(d['keys']); C_.append(d['c']); B_.append(k[d['b']]); A_.append(k[d['a']]); O_.append(np.full(len(d['c']),5)); print(n,len(d['c']))
c=np.concatenate(C_); b=np.concatenate(B_); a=np.concatenate(A_); o=np.concatenate(O_); p=pk(c)
# 정본 값: 벽 목록의 b(먼저), 없으면 굴 목록의 b
s=np.lexsort((o,p)); p,c,b,a,o=p[s],c[s],b[s],a[s],o[s]; first=np.r_[True,p[1:]!=p[:-1]]; last=np.r_[p[1:]!=p[:-1],True]
bb=b[first]; aa=a[last]; cc=c[last]; print('겹친 칸',len(p)-len(cc)); q=bb!=aa; cc,bb,aa=cc[q],bb[q],aa[q]
# 정본과 b 가 같은지 다시 확인
bad=0; 
for rx in np.unique(cc[:,0]>>9):
    for rz in np.unique(cc[:,2]>>9):
        m=((cc[:,0]>>9)==rx)&((cc[:,2]>>9)==rz)
        if not m.any(): continue
        g=cc[m]; lo=g.min(0); hi=g.max(0)+1; V=rdw(lo[0],hi[0],lo[2],hi[2],lo[1],hi[1]); v=V[g[:,1]-lo[1],g[:,2]-lo[2],g[:,0]-lo[0]]; w=v!=bb[m]; bad+=int(w.sum())
        if w.any(): print((rx,rz),'다름',int(w.sum()),collections.Counter(zip([nx(q) for q in v[w]],[nx(q) for q in bb[m][w]])).most_common(3))
        del V
u,i=np.unique(np.r_[bb,aa],return_inverse=True); n=len(cc); np.savez_compressed('합_바람벽.npz',c=cc.astype(np.int32),b=i[:n].astype(np.int32),a=i[n:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
print('바뀐 칸',n,'정본과 b 다름',bad,'인공 바뀜',int((TT['art'][bb]|TT['art'][aa]).sum()),'물 바뀜',int((TT['fluid'][bb]!=TT['fluid'][aa]).sum()),round(time.time()-t0,1))
q=TT['art'][bb]|TT['art'][aa]; print(collections.Counter(zip([nx(j) for j in bb[q]],[nx(j) for j in aa[q]])).most_common(12))
