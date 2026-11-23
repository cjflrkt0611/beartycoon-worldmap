"""09-4: 백업(고치기 전)과 지금 세계를 청크 단위로 비교해 바뀐 청크 목록을 만들고, 26.2 서버 단독 실행에 넣을 명령(바뀐 청크 강제 로드 → 블록 확인 → 저장 → 끝)을 쓴다.
실행: python -I Source/09-4_서버검사명령.py <명령 파일 경로>   → QA/09-4/바뀐청크.json"""
import sys, os, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BR = WS/'백업/09-4/건축배치_전/region'
ch = []; regs = {}
for f in sorted(BR.glob('r.*.mca')):
    a, b = f.read_bytes(), (AR/f.name).read_bytes()
    rx, rz = map(int, f.stem.split('.')[1:3]); n = 0
    for i in range(1024):
        if io.payload(a, i) != io.payload(b, i):
            cz, cx = divmod(i, 32); ch.append((rx*32+cx, rz*32+cz)); n += 1
    regs[f.name] = n
json.dump(dict(리전별=regs, 청크수=len(ch)), open(WS/'QA/09-4/바뀐청크.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(regs, len(ch))
out = ['#wait 2', 'gamerule random_tick_speed 0', 'gamerule fire_spread_radius_around_player 0'] if False else ['#wait 2', 'gamerule random_tick_speed 0']
# 강제 로드: 16청크 묶음 줄마다
chs = sorted(ch)
for k in range(0, len(chs), 200):
    part = chs[k:k+200]
    for cx, cz in part: out.append(f'forceload add {cx*16} {cz*16}')
    out.append('#wait 6')
    out.append('forceload remove all')
    out.append('#wait 2')
# 몇 칸 확인(블록 상태가 제대로 읽혔는지)
checks = [('18번 우물 바닥 물', 3533, 167, 3086, 'minecraft:water'), ('18번 우물 밑 물기둥', 3533, 162, 3086, 'minecraft:water'),
          ('계단밭 꼭대기 건초', None, None, None, None)]
for cx, cz in [(3533 >> 4, 3086 >> 4), (3324 >> 4, 2899 >> 4), (2970 >> 4, 2930 >> 4), (3418 >> 4, 3410 >> 4), (3398 >> 4, 3166 >> 4)]:
    out.append(f'forceload add {cx*16} {cz*16}')
out.append('#wait 5')
out += ['execute if block 3533 167 3086 minecraft:water run say CHECK 18well_floor_water OK',
        'execute if block 3533 162 3086 minecraft:water run say CHECK 18well_shaft_water OK',
        'execute if block 3398 160 3166 minecraft:cave_air run say CHECK bigroom_air OK',
        'execute if block 3398 160 3166 minecraft:air run say CHECK bigroom_air(air) OK',
        'data get storage bt_place:s log[13].box', 'data get storage bt_place:s log[19].box', 'data get storage bt_place:s log[18].blended',
        'forceload remove all', '#wait 2', 'save-all flush', '#wait 15', 'stop']
Path(sys.argv[1]).write_text('\n'.join(out) + '\n', encoding='utf8')
print('명령 줄', len(out))
