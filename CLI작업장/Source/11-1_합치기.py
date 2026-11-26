r"""11-1 합치기·설계도 쓰기.

python -I -X utf8 11-1_합치기.py merge   : climb_*.json, chk_*.json 합쳐 climb.json, chk.json + 요약 summary.json·출력
python -I -X utf8 11-1_합치기.py schem   : now\<key>.pkl 마다 schem\bt_<key>.schem 저장(b.name = title) + read_schem 왕복 확인 → schem_check.json
"""
import json, os, pickle, sys
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-2_마을건축'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
from schemlib import Build, read_schem, bare  # noqa: E402

W = os.path.join(ROOT, 'CLI작업장', 'Editing', '11-1')
NOW = os.path.join(W, 'now')
BIG_RT = 60000


def load_parts(prefix, n):
    res = {}
    missing = []
    for i in range(n):
        p = os.path.join(W, f'{prefix}_{i}.json')
        if not os.path.exists(p):
            missing.append(p); continue
        res.update(json.load(open(p, encoding='utf-8')))
    return res, missing


def is_elf(k, r=None):
    return k.startswith('elf') or (r and str(r.get('묶음', '')).startswith('elf'))


def merge():
    climb, m1 = load_parts('climb', 6)
    chk, m2 = load_parts('chk', 8)
    json.dump(climb, open(os.path.join(W, 'climb.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
    json.dump(chk, open(os.path.join(W, 'chk.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
    pk = sorted(f[:-4] for f in os.listdir(NOW) if f.endswith('.pkl'))
    out = {'스냅숏': len(pk), '빠진조각': m1 + m2,
           'climb_건물수': len(climb), 'chk_건물수': len(chk),
           'climb_빠짐': [k for k in pk if k not in climb], 'chk_빠짐': [k for k in pk if k not in chk]}
    # 오르기
    block = {}
    errs = {}
    for k, r in climb.items():
        if '오류' in r:
            errs[k] = r['오류']; continue
        items = {a: r.get(a) for a in ('못닿는방', '사다리', '계단') if r.get(a)}
        if items:
            block[k] = items
    out['오르기_오류'] = errs
    out['오르기_막힘'] = block
    out['오르기_막힘_lob10_town밖'] = sorted(k for k in block if k != 'lob10_town')
    out['위층방합'] = sum(r.get('위층방', 0) for r in climb.values() if isinstance(r.get('위층방'), int))
    # 품질 합계(전체 / 엘프 뺀 172)
    keys = ('문문제', '뜬블록', '사다리', '비대칭면', '창없는방', '반칸틈', '다락문', '원형문제')
    def tot(sel):
        t = {a: 0 for a in keys}
        g = {}
        n = 0
        for k, r in chk.items():
            if not sel(k, r):
                continue
            n += 1
            for a in keys:
                v = r.get(a)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    t[a] += v
                elif isinstance(v, list):
                    t[a] += len(v)
            for kk, vv in (r.get('유리판') or {}).items():
                g[kk] = g.get(kk, 0) + vv
        t['유리판'] = g
        t['건물수'] = n
        return t
    out['품질_172'] = tot(lambda k, r: not is_elf(k, r))
    out['품질_엘프'] = tot(lambda k, r: is_elf(k, r))
    out['품질_오류'] = {k: r['오류'] for k, r in chk.items() if '오류' in r}
    nz = {}
    for k, r in chk.items():
        d = {a: r.get(a) for a in keys if isinstance(r.get(a), (int, float)) and r.get(a)}
        gl = {kk: vv for kk, vv in (r.get('유리판') or {}).items() if vv}
        if gl:
            d['유리판'] = gl
        if d:
            nz[k] = d
    out['품질_건물별_0아님'] = nz
    json.dump(out, open(os.path.join(W, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps({a: v for a, v in out.items() if a != '품질_건물별_0아님'}, ensure_ascii=False, default=str))


def norm_state(s):
    if '{T=' in s:
        b, t = s.split('{T=', 1)
        msgs = t.rstrip('}').split('|')[:4]
        while msgs and msgs[-1] == '':
            msgs.pop()
        return b + ('{T=' + '|'.join(msgs) + '}' if any(msgs) else '')
    return s


def schem():
    out = os.path.join(W, 'schem')
    os.makedirs(out, exist_ok=True)
    res = {}
    for f in sorted(os.listdir(NOW)):
        if not f.endswith('.pkl'):
            continue
        d = pickle.load(open(os.path.join(NOW, f), 'rb'))
        k = d['key']
        b = Build(d['title'], 1)
        b.b = {p: s for p, s in d['b'].items() if s and bare(s) not in ('air',)}
        path = os.path.join(out, 'bt_' + k + '.schem')
        W_, H_, L_, npal = b.save_schem(path)
        r = {'제목': d['title'], '블록': len(b.b), '크기': [W_, H_, L_], '팔레트': npal}
        if len(b.b) > BIG_RT:
            r['왕복'] = '생략(6만 칸↑)'
        else:
            got = read_schem(path)
            exp = {p: norm_state(s) for p, s in b.b.items()}
            bad = [p for p in set(exp) | set(got) if exp.get(p) != got.get(p)]
            r['왕복불일치'] = len(bad)
            if bad:
                r['예'] = [(p, exp.get(p), got.get(p)) for p in bad[:3]]
        res[k] = r
        print(k, r.get('왕복불일치', r.get('왕복')), flush=True)
    json.dump(res, open(os.path.join(W, 'schem_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
    files = [f for f in os.listdir(out) if f.endswith('.schem')]
    print('설계도', len(files), '왕복불일치 합', sum(r.get('왕복불일치', 0) for r in res.values()),
          '생략', sum(1 for r in res.values() if '왕복' in r))


if __name__ == '__main__':
    {'merge': merge, 'schem': schem}[sys.argv[1]]()
