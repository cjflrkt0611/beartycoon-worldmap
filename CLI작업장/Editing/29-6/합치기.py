"""시안들을 한 목록으로: 황혼(서끝→남끝→호수), 사막(사막→골짜기→비탈→마을), 바람(여섯 고원)"""
from 공용 import *; import importlib
def cmp_(f0,f1): a,b=np.load(f0),np.load(f1); A,V=ids(a['keys'])[a['v']],ids(b['keys'])[b['v']]; O=tuple(int(q) for q in b['o']); return A,V,O
def merge(G,parts):
    c=np.zeros((0,3),np.int32); b=a=np.zeros(0,np.int32)
    for n,p in parts:
        q=rdl(p) if isinstance(p,str) else diff(*cmp_(*p)); k0,k1=key(c),key(q[0]); m=np.isin(k0,k1); same=int(m.sum()); 
        if same: j=np.argsort(k1); t=j[np.searchsorted(k1,k0[m],sorter=j)]; print('  겹친 칸',n,same,'값 다름',int((q[2][t]!=a[m]).sum()),'x',c[m][:,0].min(),c[m][:,0].max(),'z',c[m][:,2].min(),c[m][:,2].max())
        c,b,a=np.r_[c[~m],q[0]],np.r_[b[~m],q[1]],np.r_[a[~m],q[2]]
    # 정본과 '전' 대조
    wrl(f'합_{G}.npz',c,b,a); print(G,'칸',len(c),{(int(x),int(z)) for x,z in np.unique(c[:,[0,2]]>>9,axis=0)})
G=sys.argv[1]
if G=='황혼': merge(G,[(n,(f'../29-2/지금_{n}.npz',f'../29-2/안_{n}.npz')) for n in('서끝','남끝','호수')])
if G=='사막': merge(G,[('사막','../29-5/안_사막.npz')]+[(n,(f'../29-1/지금_{n}.npz',f'../29-1/길_{n}.npz')) for n in('골짜기','비탈')]+[('마을',('../29-3/지금_마을.npz','../29-3/안_마을.npz'))])
if G=='바람': merge(G,[(n,(f'../29-4/지금_{n}.npz',f'../29-4/안_{n}.npz')) for n in('서','북서','북동','남동','남','가운데')])
