r"""12-12 2차: wl → wlud → wlu 직접 호출 확인(서버가 떠 있을 때). python -I -X utf8 dt_wl.py <이름> [sweep]
 기본: 바쁨 표지를 불러온 자리에 세우고 ① wl 1 ② 보관 차원 안 불러온 때 wlud 0 ③ 보관 차원 불러온 뒤 wlud 1 ④ 표지 없을 때 wl 0
 sweep: wl 896 + wlu 896 을 {v:0}로 모두 한 번씩 불러 해석 오류를 셈"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dt_lib import *
name = sys.argv[1]; use(name)
from lib12 import send, do, wait, loglines, fl
from collections import Counter
F = PACKS['new'] / 'data/bt_place/function'
def body(out): return [re.sub(r'^\[[\d:]+\] \[[^\]]+\]: ', '', l) for l in out]
if 'sweep' not in sys.argv:
    X, Z = 2990, 5100; SL = 7
    L1 = ['forceload remove all', f'execute in bt_place:undo{SL} run forceload remove all', fl(X - 100, Z - 100, X + 100, Z + 100), '#wait 8', 'kill @e[type=minecraft:marker,tag=bt_busy]',
          'say T_표지없음', 'function bt_place:wl/b181_r0 {v:0}',
          f'summon minecraft:marker {X} 99 {Z} {{Tags:["bt_busy","dt_fake"]}}', '#wait 0.5',
          'say T_오버월드_불러옴', 'function bt_place:wl/b181_r0 {v:0}', 'function bt_place:wl/b088_r0 {v:0}',
          'say T_보관차원_안불러옴', f'execute in bt_place:undo{SL} run forceload query', f'function bt_place:wlud {{slot:{SL},wf:"b181_r0"}}', f'function bt_place:wlud {{slot:{SL},wf:"b088_r0"}}',
          f'execute in bt_place:undo{SL} run forceload add {X - 100} {Z - 100} {X + 100} {Z + 100}', '#wait 8',
          'say T_보관차원_불러옴', f'function bt_place:wlud {{slot:{SL},wf:"b181_r0"}}', f'function bt_place:wlud {{slot:{SL},wf:"b088_r0"}}',
          'say T_오버월드_안불러옴(미실행: 표지가 같이 내려가 지울 수 없게 됨)',
          'kill @e[type=minecraft:marker,tag=dt_fake]', f'execute in bt_place:undo{SL} run forceload remove all', 'say WL_DONE']
    out = body(do(L1, 'WL_DONE', 120))
    for l in out:
        if any(k in l for k in ('T_', 'returned', 'rror', 'ailed', 'No force', 'nstantiat', 'Unknown')): print('  ', l[:200])
    json.dump(out, open(HERE / f'dt_wl직접_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
else:
    st = lambda d: sorted(p.stem for p in (F / d).glob('*.mcfunction'))
    cmds = [f'function bt_place:wl/{s} {{v:0}}' for s in st('wl')] + [f'function bt_place:wlu/{s} {{v:0}}' for s in st('wlu')] + [f'function bt_place:wlud {{slot:3,wf:"{s}"}}' for s in st('wlu')[:40]]
    s0 = len(loglines()); send(['kill @e[type=minecraft:marker,tag=bt_busy]', fl(2890, 5000, 3090, 5200), '#wait 6', 'summon minecraft:marker 2990 99 5100 {Tags:["bt_busy","dt_fake"]}', 'say SW_START'] + cmds + ['kill @e[type=minecraft:marker,tag=dt_fake]', 'forceload remove all', 'say SW_END'])
    ok, h, n = wait(r'\] SW_END\b', 1, 900, s0); out = body(loglines()[s0:]); i0 = next(i for i, l in enumerate(out) if 'SW_START' in l); out = out[i0 + 1:]
    okp = re.compile(r'^(Running function|Function .* returned|Killed|Unmarked|\[Not Secure\])'); bad = [l for l in out if not okp.search(l)]
    ret = Counter(re.sub(r'bt_place:(\w+)/\S+', r'bt_place:\1/…', l) for l in out if 'returned' in l)
    print('끝남' if ok else '시간 초과', 'wl', len(st('wl')), 'wlu', len(st('wlu')), '명령', len(cmds), '응답 줄', len(out), '정상 아닌 줄', len(bad)); [print('   ', v, k[:120]) for k, v in ret.most_common(8)]; [print('  !', l[:260]) for l in bad[:20]]
    json.dump(dict(wl=len(st('wl')), wlu=len(st('wlu')), 명령=len(cmds), 정상아닌줄=bad[:100], 돌려준값=ret.most_common(10)), open(HERE / f'dt_wl전수_{name}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
