"""RPG팀·검수용 표: 마을 인원과 문화, 자리와 모습, 마을별 대사. python 표만들기.py"""
import json,pathlib,shutil,collections; from 카드 import G,M; from 마을표 import 마을,지역밖
O=pathlib.Path('../../../output/37-1_시범NPC'); (O/'스킨').mkdir(parents=True,exist_ok=True); (O/'그림').mkdir(exist_ok=True)
shutil.rmtree(O/'스킨'); shutil.rmtree(O/'그림'); (O/'스킨').mkdir(); (O/'그림').mkdir()
for k in M: shutil.copy2(f'스킨/{k}.png',O/'스킨'/f'{M[k]["이름"]}.png')
P=pathlib.Path('../../Preview/37-1')
for f in ['종족_줄세움','자리_종족','자리_떡밥넷']+[f'모습2_{i}' for i in range(1,7)]: shutil.copy2(P/f'{f}.png',O/'그림'/f'{f}.png')
C=collections.Counter(g['마을'] for g in G for _ in g['사람']); nm={m['이름'] for m in 마을}; order=[m['이름'] for m in 마을]+sorted({g['마을'] for g in G}-nm)
L=[f'# 마을 인원과 문화 (NPC {len(M)}명, 자리 {len(G)}곳)','','> 인원과 문화는 12/31 사용자가 채운 설정이다. 인원은 게임에 실제로 서 있는 우리 NPC 수이고 RPG팀 NPC는 세지 않았다. 땅은 마을이 아니라 마을을 품은 지역의 넓이를 어림으로 잰 값이고, 같은 지역의 두 마을(모락모락·재투성이, 그믐달·잠긴종)은 같은 값을 쓴다.','','## 마을 비교','','| 마을 | 컨셉 | 정한 인원 | 세운 NPC | 지역 땅(만㎡) | 100만㎡에 선 사람 | 잰 근거 |','|---|---|---|---|---|---|---|']
for m in 마을: L.append(f"| {m['이름']} | {m['컨셉']} | {m['인원']} | {C[m['이름']]} | {m['땅']} | {m['인원']/m['땅']*100:.0f} | {m['근거']} |")
L+=['','마을로 치지 않는 곳: '+', '.join(f'{k} {v}명' for k,v in C.items() if k not in nm)+'.','','## 문화와 땅','','| 마을 | 문화 | 대사에 넣은 기후와 지형 |','|---|---|---|']+[f"| {m['이름']} | {m['문화']} | {m['환경']} |" for m in 마을]
(O/'마을_인원과문화.md').write_text('\n'.join(L)+'\n',encoding='utf8')
L=['# NPC 자리·모습·대사','','- 좌표는 정본 세계의 발 높이. 앉은 사람은 앉는 면의 높이. 바라봄: 0 남, 90 서, 180 북, -90 동.','- 보기: `/function bt_npc:go/번호`, 차례로 보기: `/function bt_npc:next`','- 대사는 모두 초안이며 사용자가 검수한다. "고칠 말" 칸은 비워 두었다.']; names={'m_bittul':'핀치와 이야기함','m_hanadul':'토비와 이야기함','m_ssaegeun':'마르타 할머니와 이야기함'}
for v in order:
    q=[g for g in G if g['마을']==v]
    if not q: continue
    L+=['',f"## {v}"+('' if v in nm else ' (마을 밖)')]
    for g in q:
        two=len(g['사람'])>1; L+=['',f"### {g['번호']}. {g['자리']}",'']+[f"- **{M[k]['이름']}**: {M[k]['누구']}. {p[0]}, {p[1]}, {p[2]}, 바라봄 {p[3]}, 키 {M[k]['키']}배, {'얇은' if M[k]['slim'] else '보통'} 팔, 손에 {M[k]['손'].split(':')[1]}{', 앉음' if p[5] else ''}" for k,p in g['사람'].items()]
        if g['가리킴']: L.append('- 가리키는 곳: '+', '.join(f'{n}({d})' for n,_,_,d in g['가리킴']))
        L+=['','| 언제 | 대사 | 고칠 말 |','|---|---|---|']
        for b in g['말']:
            c=[names[t] for t in b['있음'] if t in names]
            L.append(f"| {b['때']}{'<br>조건: '+', '.join(c) if len(c)>1 else ''}{'<br>선물: '+b['선물'][1]+' '+str(b['선물'][2])+'개' if b.get('선물') else ''} | "+'<br>'.join((M[w]['이름']+': ' if two else '')+t for w,t in b['줄'])+' | |')
        L.append('| 혼잣말 | '+'<br>'.join(' / '.join((M[w]['이름']+': ' if two else '')+t for w,t in s) for s in g['혼잣말'])+' | |')
(O/'시범NPC_표.md').write_text('\n'.join(L)+'\n',encoding='utf8')
json.dump([dict(번호=g['번호'],마을=g['마을'],자리=g['자리'],사람=[dict(이름=M[k]['이름'],누구=M[k]['누구'],좌표=v[:3],바라봄=v[3],앉음=v[5],손=M[k]['손'],키=M[k]['키'],얇은팔=M[k]['slim']) for k,v in g['사람'].items()],말=[dict(때=b['때'],있음=b['있음'],없음=b['없음'],끝나면_기억=b['줌'],선물=b.get('선물'),줄=[[M[w]['이름'],t] for w,t in b['줄']]) for b in g['말']],혼잣말=[[[M[w]['이름'],t] for w,t in q] for q in g['혼잣말']]) for g in G],open(O/'시범NPC.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(M),len(G),C)
