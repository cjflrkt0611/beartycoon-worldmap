"""22-0 맵 전체 검토(읽기만): 정본 모든 청크의 블록 이름·블록 엔티티 이름이 26.2에 있는지.
26.2 블록 목록 = 게임 jar 의 assets/minecraft/blockstates/*.json 이름. 블록 엔티티는 jar 안 목록이 없어 이름별 개수·자리를 모아 눈으로 거름.
python -I -X utf8 이름검사.py → QA/22-0/이름검사.json"""
import sys, os, json, zipfile, collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L; W = Path(L.AW)
JAR = Path(L.AW).parents[1]/'versions/26.2/26.2.jar'


def one(fn):
    raw = fn.read_bytes(); names = collections.Counter(); bes = collections.Counter(); where = {}; bewhere = {}
    rx, rz = map(int, fn.name.split('.')[1:3])
    for i in range(1024):
        pl = io.payload(raw, i)
        if pl is None: continue
        try:
            _, root = io.parse(pl)
        except Exception as e:
            names['!읽기오류'] += 1; where.setdefault('!읽기오류', (fn.name, i)); continue
        cx, cz = rx*32 + i % 32, rz*32 + i // 32
        for s in root.get('sections', (0, (0, [])))[1][1]:
            bs = s.get('block_states')
            if not bs: continue
            for p in bs[1]['palette'][1][1]:
                nm = p['Name'][1]
                names[nm] += 1
                where.setdefault(nm, (cx*16, cz*16))
        if 'block_entities' in root:
            for e in root['block_entities'][1][1]:
                bid = e['id'][1] if 'id' in e else '!없음'
                bes[bid] += 1
                bewhere.setdefault(bid, (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')))
    return names, bes, where, bewhere


if __name__ == '__main__':
    known = {'minecraft:' + Path(n).stem for n in zipfile.ZipFile(JAR).namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json')}
    fns = sorted(Path(L.AR).glob('r.*.mca'))
    N = collections.Counter(); B = collections.Counter(); WH = {}; BW = {}
    with ProcessPoolExecutor(8) as ex:
        for names, bes, where, bw in ex.map(one, fns):
            N.update(names); B.update(bes)
            for k, v in where.items(): WH.setdefault(k, v)
            for k, v in bw.items(): BW.setdefault(k, v)
    bad = {k: dict(섹션수=v, 예=WH[k]) for k, v in N.items() if k not in known}
    out = dict(리전=len(fns), 블록이름=len(N), 게임목록=len(known), 모르는블록=bad, 블록엔티티=dict(B.most_common()), 블록엔티티_예={k: BW[k] for k in B})
    (WS/'QA/22-0').mkdir(parents=True, exist_ok=True)
    json.dump(out, open(WS/'QA/22-0/이름검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('리전', len(fns), '블록 이름', len(N), '게임 목록', len(known))
    print('모르는 블록', bad)
    print('블록 엔티티', B.most_common())
