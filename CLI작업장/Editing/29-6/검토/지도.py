"""전/후 열 지도(겉 블록·지면·높이·바이옴)와 위에서 본 음영 지도"""
from 공검 import *; from multiprocessing import Pool
BK2=WS/'백업/15-2/29-6_단풍색_전/region'
def src(w,f):
    if w=='후': return AR/f
    for d in(BK,BK2):
        if (d/f).exists(): return d/f
    return AR/f
def one(a):
    w,rx,rz=a; raw=src(w,f'r.{rx}.{rz}.mca').read_bytes(); S=np.zeros((512,512),np.int32); Tt=S.copy(); hs=np.zeros((512,512),np.int16); hg=hs.copy(); bi=hs.copy()
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        r=io.parse(p)[1]; v=io.chunk_volume(r); T_=C.tables(); s=np.s_[(i//32)*16:(i//32)*16+16,(i%32)*16:(i%32)*16+16]; na=~T_['air'][v]; h=np.where(na.any(0),383-np.argmax(na[::-1],0),0); S[s]=np.take_along_axis(v,h[None],0)[0]; hs[s]=h-64
        g=T_['ground'][v]; h=np.where(g.any(0),383-np.argmax(g[::-1],0),0); Tt[s]=np.take_along_axis(v,h[None],0)[0]; hg[s]=h-64; b=np.array(io.chunk_biomes(r)).reshape(96,4,4); bi[s]=np.take_along_axis(b.repeat(4,0).repeat(4,1).repeat(4,2),np.minimum(h+1,383)[None],0)[0]
    return a,S,Tt,hs,hg,bi,{int(q):io.REG.names[q] for q in np.unique(np.r_[S.ravel(),Tt.ravel()])},list(io.BIO.names)
if __name__=='__main__':
    t=time.time(); AA={'사막':(8,11,5,7),'바람':(8,10,2,4),'황혼':(3,6,1,4)}; J=[(w,x,z) for n,(a,b,c,d) in AA.items() for w in('전','후') for x in range(a,b+1) for z in range(c,d+1)]; O={(n,w):{} for n in AA for w in('전','후')}; G={};B={}
    with Pool(4) as P:
        for (w,rx,rz),S,Tt,hs,hg,bi,u,bn in P.imap_unordered(one,J):
            f=lambda q:(lambda uu,inv:np.array([G.setdefault(u[int(k)],len(G)) for k in uu])[inv].reshape(512,512))(*np.unique(q,return_inverse=True)); lb=np.array([B.setdefault(q,len(B)) for q in bn])
            for n,(a,b,c,d) in AA.items():
                if a<=rx<=b and c<=rz<=d and not (n=='바람' and rx<8):
                    o=O[n,w]; s=np.s_[(rz-c)*512:(rz-c)*512+512,(rx-a)*512:(rx-a)*512+512]; Z,X=(d-c+1)*512,(b-a+1)*512
                    for k,q in dict(sf=f(S),top=f(Tt),hs=hs,hg=hg,bio=lb[bi]).items(): o.setdefault(k,np.zeros((Z,X),np.int16))[s]=q
    for (n,w),o in O.items(): np.savez_compressed(HERE/f'지도_{n}_{w}.npz',**o,names=np.array(list(G)),bn=np.array(list(B)),o=np.array([AA[n][0]*512,AA[n][2]*512]))
    print(f'{time.time()-t:.0f}s')
