"""백업 overworld 에서 (1) 32칸 낮추면 버려지는 블록엔티티(옛 y<-27)·개체(옛 y<-32) 목록, 맵 안/밖
(2) 명령 블록·명령 든 표지판 등 BE 안 명령 글(절대 좌표가 안 바뀌는 곳) 을 찾는다. 읽기만."""
import sys, json, struct, re
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
B = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\16-0\높이낮춤2_전\BearTycoon_W07_건축배치\dimensions\minecraft\overworld')

def strs(v, out):
    t, x = v
    if t == 8:
        if 'tp ' in x or 'setblock' in x or 'fill ' in x or 'execute' in x or 'run_command' in x or 'function' in x: out.append(x)
    elif t == 10:
        for vv in x.values(): strs(vv, out)
    elif t == 9:
        et, L = x
        for e in L: strs((et, e), out)

def one(fn):
    res = {'be': [], 'ent': [], 'cmd': []}
    raw = (B/'region'/fn).read_bytes()
    rx, rz = map(int, fn.split('.')[1:3])
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        r = io.parse(p)[1]
        full = r.get('Status', (8, ''))[1] == 'minecraft:full'
        for b in r['block_entities'][1][1]:
            x, y, z = io.gint(b, 'x'), io.gint(b, 'y'), io.gint(b, 'z'); bid = b['id'][1]
            ins = 0 <= x < 6000 and 0 <= z < 6000
            if y - 32 < -59: res['be'].append((bid, x, y, z, ins, full))
            o = []; strs((10, b), o)
            if o: res['cmd'].append((bid, x, y, z, o[:3]))
    f = B/'entities'/fn
    if f.exists():
        raw = f.read_bytes()
        for i in range(1024):
            p = io.payload(raw, i)
            if not p: continue
            r = io.parse(p)[1]
            for e in r.get('Entities', (9, (10, [])))[1][1]:
                P = e['Pos'][1][1]; x, y, z = [struct.unpack('>d', q)[0] for q in P]
                if -1000 < y and y - 32 < -64: res['ent'].append((e['id'][1], round(x), round(y, 1), round(z), 0 <= x < 6000 and 0 <= z < 6000))
                o = []; strs((10, e), o)
                if o: res['cmd'].append((e['id'][1], round(x), round(y), round(z), o[:3]))
    return res

if __name__ == '__main__':
    fns = sorted(f.name for f in (B/'region').glob('*.mca') if f.stat().st_size >= 8192)
    tot = {'be': [], 'ent': [], 'cmd': []}
    with Pool(10) as pool:
        for r in pool.imap_unordered(one, fns):
            for k in tot: tot[k] += r[k]
    from collections import Counter
    print('버린BE', len(tot['be']), '맵안', sum(1 for b in tot['be'] if b[4]), Counter(b[0] for b in tot['be']).most_common(8))
    for b in tot['be']:
        if b[4]: print('  맵안 BE', b)
    print('버린개체', len(tot['ent']), '맵안', sum(1 for e in tot['ent'] if e[4]), Counter(e[0] for e in tot['ent']).most_common(10))
    print('  맵안 개체 y 범위', min((e[2] for e in tot['ent'] if e[4]), default=None), max((e[2] for e in tot['ent'] if e[4]), default=None))
    print('명령 글 든 BE·개체', len(tot['cmd']))
    for c in tot['cmd'][:40]: print('  ', json.dumps(c, ensure_ascii=False)[:300])
    Path(__file__).with_name('버린것_명령블록.json').write_text(json.dumps(tot, ensure_ascii=False, indent=0), encoding='utf8')
