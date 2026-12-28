from 길재기 import *
k=sys.argv[1]
if k=='1':
    b=(4290,4440,1900,2020,55,150); V=rdw(*b); O=(b[0],b[4],b[2])
    for e in((4400,None,1960),(4400,None,1920),(4380,None,1990)): route(V,O,(4338,74,1958),e)
else:
    b=(5380,5490,2200,2330,-20,170); V=rdw(*b); O=(b[0],b[4],b[2]); d=np.load('../32-0/합_출구2손질.npz'); c=d['c']-np.array(O); K=ids(d['keys']); ok=((c>=0)&(c<[V.shape[2],V.shape[0],V.shape[1]])).all(1); print('손질 목록 상자 안',ok.mean())
    for t in('지금','손질 뒤'):
        print(t); route(V,O,(5438,34,2258),(5438,None,2310)); route(V,O,(5438,34,2258),(5420,None,2225))
        if t=='지금': V[c[ok,1],c[ok,2],c[ok,0]]=K[d['a'][ok]]
