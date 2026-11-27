"""11-2_확인세계.py 를 복사해 12-0_확인세계32.py 를 만든다(바꾼 곳만 치환). python -I -X utf8 Editing/12-0/mk32.py"""
s = open('Source/11-2_확인세계.py', encoding='utf-8').read()


def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a, s.count(a))
    s = s.replace(a, b)


rep('r"""11-2 건축물 확인용 세계 통합31차 (A→B 003 ③).',
    'r"""12-0 건축물 확인용 세계 통합32차 = 11-2(31차) 스크립트 복사 + 구역(바닥 색·이름 표지판·입구·구역 시작 이동) + 레아루카리아(원본 세이브 리전 복사).\n'
    '뺀 것(12-0 결정 11/27): 바람 수도원(범위 밖), 로비 시가지 5차(C3-A), 쌍둥이 신전(C7-B). 옛 바람 20은 남김(C2-B).\n아래는 31차 설명.')

HEAD = r'''OUTJ = os.path.join(ROOT, 'CLI작업장', 'Editing', '12-0')
XOFF = -1400   # 전시장을 서쪽으로 밀어 레아루카리아 리전(x 0–1023, z 512–1535)과 겹치지 않게
EXCL = {'wind_monastery_ground': '바람 수도원(범위 밖)', 'wind_monastery': '바람 수도원', 'lob5_town': '로비 시가지 5차(C3-A 폐기)',
        'az_twin_temple': '쌍둥이 신전(C7-B 대사원 대기)'}
RAYA_SRC = os.path.join(ROOT, 'output', '세이브보관', '마술학원_가져오기용')   # 12-0 O1-A(11/27): saves 밖 보관 폴더로 옮김
RAYA_REG = ['r.0.1.mca', 'r.1.1.mca', 'r.0.2.mca', 'r.1.2.mca']
RAYA_TP = (669, 98, 916, -1.6, 0.0)   # 07-0C 스크린샷 자리(세이브 좌표 그대로)
ZONES = [('로비', 'light_gray_concrete'), ('화산', 'red_terracotta'), ('바다', 'light_blue_terracotta'), ('스팀', 'orange_terracotta'),
         ('바람(옛 판·교체 예정)', 'cyan_terracotta'), ('아즈텍', 'yellow_terracotta'), ('엘프', 'lime_terracotta'), ('사막', 'smooth_sandstone'),
         ('경유 구조물', 'brown_terracotta'), ('옛 왕국', 'purple_terracotta'), ('오브제', 'pink_terracotta'), ('큰 건축물', 'white_terracotta')]


def zone_of(g):
    for kw, z in (('큰 건축물', '큰 건축물'), ('스팀', '스팀'), ('아즈텍', '아즈텍'), ('옛 왕국', '옛 왕국'), ('바람마을', '바람(옛 판·교체 예정)'),
                  ('동상', '로비'), ('로비', '로비'), ('마굿간', '로비'), ('화산', '화산'), ('아칼라', '바다'), ('멜레멜레', '바다'), ('엘프', '엘프'),
                  ('사막', '사막'), ('도적', '사막'), ('경유', '경유 구조물'), ('오브제', '오브제')):
        if kw in g:
            return z
    raise SystemExit('구역 모름: ' + g)'''
rep("OUTJ = os.path.join(ROOT, 'CLI작업장', 'Editing', '11-2')", HEAD)

rep("GROUPS.append(('__큰', [(k, t, SCH) for k, t in big_keys]))", r'''dropped = []
for gi, (g, ds) in enumerate(GROUPS):
    dropped += [d[0] for d in ds if d[0] in EXCL]
    GROUPS[gi] = (g, [d for d in ds if d[0] not in EXCL])
dropped += [k for k, t in big_keys if k in EXCL]
big_keys = [(k, t) for k, t in big_keys if k not in EXCL]
zn = [z for z, _ in ZONES]
GROUPS = sorted([g for g in GROUPS if g[1]], key=lambda g: zn.index(zone_of(g[0])))
GROUPS.append(('__큰', [(k, t, SCH) for k, t in big_keys]))''')
rep("    it['ox'] += 16; it['oz'] += 16", "    it['ox'] += 16 + XOFF; it['oz'] += 16")
rep("    print('구조물', len(items), '범위', (minx, minz, maxx, maxz), Counter(it['group'] for it in items))",
    "    print('구조물', len(items), '범위', (minx, minz, maxx, maxz), '뺀 것', dropped, Counter(zone_of(it['group']) for it in items))")
rep("struct.pack('>3i', 8, GY, -6)", "struct.pack('>3i', minx + 8, GY, minz + 20)")
rep("if PLAN:", "minx -= 24   # 구역 입구 문·길(서쪽 12칸)이 강제 불러오기 범위에 들게\nif PLAN:")
rep("DP = os.path.join(W, 'datapacks', NS)", r'''import shutil
for sub in ('region', 'entities', 'poi'):
    os.makedirs(os.path.join(W, 'dimensions', 'minecraft', 'overworld', sub), exist_ok=True)
    for rf in RAYA_REG:
        sp = os.path.join(RAYA_SRC, 'dimensions', 'minecraft', 'overworld', sub, rf)
        if os.path.exists(sp):
            shutil.copy2(sp, os.path.join(W, 'dimensions', 'minecraft', 'overworld', sub, rf))
DP = os.path.join(W, 'datapacks', NS)''')

ZONE = r'''# ---- 구역: 바닥 색(지면 한 층), 입구 문(돌기둥 2 + 색 들보), 이름 표지판, 구역 시작 이동 ----
TF = 'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[%sf,%sf,%sf]}'
zfloor, zgate, zsign, ztp, zinfo = [], [], [], {}, []
for zname, zblock in ZONES:
    zi = [it for it in items if zone_of(it['group']) == zname]
    if not zi:
        continue
    zx0 = min(it['ox'] + it['mn'][0] for it in zi) - 6; zx1 = max(it['ox'] + it['mx'][0] for it in zi) + 6
    zz0 = min(it['oz'] + it['mn'][2] for it in zi) - 6; zz1 = max(it['oz'] + it['mx'][2] for it in zi) + 6
    for xa in range(zx0, zx1 + 1, 128):
        for za in range(zz0, zz1 + 1, 128):
            zfloor.append(f'fill {xa} {GY - 1} {za} {min(xa + 127, zx1)} {GY - 1} {min(za + 127, zz1)} {zblock}')
    gx, gz = zx0 - 2, zz0 + 12
    zgate += [f'fill {gx - 10} {GY - 1} {gz - 2} {zx0} {GY - 1} {gz + 2} smooth_stone',
              f'fill {gx} {GY} {gz - 3} {gx} {GY + 5} {gz - 3} stone_bricks', f'fill {gx} {GY} {gz + 3} {gx} {GY + 5} {gz + 3} stone_bricks',
              f'fill {gx} {GY + 6} {gz - 3} {gx} {GY + 6} {gz + 3} {zblock}',
              f'setblock {gx} {GY + 5} {gz - 2} lantern[hanging=true]', f'setblock {gx} {GY + 5} {gz + 2} lantern[hanging=true]']
    zsign.append(f'summon text_display {gx - 1} {GY + 9} {gz} {{billboard:"center",tags:["bt_label"],text:{J(zname + " 구역 · " + str(len(zi)) + "채")},'
                 f'background:-1442840576,{TF % (5, 5, 5)}}}')
    ztp[zname] = (gx - 9, GY, gz, -90.0, 0.0)
    zinfo.append(dict(구역=zname, 바닥=zblock, 건물수=len(zi), 범위=[zx0, zz0, zx1, zz1], 입구=[gx, GY, gz], 순간이동=list(ztp[zname][:3])))
# 레아루카리아: 원본 세이브 좌표 그대로(리전 복사). 표지판만 세움
zsign.append(f'summon text_display {RAYA_TP[0]} {RAYA_TP[1] + 6} {RAYA_TP[2] + 8} {{billboard:"center",tags:["bt_label"],'
             f'text:{J("레아루카리아(마술학원) 구역 · 원본 세이브 블록 그대로")},background:-1442840576,{TF % (4, 4, 4)}}}')
ztp['레아루카리아'] = RAYA_TP
zinfo.append(dict(구역='레아루카리아', 바닥='(원본 지형 그대로)', 건물수=1, 범위=[0, 512, 1023, 1535], 입구=list(RAYA_TP[:3]), 순간이동=list(RAYA_TP[:3])))

bases = [it for it in items if it['key'] == 'sp_p11_base']'''
rep("bases = [it for it in items if it['key'] == 'sp_p11_base']", ZONE)
rep("fn('load', [", "fl_add.append(f'forceload add {RAYA_TP[0]} {RAYA_TP[2] + 8}'); fl_rem.append(f'forceload remove {RAYA_TP[0]} {RAYA_TP[2] + 8}')\nfn('load', [")
rep("          {'text': '\\n'}, btn('낮 고정',",
    "          {'text': '\\n구역 입구: ', 'color': 'gold'},\n"
    "          *sum([[btn(z, f'/tp @s {p[0]} {p[1]} {p[2]} {p[3]} {p[4]}', 'light_purple', f'{z} 구역 입구로'), SP] for z, p in ztp.items()], []),\n"
    "          {'text': '\\n'}, btn('낮 고정',")
rep("fn('build2', [*water, *place, 'kill @e[type=text_display,tag=bt_label]', *labels, *fl_rem,",
    "fn('build2', [*zfloor, *water, *place, *zgate, 'kill @e[type=text_display,tag=bt_label]', *labels, *zsign, *fl_rem,")
rep("json.dump(dict(세이브=W, 범위=[minx, minz, maxx, maxz], 강제불러오기명령=len(fl_add), 구조물=summary),",
    "json.dump(dict(세이브=W, 범위=[minx, minz, maxx, maxz], 강제불러오기명령=len(fl_add), 뺀것={k: EXCL[k] for k in dropped}, 구역=zinfo, 구조물=summary),")
open('Source/12-0_확인세계32.py', 'w', encoding='utf-8').write(s)
print('ok')
