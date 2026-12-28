"""목록 합치기: 겹치면 멈춤"""
import numpy as np,glob
G={'고침_다리':sorted(glob.glob('합_고침_다리[0-9]*.npz'))+['합_고침다리끝.npz','합_고침_옛조각.npz'],'고침_절벽':['합_옛계단.npz','합_고침_계단줄.npz','합_절벽_나.npz','합_절벽_바.npz','합_고침_홈.npz'],'고침_흙길':sorted(glob.glob('합_고침_흙길[0-9].npz'))}
import sys
if len(sys.argv)>1: G={'고침_마무리':['합_고침_계단줄2.npz']+sorted(glob.glob('합_풀_*.npz'))}
for k,F in G.items():
    keys=[]; ix={}; C=[];B=[];A=[]
    for f in F:
        d=np.load(f,allow_pickle=True); m=np.array([ix.setdefault(s,len(ix)) for s in d['keys'].tolist()]) if len(d['keys']) else np.zeros(0,int); C.append(d['c']); B.append(m[d['b']]); A.append(m[d['a']])
    c,b,a=np.concatenate(C),np.concatenate(B),np.concatenate(A); u=len(np.unique(c,axis=0)); assert u==len(c),(k,len(c)-u); d0=np.load(F[0],allow_pickle=True); np.savez_compressed(f'합_{k}.npz',c=c.astype(d0['c'].dtype),b=b.astype(d0['b'].dtype),a=a.astype(d0['a'].dtype),keys=np.array(list(ix),dtype=d0['keys'].dtype if d0['keys'].dtype==object else None)); print(k,len(F),'개 →',len(c),'칸')
