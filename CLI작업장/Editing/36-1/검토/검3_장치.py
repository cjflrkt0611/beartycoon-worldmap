"""정본 데이터팩의 좌표가 바뀐 칸 상자(둘레 4칸)에 드는지 + 바뀐 칸 둘레 40칸의 블록 엔티티·개체 저장 확인"""
import os,re,numpy as np,collections
from pathlib import Path
S=Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); BX={}
for n in(1,2,3,5,6,7,8,9): c=np.load(f'합_던{n}.npz')['c']; BX[n]=(c.min(0),c.max(0),set(map(tuple,c.tolist())))
num=r'(-?\d+(?:\.\d+)?)'; hit=collections.defaultdict(list)
for f in list((S/'datapacks').rglob('*.mcfunction'))+list((S/'datapacks').rglob('*.json')):
    t=f.read_text(encoding='utf8',errors='replace')
    for i,l in enumerate(t.splitlines()):
        for m in re.finditer(num+r'[ ,]+'+num+r'[ ,]+'+num,l):
            p=np.array([float(q) for q in m.groups()])
            for n,(a,b,s) in BX.items():
                if (p>=a-6).all() and (p<=b+6).all(): hit[n].append((str(f.relative_to(S/'datapacks')),i+1,l[:170],tuple(np.floor(p).astype(int)) in s))
for n in BX: 
    print('던',n,len(hit[n])); [print('   ',h) for h in hit[n][:14]]; print('   바뀐 칸을 가리킴',len([h for h in hit[n] if h[3]]),[h[:3] for h in hit[n] if h[3]][:12])
