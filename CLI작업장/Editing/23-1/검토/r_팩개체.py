"""(읽기만) 개체(여덟 곳 둘레 24), 데이터팩 던전 줄, 투어 지점 허공·철거 자리"""
import sys,struct,re,collections,gzip; from pathlib import Path
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Source')); import numpy as np,b31_io as io,b94_lib as L,importlib; C=importlib.import_module('12-13_공통')
B={1:(3627,3722,2435,2555),2:(4401,4475,3624,3705),3:(3754,3838,693,769),4:(1783,1858,4355,4426),5:(2867,2938,1295,1378),6:(508,595,2687,2778),7:(3009,3087,4285,4359),8:(2131,2202,2694,2755)}
for N,(x0,x1,z0,z1) in B.items():
    cnt=collections.Counter(); ex=[]
    for rx in range((x0-24)>>9,((x1+24)>>9)+1):
        for rz in range((z0-24)>>9,((z1+24)>>9)+1):
            f=L.AR.parent/f'entities/r.{rx}.{rz}.mca'
            if not f.exists() or not f.stat().st_size: continue
            raw=f.read_bytes()
            for i in range(1024):
                cx,cz=rx*32+i%32,rz*32+i//32
                if not(x0-24<=cx*16+15 and cx*16<=x1+24 and z0-24<=cz*16+15 and cz*16<=z1+24): continue
                p=io.payload(raw,i)
                if not p: continue
                r=io.parse(p)[1]
                if 'Entities' not in r: continue
                for e in r['Entities'][1][1]:
                    x,y,z=[struct.unpack('>d',v)[0] for v in e['Pos'][1][1]]
                    if x0-24<=x<=x1+25 and z0-24<=z<=z1+25: t=e['id'][1][10:]; cnt[t]+=1; ex.append((t,round(x),round(y),round(z)))
    print('개체',N,dict(cnt),[e for e in ex if any(t in e[0] for t in('frame','display','interaction','stand','marker','cart'))][:8])
D=L.AW/'datapacks'; pat=re.compile(r'dungeon|던전|왕묘|기계 무덤|기계왕|얼음 굴|저장고|별똥|뿌리 서고|밀수굴')
print('팩 목록',[p.name for p in D.iterdir()])
for p in sorted(D.rglob('*')):
    if p.is_file() and p.suffix in('.mcfunction','.json','.mcmeta','.txt'):
        for k,l in enumerate(p.read_text('utf8',errors='replace').splitlines(),1):
            m=pat.search(l)
            if m: print('팩',p.relative_to(D),k,l[max(0,m.start()-60):m.end()+80])
r=io.parse(gzip.decompress((L.AW/'level.dat').read_bytes()))[1]['Data'][1]; print('level.dat 팩',r.get('DataPacks'))
for q in sorted((L.AW/'data').rglob('*')):
    if q.is_file() and ('dungeon' in str(q).lower() or 'command_storage' in q.name): print('저장 데이터',q.relative_to(L.AW))
T=[]
for p in D.rglob('*.mcfunction'):
    for l in p.read_text('utf8').splitlines():
        for m in re.finditer(r'\b(?:tp|teleport) (?:@\S+ )?(-?\d[\d.]*) (-?\d[\d.]*) (-?\d[\d.]*)',l): T.append((p.relative_to(D).as_posix(),*map(float,m.groups())))
print('tp 줄',len(T),collections.Counter(t[0].split('/')[0] for t in T)); bad=[]
for f,x,y,z in T:
    X,Y,Z_=int(np.floor(x)),int(np.floor(y)),int(np.floor(z)); V=C.load_box(L.AR,X,X+1,Z_,Z_+1,-64,320)[:,0,0]; n=[io.REG.names[i] for i in V]
    g=next((k for k in range(0,40) if Y+64-1-k>=0 and not n[Y+64-1-k].endswith('air') and not C.PLANT(n[Y+64-1-k])),99); a=n[Y+64]; h=n[min(Y+65,383)]; ok=lambda s:s.endswith(('air','_carpet','torch','light')) or C.PLANT(s)
    near=[N for N,(a0,a1,c0,c1) in B.items() if a0<=X<=a1 and c0<=Z_<=c1]
    if g>2 or not ok(a) or not ok(h) or near: bad.append((f.split('/')[-1],X,Y,Z_,'밑 빈칸',g,a,h,'철거 자리' if near else '',near,n[Y+63]))
print('살필 투어 지점',len(bad))
for b in bad[:40]: print('  ',b)
