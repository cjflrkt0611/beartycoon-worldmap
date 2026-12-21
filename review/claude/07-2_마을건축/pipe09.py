"""09-1 설계도 일괄 만들기·스냅숏.

python -I pipe09.py snapshot <폴더> [key...]   : 지금 규칙으로 만든 블록을 <폴더>/<key>.pkl 로(전/후 비교용)
python -I pipe09.py schem <폴더> [key...]      : bt_<key>.schem 을 <폴더>에 쓰기 + 검사 줄
"""
import os, pickle, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import designs09  # noqa: E402
import rules  # noqa: E402


def norm(b):
    for k_, v_ in list(b.b.items()):
        if '[' not in v_ and (v_ in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v_.endswith(('_log', '_wood', '_stem'))):
            b.b[k_] = v_ + '[axis=y]'
    return b


# 14-2(12/04 사용자 "현재 바람마을 건축물의 크기도 1.7배로"): 바람 마을 건물은 규칙을 적용한 뒤 1.7배로 키움(scale17.py).
# 빼는 것: 기둥 신전(b230, 이미 거대), 계단밭 마을(b094, 지형 조각). 콘도르 자리(b250)는 똬리 뱀 석상으로 바뀜.
SCALE = {k: 1.7 for k in ('maya_house_l', 'maya_house_m', 'maya_house_s', 'maya_shrine',
                          'maya_trade', 'maya_smithy', 'maya_kitchen', 'maya_alchemy', 'maya_shop', 'maya_granary', 'maya_gate', 'maya_watchtower',
                          'maya_fountain', 'maya_observatory', 'maya_inn', 'maya_hall', 'maya_weaver', 'maya_pottery', 'maya_llama', 'maya_library',
                          'maya_glider', 'maya_condor', 'maya_sunplaza', 'maya_belltower')}
# 14-3(12/05): 바람 마을 23종은 유목 천막 양식(wind_tents)으로 바뀌어 키우지 않음(문·침대 사람 크기). 석상만 1.7배 그대로
SCALE = {k: v for k, v in SCALE.items() if k == 'maya_condor'}
# 15-0(12/08 사용자 "거인 뼈 크기도 더 크게"): 2차 거인 뼈는 1.3배
SCALE['cen_giant_bones'] = 1.3


def build(entry, scale=True):
    g, key, title, fn = entry
    b = fn()
    rr = rules.apply_rules(b, title, key)
    norm(b)
    if key.startswith('vol_'):                                        # 22-1: 화산 재를 떨어지지 않는 재료로(deash.py)
        import deash
        rr = dict(rr or {}, 재바꿈=deash.apply(b.b))
    if scale and key in SCALE:
        import scale17
        b.b = scale17.scale(b.b, SCALE[key])
        rr = dict(rr or {}, 배율=SCALE[key])
        if hasattr(b, 'floating'):                                    # 키우며 벽에서 떨어진 덩굴은 걷음
            fl = [q for q in b.floating() if b.b.get(q, '').startswith('vine') or key == 'cen_giant_bones']   # 뼈: 깎인 구멍으로 떨어진 조각도 걷음
            for q in fl: b.b.pop(q, None)
            rr['뜬덩굴걷음'] = len(fl)
    return b, rr


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    only = set(sys.argv[3:])
    os.makedirs(out, exist_ok=True)
    for e in designs09.all_designs():
        if only and e[1] not in only:
            continue
        t = time.time()
        b, rr = build(e)
        if mode == 'snapshot':
            pickle.dump({'g': e[0], 'key': e[1], 'title': e[2], 'b': dict(b.b), 'rules': rr}, open(os.path.join(out, e[1] + '.pkl'), 'wb'))
        elif mode == 'schem':
            b.save_schem(os.path.join(out, 'bt_' + e[1] + '.schem'))
        print(e[1], len(b.b), f'{time.time() - t:.1f}s', rr, flush=True)
