from 공 import *; import 상태검사 as SC, 읽기 as R, struct
b=(4856,5038,1862,2014,132,240)
SC.get=lambda w,q: R.load(R.CUR if q=='후' else BK,b); SC.org=lambda w:(b[0],b[4],b[2])
print(R.CUR==AR,R.CUR); o=SC.run('x')
for k,v in o.items(): print(' ',k,len(v),v[:12])
# 짐승
V,O=load(16); A,_=load(16,'전'); T=tabs(); N=names(); ED=AR.parent/'entities'/'r.9.3.mca'; raw=ED.read_bytes(); cnt=collections.Counter(); bad=[]
for i in range(1024):
    pl=io.payload(raw,i)
    if pl is None: continue
    E=io.parse(pl)[1].get('Entities')
    if not E: continue
    for g in E[1][1]:
        x,y,z=[struct.unpack('>d',q)[0] for q in g['Pos'][1][1]]; bx,by,bz=[int(np.floor(q)) for q in(x,y,z)]
        if BB[0]-10<=bx<BB[1]+10 and BB[2]-10<=bz<BB[3]+10:
            t=g['id'][1].split(':')[-1]; cnt[t]+=1; k=(by-O[1],bz-O[2],bx-O[0])
            if not T['pas'][V[k]] or not T['pas'][V[k[0]+1,k[1],k[2]]] : bad.append((t,round(x,1),round(y,2),round(z,1),N[V[k]],N[V[k[0]+1,k[1],k[2]]],'전',N[A[k]]))
print('짐승',cnt,'묻힘',len(bad)); [print('  ',q) for q in bad]
