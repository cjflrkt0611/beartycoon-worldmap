# -*- coding: utf-8 -*-
"""정본에 남은 옛 지역 이름 찾기(읽기만). 데이터팩 글, 그리고 모든 차원의 region·entities 묶음 속 글(표지판·책·이름표)."""
import os,re,sys,zlib,gzip,struct,time
from pathlib import Path
from collections import Counter,defaultdict
W=Path(os.environ['APPDATA'])/'.minecraft/saves/BearTycoon_W07_건축배치'
K=['화끈불끈','잎새가 속삭이는','황혼의 숲','황혼의숲','겨울잠 설원','바람이 시작하는','쉬어가는 바람','쌍둥이 산','쌍둥이산','쌍둥이','물방울개울가','베른','꽃바람섬','달이 잠긴','황혼 숲']
B={k:k.encode() for k in K}
out=defaultdict(Counter); ex=defaultdict(list)
for f in (W/'datapacks').rglob('*'):
    if f.is_file() and f.suffix in('.mcfunction','.json','.mcmeta','.txt'):
        t=f.read_text(encoding='utf8',errors='replace')
        if '\\u' in t: t=re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m[1],16)),t)
        pk=f.relative_to(W/'datapacks').parts[0]
        for k in K:
            n=t.count(k)
            if n:
                out[pk][k]+=n
                if len(ex[pk,k])<3: i=t.find(k); ex[pk,k].append((f.relative_to(W/'datapacks').as_posix(),t[max(0,i-25):i+30].replace('\n',' ')))
t0=time.time(); nf=nc=bad=0; hits=[]
for f in sorted(W.rglob('*.mca')):
    if f.parent.name not in('region','entities') or f.stat().st_size<8192: continue
    nf+=1; d=f.read_bytes(); rx,rz=map(int,f.stem.split('.')[1:3])
    for i in range(1024):
        o=int.from_bytes(d[i*4:i*4+3],'big')*4096
        if not o: continue
        try:
            n=int.from_bytes(d[o:o+4],'big'); c=d[o+4]; r=d[o+5:o+4+n]; r=zlib.decompress(r) if c==2 else gzip.decompress(r) if c==1 else r; nc+=1
        except Exception: bad+=1; continue
        for k,b in B.items():
            j=r.find(b)
            if j>=0: hits.append((f.relative_to(W).as_posix(),(rx*32+i%32)*16,(rz*32+i//32)*16,k,r[max(0,j-60):j+60].decode('utf8','replace')))
for pk,c in out.items(): print(pk,dict(c))
for (pk,k),v in ex.items(): print('  ',pk,k,v)
print('리전',nf,'묶음',nc,'못 읽음',bad,'걸린 곳',len(hits),round(time.time()-t0),'초')
for h in hits[:60]: print(h)
