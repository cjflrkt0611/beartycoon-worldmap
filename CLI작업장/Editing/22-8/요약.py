import json; from pathlib import Path
R=json.load(open(Path(__file__).resolve().parents[2]/'QA/22-8/건물재기.json',encoding='utf8'))
n=sum(r['문']['수'] for r in R); ok=sum(r['문']['정상'] for r in R); print('문',n,'정상',ok)
for r in R:
    if r['문']['문제']: print(' ',r['번호'],r['이름'],[(p['칸'],p['문제'],p['앞뒤']) for p in r['문']['문제']][:4],len(r['문']['문제']))
print('실내에 못 닿음(비율<.5):',[(r['번호'],r['이름'],r['실내']) for r in R if r['실내']['칸']>60 and r['실내']['닿음']<.5*r['실내']['칸']])
L=[(l['길이'],r['번호'],r['이름'],l['칸']) for r in R for l in r['사다리'] if l['길이']>=2]; L.sort(reverse=True); print('사다리',len(L),'8칸 넘음',sum(l[0]>8 for l in L),'12 넘음',sum(l[0]>12 for l in L)); print(L[:45])
print('받침없음',[(r['번호'],r['이름'],l['칸'],l['받침없음'],l['길이']) for r in R for l in r['사다리'] if l['받침없음']]); print('못 닿는 사다리',[(r['번호'],r['이름'],l['칸'],l['길이']) for r in R for l in r['사다리'] if not l['닿음'] and l['길이']>1])
F=[(r['번호'],r['이름'],f) for r in R for f in r['계단']]; print('계단 줄',len(F),'머리 낮음',[(a,b,f['칸'],f['단'],f['머리낮음']) for a,b,f in F if f['머리낮음']>1],'벽 안 붙음',sum(f['벽붙음']<.3 for *_,f in F))
print('위층 있는데 사다리만(실내 400칸↑):',[(r['번호'],r['이름'],r['실내']['닿음'],max(l['길이'] for l in r['사다리'])) for r in R if not r['계단'] and any(l['길이']>3 for l in r['사다리']) and r['실내']['닿음']>=400])
print('등 바닥 가운데:'); [print(' ',r['번호'],r['이름'],len(r['조명']['바닥가운데']),r['조명']['바닥가운데'][:2]) for r in R if len(r['조명']['바닥가운데'])>=1]
print('어두움 25%↑:',[(r['번호'],r['이름'],r['어두움']['칸'],r['어두움']['비율']) for r in R if r['어두움']['비율']>.25 and r['어두움']['칸']>30])
import collections; c=collections.Counter(); [c.update(r['조명']['갈래']) for r in R]; print(c); print('실내 등 하나당 바닥칸 적음(<12):',[(r['번호'],r['이름'],r['조명']['수'],r['조명']['실내칸당']) for r in R if r['조명']['실내칸당']<12 and r['조명']['수']>8])
