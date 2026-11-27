"""전수검사표.md + 검사결과.json 만들기."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ld, grp  # noqa

R = json.load(open(os.path.join(HERE, 'raw_all.json'), encoding='utf-8'))
R2 = json.load(open(os.path.join(HERE, 'raw2.json'), encoding='utf-8'))
B1 = json.load(open(os.path.join(HERE, 'b1.json'), encoding='utf-8'))
I = json.load(open(os.path.join(HERE, 'load_info.json'), encoding='utf-8'))
PK = os.path.join(ld.ED, '08-0_설치팩')
menu = {e['stem'] for e in json.load(open(os.path.join(PK, '이름표.json'), encoding='utf-8'))} | \
       {e['stem'] for e in json.load(open(os.path.join(PK, '목록.json'), encoding='utf-8'))}
names = {e['stem']: e['new'] for e in json.load(open(os.path.join(PK, '이름표.json'), encoding='utf-8'))}
OUT = os.path.join(ld.ROOT, 'review', 'claude', '12-0_전체검토', '건축')
PIC = 'review/claude/12-0_전체검토/건축/그림/'
NOLIGHT = {'경유 구조물', '역할 오브제', '영웅 석상', '옛왕국 경유 2배(10-2)', '옛왕국 흔적(10-2)'}
CHIM_OK = ('kitchen', 'smithy', 'powerplant', 'foundry', 'bath', 'winepress')
LAD_OK = {('bt_aka_h1_fisher', (-3, 0, -36)): '부두 끝 바깥 사다리(그림 확인, 문제 아님)',
          ('bt_vol_v2_shop_food', (7, 0, -10)): '안벽 끝에 붙음(그림 확인, 문제 아님)'}
TOWER = ('windmill', 'watertower', 'mooring', 'lookout', 'pagoda', 'wind_tower', 'pyr_', 'tower')
SEEN_PIC = {'bt_lob10_s7_z_row': '후보/bt_lob10_s7_z_row_사다리.png', 'bt_wind3_w10_library': '후보/bt_wind3_w10_library_사다리.png',
            'bt_vol_v2_shop_food': '후보/bt_vol_v2_shop_food_사다리.png', 'bt_aka_h1_fisher': '후보/bt_aka_h1_fisher_사다리.png',
            'bt_wind3_w19_granary': '후보/bt_wind3_w19_granary_계단창.png', 'bt_wind3_w5_smithy': '후보/bt_wind3_w5_smithy_문앞.png',
            'bt_mel_h3_l': '후보/bt_mel_h3_l_반칸틈.png', 'bt_lob10_s19_terrace': '후보/bt_lob10_s19_terrace_사다리.png',
            'bt_wind3_w3_shop_kite': '후보/bt_wind3_w3_shop_kite_계단창.png', 'bt_sp3_p2_trade': '후보/bt_sp3_p2_trade_계단창.png',
            'bt_sp3_p17_observatory': '후보/bt_sp3_p17_observatory_문앞.png', 'bt_vol_s1_house_blast': '후보/bt_vol_s1_house_blast_정문.png',
            'bt_lob10_town': '후보/bt_lob10_town_사다리못닿음.png', 'bt_lob7_entry_tower4': '후보/bt_lob7_entry_tower4_계단.png'}


def sheet(k):
    g = grp.group(k)
    sp = max(I[k]['size'][0], I[k]['size'][2])
    if I[k]['n'] > 40000 or sp > 75:
        return PIC + f'큰배치_{k}.png'
    safe = g.replace('(', '_').replace(')', '').replace('·', '_').replace(' ', '_')
    ks = [x for x in R if grp.group(x) == g and I[x]['n'] <= 40000 and max(I[x]['size'][0], I[x]['size'][2]) <= 75]
    ks.sort()
    if len(ks) > 24:
        return PIC + f'정면_{safe}_{ks.index(k) // 24 + 1}.png'
    return PIC + f'정면_{safe}.png'


rows = []
res = {}
for k in sorted(R, key=lambda k: (grp.village(k), k)):
    v = R[k]; v2 = R2.get(k, {}); c = v['check09']; o = v['오르기']
    g = grp.group(k); big = I[k]['n'] > 40000
    door, climb, misc, b3 = [], [], [], []
    severe = []
    if c.get('문문제'):
        door.append(f"문 통행 {c['문문제']}건(예 {c['문문제예'][0][0]} {c['문문제예'][0][1]})"); severe.append('문 통행 막힘')
    for d in v2.get('정문점프2', []):
        if d['점프하면닿음']:
            door.append(f"바깥문 {d['문']} 점프해야 닿음")
        elif not c.get('문문제'):
            door.append(f"바깥문 {d['문']} 바깥에서 못 닿음"); severe.append('문에 못 닿음')
    nb = [d for d in v.get('문앞2칸', [])]
    if nb:
        blk = [d for d in nb if not d['옆빠짐']]
        door.append(f"문 앞뒤 둘째 칸 막힘 {len(nb)}" + (f"(옆으로도 못 빠짐 {len(blk)})" if blk else ''))
    if c.get('다락문'):
        door.append(f"문 앞 뚜껑문 {c['다락문']}")
    if c.get('사다리'):
        climb.append(f"사다리 통행 {c['사다리']}")
    for a, lab in (('못닿는방', '못 오르는 위층 방'), ('사다리', '사다리 못 탐'), ('계단', '계단 꼭대기 못 닿음')):
        if o.get(a):
            climb.append(f"{lab} {len(o[a])}(예 {o[a][0][0]})"); severe.append(lab)
    gl = c.get('유리판') or {}
    if sum(gl.values()):
        misc.append('유리판 ' + '·'.join(f'{a}{b}' for a, b in gl.items()))
    if c.get('뜬블록'):
        misc.append(f"뜬 블록 {c['뜬블록']}")
    if c.get('반칸틈'):
        misc.append(f"반 칸 틈 {c['반칸틈']}")
    if c.get('어두운층') and g not in NOLIGHT:
        misc.append(f"어두운 층 {c['어두운층']}")
    ch = c.get('굴뚝', 0) or 0
    if ch > 1 and not any(t in k for t in CHIM_OK):
        misc.append(f"굴뚝 {ch}개")
    if c.get('창없는방') and g not in NOLIGHT:
        misc.append(f"창 없는 방 {c['창없는방']}")
    if c.get('비대칭면'):
        misc.append(f"대칭 면 창·문 어긋남 {c['비대칭면']}")
    if c.get('원형문제'):
        misc.append(f"원형 창 {len(c['원형문제'])}")
    for l in v2.get('사다리종류', []):
        if l['종류'] == '방 가운데 홀로 선 기둥':
            key = (k, tuple(l['사다리']))
            if key in LAD_OK:
                continue
            if any(t in k for t in TOWER) and not big:
                continue
            b3.append(f"사다리가 방 가운데 기둥에 매달림 {l['사다리']}(길이 {l['길이']})")
        elif l['종류'] == '받침 없음':
            b3.append(f"사다리 뒤 받침 없음 {l['사다리']}")
    for s in v.get('계단위치', []):
        if s.get('창가림'):
            b3.append(f"계단이 창 앞을 지남 {s['계단맨위']}")
        if s.get('벽에안붙음'):
            b3.append(f"계단이 벽에 안 붙고 방 가운데 {s['계단맨위']}")
    for u in v.get('위층바깥문', []):
        b3.append(f"위층 바깥문 발판 없음 {u['문']}")
    if v.get('층고낮음'):
        b3.append(f"층고 3칸 미만 {len(v['층고낮음'])}")
    if v.get('층고높음'):
        hs = v['층고높음']
        b3.append(f"층고 7칸 초과 {len(hs)}곳(최대 {max(h['층고중간'] for h in hs)}칸, 예 바닥 {hs[0]['바닥']})")
    if severe:
        grade = '문제'
    elif door or climb or misc or b3:
        grade = '보통'
    else:
        grade = '좋음'
    only_high = grade == '보통' and not (door or climb or misc) and all('층고 7칸 초과' in x for x in b3)
    W_, H_, L_ = I[k]['size']
    ev = sheet(k) + (f' ; {PIC}{SEEN_PIC[k]}' if k in SEEN_PIC else '')
    if big:
        misc.insert(0, '큰 배치: 문·유리판·사다리·오르기(방 빼고)만 검사')
    ent = dict(키=k, 묶음=grp.village(k), 이름=names.get(k, ''), 크기=[W_, L_, H_], 블록=I[k]['n'], 메뉴=k in menu, 문=door, 오르기=climb,
               기타=misc, B3=b3, 판정=grade, 층고만=only_high, 문제이유=severe, 근거=ev, 경로=I[k]['path'])
    res[k] = ent
    rows.append(ent)

# 마을 요약
summ = {}
for e in rows:
    s = summ.setdefault(e['묶음'], dict(건물=0, 좋음=0, 보통=0, 문제=0, 층고만보통=0))
    s['건물'] += 1; s[e['판정']] += 1; s['층고만보통'] += e['층고만']
for g, s in summ.items():
    b = B1.get(g, {})
    s['대표후보'] = [f"{x['키']}(높이 {x['높이배']}배·폭 {x['폭배']}배)" for x in b.get('대표후보', [])]
    s['가장높은'] = b.get('가장높은')
    s['반복쌍'] = [f"{p['쌍'][0]} ↔ {p['쌍'][1]}(바닥 겹침 {p['바닥겹침']}, 높이 맞음 {p['높이맞음']})" + (' 같음' if p['같음'] else ' 비슷')
                for p in b.get('반복쌍', [])]
    s['B1검사'] = b.get('B1검사')
json.dump(dict(마을요약=summ, 건물=res, 검사못함=[]), open(os.path.join(HERE, '검사결과.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

L = []
A = L.append
A('# 12-0 전체 검토 — 건축물 설계도 전수 검사표')
A('')
A('작성 2026-11-27, 읽기만(설계도·세계·생성기·설치팩 안 고침). 기계용 같은 내용: 스크래치 `agent2\\검사결과.json`.')
A('')
A(f'- 대상 {len(rows)}개: 설계도 폴더 `%APPDATA%\\.minecraft\\shader-instance-26.2\\config\\worldedit\\schematics` {sum(1 for e in rows if "schematics" in e["경로"])}개 + `CLI작업장/Editing/10-1/schem` 23개 + `10-2/schem` 19개(겹치는 이름 없음). 메뉴 칸은 설치팩 `목록.json`·`이름표.json`에 이름(stem)이 있는지.')
A('- 검사 도구: `review/claude/07-2_마을건축/check09.py`(문·유리판·사다리·뚜껑문·대칭·원형·반 칸 틈·어두운 층·뜬 블록·굴뚝·창 없는 방), `climbcheck.py`(위층 오르기)를 설계도 파일을 직접 읽어 돌림(읽기는 `schemlib.read_schem`과 같은 방식, 원점 = 설계도 Offset, y=0 = 땅 높이). 4만 칸 넘는 큰 배치는 check09가 문·유리판·사다리만, climbcheck은 6만 칸 넘으면 방 검사 생략.')
A('- 이번에 더한 검사(스크래치 `agent2\\work.py`·`work2.py`): 점프 없이 걷기(반 칸 이하 오르내림·계단·사다리만)로 바깥문에 닿는지, 문 앞뒤 둘째 칸, 위층 바깥문 발판, 사다리가 어디 붙었는지(바깥벽/안벽·모서리/탑 축/방 가운데 기둥), 실내 계단이 창 앞을 지나거나 벽에 안 붙었는지, 방 층고(바닥~천장 빈칸) 3 미만(살림 있는 방)·7 초과.')
A('- 판정: 고칠 곳 0 = 좋음 / 있지만 통행을 막지 않음 = 보통 / 통행이 막힘(문·위층에 못 감) = 문제. 어두운 층·창 없는 방은 경유 구조물·오브제·석상·옛왕국 흔적에서는 세지 않음(QUALITY_BAR "경유 구조물 빼고"). 굴뚝 2개↑는 부엌·대장간·발전소·주조·목욕·포도 압착은 허용.')
A('- "문제" 후보와 B3 후보는 그림을 열어 봤다(근거 칸 `후보/` 그림). 숫자만 보고 문제로 올린 것은 없다. 단, 유리판·반 칸 틈은 정면도로 겉모습만 봤고 게임 안 확인은 **미확인**.')
A('')
A('## 마을별 요약')
A('')
A('| 묶음 | 건물 | 좋음 | 보통(그중 층고 7 초과만) | 문제 | 대표 건물 후보(높이·폭이 묶음 중간값의 1.7배↑) | 가장 높은 건물 ÷ 둘째 | 평면·높이·실루엣 반복 쌍 |')
A('|---|---|---|---|---|---|---|---|')
for g, s in sorted(summ.items()):
    t = s['가장높은'] or {}
    rep = '; '.join(s['대표후보']) or ('**없음**' if s['B1검사'] else '(마을 아님)')
    pr = '; '.join(s['반복쌍']) or ('없음' if s['B1검사'] else '(비교 안 함)')
    A(f"| {g} | {s['건물']} | {s['좋음']} | {s['보통']}({s['층고만보통']}) | {s['문제']} | {rep} | {t.get('키', '')} {t.get('높이', '')}칸 ÷ {t.get('둘째높이', '')} = {t.get('배', '')} | {pr} |")
A('')
A('## 건물별 표')
A('')
A('| 파일 키 | 묶음 | 크기(동서×남북×높이) | 메뉴 | 문문제 | 사다리·오르기 | 유리판·뜬 블록·틈·어두운 층·굴뚝 등 | B3 이상 | 판정 | 근거(그림·좌표) |')
A('|---|---|---|---|---|---|---|---|---|---|')
for e in rows:
    j = lambda xs: '<br>'.join(xs) if xs else '0'
    A(f"| {e['키']} | {e['묶음']} | {e['크기'][0]}×{e['크기'][1]}×{e['크기'][2]} | {'있음' if e['메뉴'] else '없음'} | {j(e['문'])} | {j(e['오르기'])} | {j(e['기타'])} | {j(e['B3'])} | **{e['판정']}** | `{e['근거']}` |")
A('')
A('## 검사 못 함')
A('')
A('없음. 227개 모두 읽혔고 검사기 오류 0. 다만 큰 배치 13개(4만 칸↑: 시가지 배치·피라미드·폐허·수도원·은신처·오아시스·쌍둥이 신전·외부 온실)는 방 단위 검사(어두운 층·창 없는 방·대칭·층고)를 하지 않았다 — 건물 단위 설계도가 따로 있는 것은 그쪽 결과를 본다.')
open(os.path.join(OUT, '전수검사표.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(json.dumps(summ, ensure_ascii=False, indent=0)[:6000])
print([(e['키'], e['문제이유']) for e in rows if e['판정'] == '문제'])
print(sum(1 for e in rows if e['메뉴']), len(rows))
