import sys; sys.argv=['x']; exec(open('뜬것보기.py',encoding='utf8').read().split("if __name__")[0]); sys.path.insert(0,'../26-0'); from 공통 import *
# 맹그로브 밑
V=C.load_box(Path(L.AR),1888,1906,4713,4731,-20,5); N=np.array(io.REG.names); print({str(a):int(b) for a,b in zip(*np.unique(N[V],return_counts=True))}); T=C.tables(); i=[k for k,n in enumerate(N) if n=='mangrove_roots']; print('뿌리 식물?',[(bool(T['plant'][k]),bool(T['tree'][k]),bool(T['fluid'][k])) for k in i][:2])
R=[]
for f in glob.glob('뜬_*.npz'):
    d=np.load(f); k=np.array([s.split(':')[1].split('[')[0] for s in d['keys']]); c,v,l=d['c'],d['v'],d['k']
    if not len(l): continue
    s=np.flatnonzero(np.r_[True,l[1:]!=l[:-1]]); e=np.r_[s[1:],len(l)]
    for a,b in zip(s,e):
        n=collections.Counter(k[v[a:b]].tolist())
        if n['mangrove_log'] : continue
        R.append((f[2:-4],b-a,c[a:b].min(0).tolist(),c[a:b].max(0).tolist(),n))
print(len(R)); R.sort(key=lambda r:(r[0],-r[1])); q=0
for r in R:
    if r[0] in('1_5','2_5'): q+=1; 
    if r[0] in('1_5','2_5') and (r[1]<40): continue
    print(r[0],r[1],r[2],[b-a+1 for a,b in zip(r[2],r[3])],r[4].most_common(3))
print('엘프 두 리전',q,'작은 것',collections.Counter(tuple(x for x,_ in r[4].most_common(1)) for r in R if r[0] in('1_5','2_5') and r[1]<40))
