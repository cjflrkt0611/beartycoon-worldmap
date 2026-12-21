"""22-1 독립검토 5: 상자 안에 남은 가루·자갈 목록 저장(읽기만)."""
import json
from pathlib import Path
HERE=Path(__file__).parent
R=json.load(open(HERE/'d2_결과.json',encoding='utf8'))
out=[]; seen=set()
for l in R['2_남은가루자갈']:
    for x,y,z,n,inb,below,above in l['예']:
        if (x,y,z) in seen: continue
        if inb or 'powder' in n:
            seen.add((x,y,z)); out.append(dict(x=x,y=y,z=z,블록=n,건물=l['이름'],밑=below,위=above))
json.dump(out,open(HERE/'남은가루자갈.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
import collections; print(len(out), collections.Counter((o['건물'],o['블록']) for o in out))
