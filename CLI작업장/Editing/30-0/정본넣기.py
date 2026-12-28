"""새리전 → 정본. 바탕 해시가 그대로일 때만. 정본넣기.py <항목> [write]"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import json,hashlib,shutil,struct,collections
G_=mod('G',WS/'Source/15-1_고침.py'); tag=sys.argv[1]; wr='write' in sys.argv; H=json.load(open('바탕해시.json')); AR=Path(L.AR); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); bk=WS/f'백업/15-1/{tag}_전'
if G_.game_on(): sys.exit('게임이 켜져 있어 쓰지 않음')
one=json.load(open('바탕해시_직전.json')); names=sorted(set(H)|set(one)); src=lambda n:Path('새리전')/n if n in H else Path('바탕리전')/n; prev={n:sha(Path('새리전_2차')/n if n in one else Path('바탕리전')/n) for n in names}; bad=[n for n in names if sha(AR/n)!=prev[n]]; print('바탕 다름',bad); assert set(bad)<={f'r.{q}.0.mca' for q in(6,7,8,9)}   # 북쪽 끝 물기둥 걷은 칸만 다름(목록 밖 0 확인함), 쓴 뒤 북끝.py 다시
for n in bad: prev[n]=sha(AR/n)
cl=[]; ent=[]; X0,NX,NZ=3400,2500,1500; D=np.load('계획_땅.npz')
if wr: G_.lock(tag,True)
try:
    for n in names:
        a,b=(AR/n).read_bytes(),src(n).read_bytes(); rx,rz=map(int,n.split('.')[1:3])
        cl+=[dict(x=(rx*32+i%32)*16,y=0,z=(rz*32+i//32)*16) for i in range(1024) if io.payload(a,i)!=io.payload(b,i)]
        if wr:
            (bk/'region').mkdir(parents=True,exist_ok=True); (bk/'region'/n).exists() or shutil.copy2(AR/n,bk/'region'); assert sha(bk/'region'/n)==prev[n]; t=AR/(n+'.tmp30'); shutil.copyfile(src(n),t); t.replace(AR/n); assert sha(AR/n)==sha(src(n))
        # 짐승: 새 땅 위로
        f=AR.parent/'entities'/n
        if not f.exists() or f.stat().st_size<8192: continue
        raw=f.read_bytes(); P={}
        for i in range(1024):
            q=io.payload(raw,i)
            if q is None: continue
            nm,root=io.parse(q); ch=False
            for g in (root['Entities'][1][1] if 'Entities' in root else []):
                pos=g['Pos'][1][1]; x,y,z=[struct.unpack('>d',c)[0] for c in pos]; xi,zi=int(np.floor(x))-X0,int(np.floor(z))
                if not(0<=xi<NX and 0<=zi<NZ and D['m'][zi,xi]): continue
                V=C.load_box(Path('새리전'),xi+X0,xi+X0+1,zi,zi+1,-60,250)[:,0,0]; N=[io.REG.names[k] for k in V.tolist()]; free=[k in('air','snow') or C.PLANT(k) for k in N]; k=int(D['H'][zi,xi])+61
                while not(free[k] and free[k+1]): k+=1
                pos[1]=struct.pack('>d',k-60+.2); ch=True; ent.append((str(g['id'][1]),int(x),round(y),k-60,int(z)))
            if ch: P[i]=io.serialize(nm,root)
        if P and wr: (bk/'entities').mkdir(parents=True,exist_ok=True); (bk/'entities'/n).exists() or shutil.copy2(f,bk/'entities'); io.write_region(f,raw,P)
finally:
    if wr: G_.lock(tag,False)
json.dump(cl,open(WS/f'QA/22-7/{tag}_청크.json','w')); print('리전',len(H),'바뀐 청크',len(cl),'짐승',ent,'씀' if wr else '보기만')
