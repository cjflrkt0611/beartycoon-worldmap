"""방랑자무리_대사.md 다시 쓰기"""
from 카드 import G,M; from 방랑자 import 무리; from 방랑자자리 import 중심; import json
O=['# 방랑자무리 대사 (검수용, 39-0)','','누르면 머리 위에 뜨는 말풍선. 길잡이는 누를 때마다 첫인사와 길 → 다녀온 사람 → 가는 곳 차례로 돌아가며 말함(「」는 그 이야기의 주제). 혼잣말은 가끔 저절로 뜨는 말풍선.','']; last=0
for g in G:
    if g['마을']!='방랑자무리': continue
    if g['무리']!=last: last=g['무리']; m=무리[last-1]; x,z=m[4]; O+=[f'## {last}. {m[0]}'+(f' — 근처 던전: {m[1]} ({m[2]}단계)' if m[1] else ' — 던전 안내 없음(갈림길)')+f' · /tp {x} {중심[last][1]+1} {z}','']
    k=list(g['사람'])[0]; O.append(f'**{g["번호"]} {M[k]["이름"]}**'); O+=[f'- {b["때"]}: '+' / '.join(t for _,t in b['줄']) for b in g['말']]; O+=[f'- 「{q}」 '+' / '.join(a) for q,a in g.get('물음',[])]; O.append('- 혼잣말: '+' · '.join(' → '.join(f'{M[w]["이름"]} {t}' if len(b)>1 else t for w,t in b) for b in g['혼잣말'])); O.append('')
open('../../../output/37-1_시범NPC/방랑자무리_대사.md','w',encoding='utf8').write('\n'.join(O)); print(len(O))
