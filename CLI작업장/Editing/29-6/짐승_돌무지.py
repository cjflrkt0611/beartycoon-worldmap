"""29-6: 돋운 땅 속에 묻힌 짐승을 땅 위로. 짐승.py plan|write (정본 entities)"""
from 공용 import *; import shutil,struct; md=sys.argv[1]; ED_=AR.parent/'entities' if (AR.parent/'entities').exists() else None; print(ED_); sys.path.insert(0,'../../Source')
PAS_=lambda n,p:n in('air','cave_air','water','lantern') or n in TB.FLO or n.endswith('_carpet')
c,_,_=rdl('../29-7/합_돌무지.npz'); c2,_,_=rdl('../29-7/고침_돌무지.npz'); rs=sorted({(int(a),int(b)) for q in(c,c2) for a,b in set(zip((q[:,0]>>9).tolist(),(q[:,2]>>9).tolist()))}); BK_=Path('../../백업/15-1/29-7_짐승_전'); tot=mv=0; full_=None
for rx,rz in rs:
    f=ED_/f'r.{rx}.{rz}.mca'
    if not f.exists() or f.stat().st_size<8192: continue
    raw=f.read_bytes(); P={}
    for i in range(1024):
        pl=io.payload(raw,i)
        if pl is None: continue
        nm,root=io.parse(pl); E=root.get('Entities'); 
        if not E: continue
        L_=E[1][1]; ch=False
        for g in L_:
            tot+=1; pos=g['Pos'][1][1]; x,y,z=[struct.unpack('>d',q)[0] for q in pos]
            if not 'rabbit' in str(g['id'][1]): continue
            bx,by,bz=int(np.floor(x)),int(np.floor(y)),int(np.floor(z)); V=C.load_box(AR,bx,bx+1,bz,bz+1,-40,310)[:,0,0]; T=[PAS_(io.REG.names[q],0) for q in V.tolist()]; k=by+40
            if T[k]: continue
            while not(T[k] and T[k+1]): k+=1
            print(' ',g['id'][1],(bx,by,bz),'→',k-40); pos[1]=struct.pack('>d',k-40+.05); mv+=1; ch=True
        if ch: P[i]=io.serialize(nm,root)
    if P and md=='write':
        BK_.mkdir(parents=True,exist_ok=True); b=BK_/f.name
        if not b.exists(): shutil.copy2(f,b)
        io.write_region(f,raw,P)
print('짐승',tot,'옮김',mv,md)
