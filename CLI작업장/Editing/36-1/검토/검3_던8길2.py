exec(open('검토/검3_공.py',encoding='utf8').read())
b=(1600,1920,4620,4960,-30,110); V=rdw(*b); O=(b[0],b[4],b[2]); w=걸(V,O); a,D=w.go((1731,63,4847),3.5,900000); e=끝칸(D,O,V.shape); print('문에서',len(D),'상자 끝',len(e),e[:3],'높이 분포',sorted(collections.Counter(int(k[2]//10*10) for k in D).items()))
s,E=w.go((1760,-9,4937),3.5,900000); print('밖에서',len(E),'문',E.get(a)); 
if a not in E:
    c=[k for k in D if k in E]; print('겹치는 칸',len(c)); X=np.array(list(D),float); 
    from scipy.spatial import cKDTree as T
    EA=np.array(list(E),float); d,i=T(EA).query(X); 
    seen=[]
    for j in np.argsort(d):
        if all(np.abs(X[j]-q).max()>6 for q in seen): seen.append(X[j]); print('  ',X[j],'|',EA[i[j]],round(d[j],1))
        if len(seen)>9: break
    # 난간·담장(1.5칸)이 막는지: 문을 넘어 물건 하나 무시할 때
else: p=w.path(a); print([(k[0],k[1],float(k[2])) for k in p[::max(1,len(p)//25)]])
