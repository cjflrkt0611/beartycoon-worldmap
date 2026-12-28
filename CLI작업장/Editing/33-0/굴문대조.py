from 길재기 import *; import glob
b=(4280,4500,1840,2080,-15,170); V=rdw(*b); O=(b[0],b[4],b[2])
def back(W,fs,key):
    W=W.copy(); n=0
    for f in fs:
        d=np.load(f,allow_pickle=True); K=np.asarray(ids(d['keys'])); c=d['c']-np.array(O); ok=((c>=0)&(c<[W.shape[2],W.shape[0],W.shape[1]])).all(1); W[c[ok,1],c[ok,2],c[ok,0]]=K[d[key][ok]]; n+=int(ok.sum())
    print('  되돌린 칸',n); return W
g=hmap(V,O); print('땅 높이 (4400,1960)',int(g[80,110]),'(4400,1920)',int(g[40,110]),'(4380,1990)',int(g[110,90]))
def go(W,t):
    W=W.copy(); W[names(W)=='cave_air']=AIR
    d=walk(W,(75-O[1],1958-O[2],4338-O[0]))[0]; m=(d>=0); hh=np.where(m.any(0),W.shape[0]-1-m[::-1].argmax(0)+O[1],-99); print(t,'닿는 칸',int(m.sum()),'가장 높이',int(hh.max()),'Y>120 닿는 열',int((hh>120).sum()),'동쪽 끝 x',int(np.nonzero(m.any((0,1)))[0].max()+O[0]),'남쪽 끝 z',int(np.nonzero(m.any((0,2)))[0].max()+O[2]))
go(V,'지금'); W=back(V,[f for f in glob.glob('합_틈메움_*.npz')+glob.glob('합_벽고침_*.npz')],'b'); go(W,'틈메움·벽고침 전')
W=back(W,['합_고침3_굴.npz','합_입구길1.npz','합_출구2손질.npz'],'b'); go(W,'33-0 입구길 전'); W=back(W,['../32-0/합_바람벽.npz'],'b'); go(W,'32-0 벽 전')
