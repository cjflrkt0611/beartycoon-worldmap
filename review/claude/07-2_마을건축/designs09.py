"""09-1 전체 설계도 목록: WorldEdit 설계도 bt_<key>.schem 과 생성기 함수를 잇는다.

ALL = [(묶음, key, 제목, 함수)] — 확인용 세계(make_showcase2 '통합')와 같은 구성 + 엘프 묶음.
설계도 폴더에 있는데 여기 없는 것(사용자 원본 세이브 wind_monastery·_자작3차 등)은 다시 만들지 않는다.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))


def groups():
    import make as waymake
    import volcano2, steampunk2, lobby6, waystone2, lobby10, lobby11, lobby_entry4, steam3
    import wind3, wind_ground, desert3, desert2, desert_camp3, desert_pyr4, hero_statue, island_houses, ruins8, emblem_set
    import elf
    import way3
    import maya
    import wind_sky
    import wind_village
    import wind_village2
    import wind_nomad
    import central
    import snow_lodge
    import village_props
    G = [
        ('경유 구조물', [(k, t, f) for k, t, f in waymake.DESIGNS] + list(waystone2.DESIGNS) + list(way3.DESIGNS)),   # 15-0(12/07): 무너진 봉화탑
        ('화산', list(volcano2.DESIGNS)),
        ('스팀', list(steam3.DESIGNS) + [d for d in steampunk2.DESIGNS if d[0] == 'sp_p11_base']),
        ('로비', [d for d in lobby10.DESIGNS if d[0].startswith(('lob10_s', 'lob10_h', 'lob10_town'))] + list(lobby11.DESIGNS)
         + [d for d in lobby6.DESIGNS if d[0] in ('lob6_stable', 'lob6_terraced_wheat')] + list(lobby_entry4.DESIGNS)),
        # 14-1(12/04): 옛 바람 부탄 양식(wind3·wind_ground)은 폐기
        ('사막', list(desert3.DESIGNS) + [d for d in desert2.DESIGNS if d[0].startswith('des_c')] + list(desert_camp3.DESIGNS)
         + list(desert_pyr4.DESIGNS)),
        ('오브제', list(hero_statue.DESIGNS)),
        ('바다', list(island_houses.DESIGNS)),
        ('유적', list(ruins8.DESIGNS)),
        ('오브제(특수)', list(emblem_set.DESIGNS)),
        ('엘프', list(elf.DESIGNS)),
        ('바람(마야)', [d for d in maya.DESIGNS if d[0] != 'maya_great_temple'] + list(wind_sky.DESIGNS) + list(wind_village.DESIGNS) + list(wind_village2.DESIGNS) + list(wind_nomad.DESIGNS)),   # 14-2: 유목 천막 셋   # 14-1: 대신전 → 하늘 신전
        ('설원', list(wind_sky.SNOW_DESIGNS)),
        ('가운데 들', list(central.DESIGNS)),   # 15-0(12/07): 가운데 들 소재 8종(+샘 색 셋)
        ('설원 산장', list(snow_lodge.DESIGNS)),   # 22-0(12/21): 겨울잠 설원 설산 다섯 채
        ('마을 소품', list(village_props.DESIGNS)),   # 22-2(12/21): 마을 생활 소품 10가지
    ]
    # 14-3(12/05 사용자 "바람마을 건축물들을 유목민 천막 스타일로 교체해줘"): 바람 마을 23종을 같은 키의 천막 양식으로(메뉴 번호 그대로). 석상(maya_condor)은 시안 고른 뒤
    import wind_tents
    G = [(g, [(k, *wind_tents.DESIGNS_BY_KEY[k]) if k in wind_tents.DESIGNS_BY_KEY else (k, t, f) for (k, t, f) in ds]) for g, ds in G]
    # 14-3(12/06 사용자 "바람보석 원판으로 해줘"): 석상 자리(maya_condor, 메뉴 b250)를 W2 바람 보석 원판으로. 1.7배는 pipe09 SCALE 그대로
    import wind_symbol
    G = [(g, [(k, '바람 보석 원판', wind_symbol.w_wind_jewel) if k == 'maya_condor' else (k, t, f) for (k, t, f) in ds]) for g, ds in G]
    # 로비 시가지 10차도 11차처럼 놓이는 건물마다 규칙(굴뚝·대칭·계단·창·통행)
    import lobby5 as L5

    def town10_rules(seed=506, HALF=128):
        import rules
        op = rules.per_building_chimneys(L5)
        try:
            return lobby10.town10(seed, HALF)
        finally:
            L5.paste = op
    G = [(g, [(k, t, town10_rules if k == 'lob10_town' else f) for (k, t, f) in ds]) for g, ds in G]
    return G


def all_designs():
    out = []
    seen = set()
    for g, ds in groups():
        for key, title, fn in ds:
            if key in seen:
                continue
            seen.add(key)
            out.append((g, key, title, fn))
    return out


if __name__ == '__main__':
    SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
    have = {f[3:-6] for f in os.listdir(SCH) if f.startswith('bt_') and f.endswith('.schem')}
    mine = {k for _, k, _, _ in all_designs()}
    print('목록', len(mine), '폴더', len(have))
    print('폴더에만', sorted(have - mine))
    print('목록에만', sorted(mine - have))
