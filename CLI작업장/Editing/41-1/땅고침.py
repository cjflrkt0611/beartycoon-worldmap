"""나뭇가지 울타리를 땅으로 읽은 열을 진짜 땅 높이로. _땅.npz → _땅2.npz (독립 검토 2번)"""
from 강 import *
q=dict(np.load('_땅.npz')); g=q['g'].astype(int).copy(); n=q['n'].astype('<U24'); b=q['built'].copy(); nm=np.array(io.REG.names+['?']).astype(str)
F_=np.char.endswith(n,'_fence'); tree=F_&(ND.uniform_filter(b.astype(np.float32),15)<.12); t=0
for k in ('가','나'):
    V=load(k); m=np.array(reg(k)); V=m[V]; B=BOX[k]; nm=np.array(io.REG.names+['?']).astype(str); so=~(TT['air']|TT['plant']|TT['tree']|TT['fluid'])[V]&~np.char.endswith(nm,'_fence')[V]
    H=len(V); top=H-1-np.argmax(so[::-1],0); nt=nm[np.take_along_axis(V,top[None],0)[0]]; w=np.s_[B[2]-Z0:B[3]-Z0,B[0]-X0:B[1]-X0]; e=tree[w]&(top+B[4]!=g[w]); e2=~b[w]&(top+B[4]<g[w]); print(k,'고친 열',int(e.sum()),'지은 것 아닌데 낮은 열',int(e2.sum())); e|=e2
    g[w]=np.where(e,top+B[4],g[w]); a=n[w]; a[e]=nt[e]; b[w]&=~e
q.update(g=g,n=n,built=b); np.savez_compressed('_땅2.npz',**q)
