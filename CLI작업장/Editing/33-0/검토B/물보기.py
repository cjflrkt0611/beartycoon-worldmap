from 자동 import *
c,b,a=chg('바람벽'); na=names(a); w=na=='water'; q=c[w]; lv=np.array([io.REG.props[i].get('level','0') for i in a[w]]); print('새 물',len(q),q.min(0),q.max(0),cnt(lv)); r=collections.Counter(map(tuple,(q[:,[0,2]]//32*32).tolist())); print(r)
nb=names(b); w0=nb=='water'; print('없앤 물',int(w0.sum()),cnt(names(a[w0])), collections.Counter(map(tuple,(c[w0][:,[0,2]]//32*32).tolist())).most_common(20))
for (x0,x1,z0,z1,y0,y1) in ((4290,4350,1935,1990,-20,40),(5120,5160,2335,2395,110,145)):
    V,A,ch,I,aa=two('바람벽',x0,x1,z0,z1,y0,y1); O=(x0,y0,z0); nm=names(V)
    z=nm=='water'; p=np.argwhere(z); print('상자 물',len(p)); 
    for y in sorted(set(p[:,0])): 
        k=p[p[:,0]==y]; ls=collections.Counter(io.REG.props[V[tuple(t)]].get('level') for t in k); print('  y',y+y0,len(k),'x',k[:,2].min()+x0,k[:,2].max()+x0,'z',k[:,1].min()+z0,k[:,1].max()+z0,dict(ls),'새',int(ch[y][z[y]].sum()))
