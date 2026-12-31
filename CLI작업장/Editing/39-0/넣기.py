"""앞마당.json·길목.json 을 세계에 쓰고 닭 8마리를 닭장에 둠. python 넣기.py <세계 폴더 또는 '정본'> <plan|write>"""
import sys,json,struct,importlib.util,pathlib,shutil,os,random
sys.argv,av=[sys.argv[0]],sys.argv; H=pathlib.Path(__file__).resolve().parent; sp=importlib.util.spec_from_file_location('고침',H.parents[1]/'Source/15-1_고침.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T); io=T.io; 정=av[1]=='정본'
if not 정: T.L.AR=pathlib.Path(av[1])/'dimensions/minecraft/overworld/region'; T.game_on=lambda:False; T.lock=lambda *a:None
TAG='39-0_마당길목' if 정 else '39-0_시험'; F=json.load(open(H/'앞마당.json',encoding='utf8'))+json.load(open(H/'길목.json',encoding='utf8')); r=T.apply(F,TAG,av[2]); print({k:(v if not isinstance(v,list) or len(v)<9 else len(v)) for k,v in r.items() if k!='다름'},'다름',len(r['다름']),r['다름'][:3])
# 닭
i4=lambda n:(3,struct.pack('>i',n)); d8=lambda v:struct.pack('>d',v); by={}; ED=pathlib.Path(T.L.AR).parent/'entities'
for q in json.load(open(H/'앞마당_자리.json',encoding='utf8')):
    if q['것']!='닭장': continue
    for n,(u,w) in enumerate(((1,2),(2,2.6))):
        for _ in range(q['돌림']): u,w=-w,u
        by.setdefault((int(q['x']+u)>>4,int(q['z']+w)>>4),[]).append((q['x']+u+.5,q['y'],q['z']+w+.5,n))
print('닭',sum(map(len,by.values())),[(c,[p[:3] for p in L]) for c,L in by.items()])
if av[2]=='write':
    RG={}
    for c,L in by.items(): RG.setdefault((c[0]>>5,c[1]>>5),{})[c]=L
    if T.game_on(): sys.exit('게임이 켜져 있음')
    T.lock(TAG+' 닭',True)
    try:
        for (a,b),C in RG.items():
            f=ED/f'r.{a}.{b}.mca'; raw=f.read_bytes(); P={}; miss=[]
            bk=T.WS/f'백업/15-1/{TAG}_전/entities'; bk.mkdir(parents=True,exist_ok=True); (bk/f.name).exists() or shutil.copy2(f,bk)
            for (cx,cz),L in C.items():
                i=(cz&31)*32+(cx&31); pl=io.payload(raw,i)
                if pl is None:   # 엔티티 조각이 없으면 옆 조각 꼴로 새로 만듦
                    miss.append((cx,cz)); nm,ro=next(io.parse(q) for q in(io.payload(raw,k) for k in range(1024)) if q); root={'DataVersion':ro['DataVersion'],'Position':(11,struct.pack('>2i',cx,cz)),'Entities':(9,(10,[]))}
                else: nm,root=io.parse(pl)
                et,arr=root['Entities'][1]; arr=[e for e in arr if 'bt_hen' not in list(e.get('Tags',(9,(8,[])))[1][1])] if et==10 else []
                for x,y,z,n in L:
                    rd=random.Random(f'{x},{z}'); arr.append({'id':(8,'minecraft:chicken'),'Pos':(9,(6,[d8(x),d8(float(y)),d8(z)])),'Rotation':(9,(5,[struct.pack('>f',rd.random()*360),struct.pack('>f',0.)])),'UUID':(11,struct.pack('>4i',*[rd.randrange(-2**31,2**31) for _ in range(4)])),'Tags':(9,(8,['bt_hen'])),'PersistenceRequired':(1,b'\x01'),'EggLayTime':i4(2**31-1)})
                root['Entities']=(9,(10,arr)); P[i]=io.serialize(nm,root)
            print(f.name,'닭 넣은 조각',len(P),'엔티티 조각 없음',miss); R2=bytearray(raw); [R2.__setitem__(slice(i*4,i*4+4),b'\x00\x00\x02\x01') for i in P if not int.from_bytes(raw[i*4:i*4+4],'big')]; P and io.write_region(f,bytes(R2),P)
    finally: T.lock(TAG+' 닭',False)
