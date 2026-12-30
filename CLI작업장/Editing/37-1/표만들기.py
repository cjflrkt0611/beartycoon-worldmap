import json,pathlib,shutil; from 카드 import G,M
O=pathlib.Path('../../../output/37-1_시범NPC'); (O/'스킨').mkdir(parents=True,exist_ok=True); (O/'그림').mkdir(exist_ok=True)
for k in M: shutil.copy2(f'스킨/{k}.png',O/'스킨'/f'{M[k]["이름"]}.png')
for f in ['모습_일곱명']+[f'자리_{i}' for i in range(1,7)]: shutil.copy2(f'../../Preview/37-1/{f}.png',O/'그림'/f'{f}.png')
L=['# 시범 NPC 일곱 명 (RPG팀에 줄 표)','','- 세계: 우르시온 맵 12/30 정본 좌표. y는 발이 닿는 높이이고, 앉은 사람은 앉는 면의 높이다.','- 바라봄: 0 남, 90 서, 180 북, -90 동.','- 스킨은 `스킨/`의 64×64 그림. 팔 모양은 표의 "얇은 팔/보통 팔"에 맞춘다.','- 혼잣말은 26칸 안에 사람이 있을 때 6~14초 쉬었다가 하나씩, 같은 말이 연달아 나오지 않게 고른다.','- 말풍선은 누를 때마다 다음 마디로 넘어가고, 그냥 두면 읽을 시간이 지난 뒤 넘어간다.','- 선물은 시범용 물건이다. 실제 물건은 RPG팀이 정한다.','','## 자리와 모습','','| 번호 | 이름 | 누구 | 자리 | 좌표 | 바라봄 | 모습 |','|---|---|---|---|---|---|---|']
for g in G:
    for k,(x,y,z,yaw,p,sit) in g['사람'].items(): m=M[k]; L.append(f"| {g['번호']} | {m['이름']} | {m['누구']} | {g['자리']} | {x}, {y}, {z} | {yaw} | {'앉음' if sit else '섬'}, 키 {m['키']}배, {'얇은' if m['slim'] else '보통'} 팔, 손에 {m['손'].split(':')[1]} |")
L+=['','## 대사']
names={'m_bittul':'비뚤이와 이야기함','m_hanadul':'하나둘과 이야기함','m_ssaegeun':'쌔근 할머니와 이야기함'}
for g in G:
    L+=['',f"### {g['번호']}. {g['자리']}",'','가리키는 곳: '+', '.join(f'{n}({d})' for n,_,_,d in g['가리킴']),'','| 언제 | 대사 |','|---|---|']
    for b in g['말']:
        c=[names[t] for t in b['있음'] if t in names]; two=len(g['사람'])>1
        L.append(f"| {b['때']}{'<br>조건: '+', '.join(c) if len(c)>1 else ''}{'<br>선물: '+b['선물'][1]+' '+str(b['선물'][2])+'개' if b.get('선물') else ''} | "+'<br>'.join((M[w]['이름']+': ' if two else '')+t for w,t in b['줄'])+' |')
    L.append('| 혼잣말 | '+'<br>'.join(' / '.join((M[w]['이름']+': ' if len(g['사람'])>1 else '')+t for w,t in q) for q in g['혼잣말'])+' |')
(O/'시범NPC_표.md').write_text('\n'.join(L)+'\n',encoding='utf8'); 
json.dump([dict(번호=g['번호'],자리=g['자리'],사람=[dict(이름=M[k]['이름'],좌표=v[:3],바라봄=v[3],고개=v[4],앉음=v[5],손=M[k]['손'],키=M[k]['키'],얇은팔=M[k]['slim']) for k,v in g['사람'].items()],말=[dict(때=b['때'],있음=b['있음'],없음=b['없음'],끝나면_기억=b['줌'],선물=b.get('선물'),줄=[[M[w]['이름'],t] for w,t in b['줄']]) for b in g['말']],혼잣말=[[[M[w]['이름'],t] for w,t in q] for q in g['혼잣말']]) for g in G],open(O/'시범NPC.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
