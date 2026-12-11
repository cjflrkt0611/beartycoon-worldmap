"""16-0 마을길 마을별 설정(판독으로 정한 자리). 좌표는 세계 x, z."""
CFG = {
    '로비': dict(
        # 집·건물(설치 기록 번호) + 기록 없는 오두막(09-5)
        houses=[2, 3, 4, 6, 7, 8, 9, 10, 11, 24],
        extra=[dict(이름='로비 오두막(09-5)', x0=3211, z0=3006, x1=3223, z1=3024)],
        # 마을 중앙: 나무 둘레 돌벽돌 고리(3053–3082, 3201–3237) + 광장 분수(기록 0)
        center=dict(kind='art', boxes=[(3053, 3201, 3082, 3237), (3083, 3185, 3151, 3253)], label='로비 중앙 고리·분수 광장', pt=(3080, 3220)),
        obst_recs=[0, 19, 20, 21, 22, 23, 25],
        zone_pad=22, keep_old=True,
        views=[(3070, 3150, 3070, 3215), (3262, 3196, 3294, 3162)],
    ),
    '사막': dict(
        houses=[50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60],
        center=dict(kind='plaza', pt=(5208, 3117), r=11, label='사당 북쪽 빈터(오아시스 남쪽)'),
        open_recs=[48],
        targets_extra=[dict(이름='오아시스 부두', x=5157, z=3097)],
        stubs=[dict(이름='마을 문 밖(남쪽, 피라미드 쪽)', **{'from': (5262, 3140), 'to': (5250, 3178)})],
        obst_recs=[48],
        zone_pad=20,
    ),
    '엘프': dict(
        houses=[35, 36, 37, 38, 39, 40, 41, 42, 49],
        center=dict(kind='plaza', pt=(1021, 2909), r=7.5, label='고목 입구 앞 빈터', entrance=(1014, 2903, 1027, 2903)),
        protect=[(1271-20, 2791-20, 1350+20, 2854+20)],
        floor=dict(o=(1000, 2870), ymax=82, box=(650, 2510, 1365, 3225), ridge=95, rmax=300),
        nsig=10, namp=1.7,
        loop_auto=dict(o=(1000, 2870), band=(10, 26), n=22, seed=7),
        spokes_ang=[180, 0, 100],
        views=[(900, 2670, None, None), (1000, 3010, None, None)],
        keep_old=True,
    ),
    '바람': dict(
        houses=[91, 92, 94, 95, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124],
        center=dict(kind='discs', discs=[(5063, 1603), (5063, 1948), (4855, 1780), (5308, 1780)], r=22, label='중앙 고원 돌 제단 십자 돌길 끝 바람 보석 원판 넷', pt=(5058, 1777)),
        obst_recs=[93, 96, 97, 98, 99],
        views=[(4780, 1830, 4855, 1780), (5290, 2120, 5316, 2148)],
        zone_pad=0,
    ),
}

# 길 재질 안: (주, 보조1, 보조2) 와 각 반블록. ★ = 'pal'
PAL = {
    '로비': {'A': (('cobblestone', 'mossy_cobblestone', 'gravel'), ('cobblestone_slab', 'mossy_cobblestone_slab', 'cobblestone_slab'), '조약돌 + 이끼 낀 조약돌·자갈'),
             'B': (('stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'), ('stone_brick_slab', 'stone_brick_slab', 'mossy_stone_brick_slab'), '돌 벽돌 + 금 간·이끼 낀 돌 벽돌'),
             'C': (('gravel', 'cobblestone', 'coarse_dirt'), ('cobblestone_slab', 'cobblestone_slab', 'cobblestone_slab'), '자갈 + 조약돌·거친 흙')},
    '엘프': {'A': (('mossy_cobblestone', 'cobblestone', 'moss_block'), ('mossy_cobblestone_slab', 'cobblestone_slab', 'mossy_cobblestone_slab'), '이끼 낀 조약돌 + 조약돌·이끼 블록'),
             'B': (('rooted_dirt', 'moss_block', 'coarse_dirt'), ('mossy_cobblestone_slab', 'mossy_cobblestone_slab', 'mossy_cobblestone_slab'), '뿌리 내린 흙 + 이끼 블록·거친 흙'),
             'C': (('mossy_stone_bricks', 'stone_bricks', 'mossy_cobblestone'), ('mossy_stone_brick_slab', 'stone_brick_slab', 'mossy_cobblestone_slab'), '이끼 낀 돌 벽돌 + 돌 벽돌·이끼 낀 조약돌(고목 입구 복도와 같은 계열)')},
    '사막': {'A': (('smooth_sandstone', 'cut_sandstone', 'sandstone'), ('smooth_sandstone_slab', 'cut_sandstone_slab', 'sandstone_slab'), '매끄러운 사암 + 깎은 사암·사암'),
             'B': (('smooth_sandstone', 'cut_red_sandstone', 'smooth_red_sandstone'), ('smooth_sandstone_slab', 'cut_red_sandstone_slab', 'smooth_red_sandstone_slab'), '매끄러운 사암 + 깎은 붉은 사암·매끄러운 붉은 사암 무리'),
             'C': (('cut_red_sandstone', 'red_sandstone', 'smooth_sandstone'), ('cut_red_sandstone_slab', 'red_sandstone_slab', 'smooth_sandstone_slab'), '깎은 붉은 사암 + 붉은 사암·매끄러운 사암')},
    '바람': {'A': (('gravel', 'cobblestone', 'andesite'), ('cobblestone_slab', 'cobblestone_slab', 'andesite_slab'), '자갈 + 조약돌·안산암'),
             'B': (('coarse_dirt', 'gravel', 'packed_mud'), ('cobblestone_slab', 'cobblestone_slab', 'mud_brick_slab'), '거친 흙 + 자갈·다진 진흙'),
             'C': (('polished_andesite', 'andesite', 'stone'), ('polished_andesite_slab', 'andesite_slab', 'stone_slab'), '광택 안산암 + 안산암·돌(중앙 제단과 같은 계열)')},
}
STAR = {'로비': 'A', '엘프': 'A', '사막': 'C', '바람': 'A'}
