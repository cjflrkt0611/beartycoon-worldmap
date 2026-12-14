"""overworld/undo 리전: 블록·바이옴·BE·높이맵·틱·개체·POI 를 옛(백업)과 새(정본)로 대조. 읽기만."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, re
from collections import Counter, defaultdict
from multiprocessing import Pool
BED = io.REG.get('bedrock')

def gpath(p): return re.sub(r'\[\d+\]', '[]', p)
def ddiff(a, b, p, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a: out.append((gpath(p+'.'+k), '<없음>', 'NEW')); continue
            if k not in b: out.append((gpath(p+'.'+k), 'OLD', '<없음>')); continue
            ddiff(a[k], b[k], p+'.'+k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and not all(isinstance(x,(int,float)) for x in a+b):
        for i,(x,y) in enumerate(zip(a,b)): ddiff(x, y, f'{p}[{i}]', out)
    elif a != b: out.append((gpath(p), a, b))

def hm(longs):
    v = []
    for L in longs:
        L &= (1<<64)-1
        for k in range(7): v.append((L >> (9*k)) & 511)
    return np.array(v[:256])

def region_cmp(args):
    kind, rel = args   # kind: region/entities/poi ; rel: 상대경로
    st = Counter(); iss = defaultdict(list); diffs = Counter(); dsamp = {}
    po, pn = OLD/rel, NEW/rel
    oc = dict(chunks(po)) if po.exists() else {}
    nc = dict(chunks(pn)) if pn.exists() else {}
    rx, rz = map(int, po.name.split('.')[1:3]) if po.exists() else map(int, pn.name.split('.')[1:3])
    for i in set(oc) | set(nc):
        cx, cz = rx*32 + i%32, rz*32 + i//32
        inmap = 0 <= cx*16 < 6000 and 0 <= cz*16 < 6000 and cx*16+15 >= 0
        if i not in nc:
            st['없어진청크_맵안' if inmap else '없어진청크_맵밖'] += 1
            if inmap: iss['없어진청크_맵안'].append((cx, cz))
            if kind == 'region':
                o = oc[i]; st['없어진청크_BE'] += len(o.get('block_entities', (9,(0,[])))[1][1])
                if o['Status'][1] != 'minecraft:full': st['없어진_비full'] += 1
                else: st['없어진_full'] += 1; iss['없어진full'].append((cx,cz))
            continue
        if i not in oc: st['새로생긴청크'] += 1; iss['새로생긴청크'].append((cx,cz)); continue
        o, n = oc[i], nc[i]; st['청크'] += 1
        if kind == 'region':
            if o['Status'][1] != 'minecraft:full': st['비full청크'] += 1
            vo, vn = io.chunk_volume(o), io.chunk_volume(n)
            a = (vn[5:336] != vo[53:384]); st['블록다름'] += int(a.sum())
            if a.any(): iss['블록다름'].append((cx, cz, int(a.sum())))
            t = (vn[336:] != io.AIR).sum(); st['위48공기아님'] += int(t)
            b = (vn[0:5] != vo[48:53]) & (vn[0:5] != BED); st['밑5다름'] += int(b.sum())
            st['밑5기반암'] += int((vn[0:5] == BED).sum()); st['y-64기반암'] += int((vn[0] == BED).sum())
            # 잃은 옛 블록(옛 y-64..-17): 공기·돌류·기반암 아닌 것 집계
            lost = vo[0:48]
            for g, c in zip(*np.unique(lost, return_counts=True)): st['잃음:'+io.REG.keys[int(g)]] += int(c)
            bo, bn = io.chunk_biomes(o), io.chunk_biomes(n)
            st['바이옴다름'] += int((bn[0:21] != bo[3:24]).sum())
            # BE
            obe = plain(9, o['block_entities'][1]) if 'block_entities' in o else []
            nbe = plain(9, n['block_entities'][1]) if 'block_entities' in n else []
            om = {}
            for e in obe:
                if e['y']-48 < -64: st['BE버림'] += 1; iss['BE버림'].append((e['id'], e['x'], e['y'], e['z'])); continue
                om[(e['x'], e['y']-48, e['z'])] = e
            nm = {(e['x'], e['y'], e['z']): e for e in nbe}
            st['BE옛'] += len(om); st['BE새'] += len(nm)
            for k in set(om) - set(nm): iss['BE빠짐'].append((om[k]['id'],)+k)
            for k in set(nm) - set(om): iss['BE더생김'].append((nm[k]['id'],)+k)
            for k in set(om) & set(nm):
                e1 = dict(om[k]); e2 = dict(nm[k])
                for q in 'xyz': e1.pop(q); e2.pop(q)
                out = []; ddiff(e1, e2, e1.get('id','?'), out)
                for pth, x, y in out:
                    diffs['BE '+pth] += 1; dsamp.setdefault('BE '+pth, (k, str(x)[:200], str(y)[:200]))
                # 문자열 속 좌표(명령 블록 등)
                s = json.dumps(e1, ensure_ascii=False)
                if 'Command' in e1: iss['명령블록'].append((k, e1['Command'][:300], e2.get('Command','')[:300]))
            # 높이맵
            for key in o['Heightmaps'][1]:
                ho = hm(plain(*o['Heightmaps'][1][key])); hn = hm(plain(*n['Heightmaps'][1][key]))
                exp = np.maximum(ho-48, 0)
                st[f'높이맵다름:{key}'] += int((hn != exp).sum())
                if (hn != exp).any(): dsamp.setdefault('HM '+key, ((cx,cz), ho[:8].tolist(), hn[:8].tolist()))
            # 틱
            for tk in ('block_ticks', 'fluid_ticks'):
                to = plain(*o[tk]) if tk in o else []; tn = plain(*n[tk]) if tk in n else []
                so = Counter((t['i'], t['x'], t['y']-48, t['z']) for t in to if t['y']-48 >= -64)
                sn = Counter((t['i'], t['x'], t['y'], t['z']) for t in tn)
                st[tk+'옛'] += len(to); st[tk+'새'] += len(tn)
                if so != sn: st[tk+'불일치청크'] += 1; dsamp.setdefault(tk, ((cx,cz), list(so)[:3], list(sn)[:3]))
            # 기타 최상위 키
            for k in set(o) | set(n):
                if k in ('sections','block_entities','Heightmaps','block_ticks','fluid_ticks','isLightOn','PostProcessing'): continue
                out = []; ddiff(plain(*o[k]) if k in o else None, plain(*n[k]) if k in n else None, k, out)
                for pth, x, y in out: diffs['청크 '+pth] += 1; dsamp.setdefault('청크 '+pth, ((cx,cz), str(x)[:200], str(y)[:200]))
            # PostProcessing: 섹션별 목록이 3칸 당겨졌는지
            if 'PostProcessing' in o:
                ppo = plain(*o['PostProcessing']); ppn = plain(*n['PostProcessing']) if 'PostProcessing' in n else None
                if ppn is None: st['PP없어짐'] += 1
                elif ppn[:21] != ppo[3:] : st['PP불일치'] += 1; dsamp.setdefault('PP', ((cx,cz), [len(x) for x in ppo], [len(x) for x in ppn]))
            # 섹션 속 기타 키(빛 등)
            for s in n['sections'][1][1]:
                for k in s:
                    if k not in ('Y','block_states','biomes'): st['새섹션키:'+k] += 1
        elif kind == 'entities':
            oe = plain(9, o['Entities'][1]) if 'Entities' in o else []
            ne = plain(9, n['Entities'][1]) if 'Entities' in n else []
            st['개체옛'] += len(oe); st['개체새'] += len(ne)
            for k in ('Position','DataVersion'):
                if k in o and plain(*o[k]) != plain(*n[k]): diffs['ent청크 '+k] += 1
            nmap = defaultdict(list)
            for e in ne: nmap[tuple(e['UUID'])].append(e)
            for e in oe:
                m = nmap.get(tuple(e['UUID']))
                if not m: iss['개체빠짐'].append((e['id'], e['Pos'])); continue
                f = m.pop(0); oy = e['Pos'][1]; ny = f['Pos'][1]
                exp = oy if oy < -1000 else oy-48
                if abs(ny-exp) > 1e-6 or f['Pos'][0] != e['Pos'][0] or f['Pos'][2] != e['Pos'][2]:
                    iss['개체Pos틀림'].append((e['id'], e['Pos'], f['Pos']))
                if oy < -1000: st['표식y<-1000'] += 1
                e1 = dict(e); e2 = dict(f); e1.pop('Pos'); e2.pop('Pos')
                out = []; ddiff(e1, e2, e['id'], out)
                for pth, x, y in out: diffs['개체 '+pth] += 1; dsamp.setdefault('개체 '+pth, (e['Pos'], str(x)[:200], str(y)[:200]))
                # 바뀌지 않은 위치형 값(정수 3개 배열) 찾기
                def scan(v, p):
                    if isinstance(v, dict):
                        for kk, vv in v.items(): scan(vv, p+'.'+kk)
                    elif isinstance(v, list):
                        if len(v) == 3 and all(isinstance(q, int) for q in v) and -64 <= v[1] <= 320: diffs['개체정수3 '+gpath(p)] += 0; dsamp.setdefault('개체정수3 '+gpath(p), (e['Pos'], v, None))
                        else:
                            for q in v: scan(q, p+'[]')
                scan(e1, e['id'])
            for v in nmap.values():
                for f in v: iss['개체더생김'].append((f['id'], f['Pos']))
        elif kind == 'poi':
            os_ = plain(*o['Sections']); ns = plain(*n['Sections'])
            orec = Counter(); nrec = Counter()
            for sy, s in os_.items():
                for r in s.get('Records', []):
                    p = r['pos']; orec[(r['type'], p[0], p[1]-48, p[2])] += 1
                    if p[1]-48 < -64: st['POI버림'] += 1
            for sy, s in ns.items():
                for r in s.get('Records', []):
                    p = r['pos']; nrec[(r['type'], p[0], p[1], p[2])] += 1
                    if (p[1] >> 4) != int(sy): st['POI구역키틀림'] += 1
            orec = Counter({k: v for k, v in orec.items() if k[2] >= -64})
            st['POI옛'] += sum(orec.values()); st['POI새'] += sum(nrec.values())
            if orec != nrec: st['POI불일치청크'] += 1; dsamp.setdefault('POI', ((cx,cz), list(orec)[:3], list(nrec)[:3]))
    return rel, st, {k: v[:50] for k, v in iss.items()}, diffs, dsamp

def run(jobs, label, procs=10):
    tot = Counter(); allis = defaultdict(list); alld = Counter(); alls = {}
    with Pool(procs) as pool:
        for rel, st, iss, d, s in pool.imap_unordered(region_cmp, jobs):
            tot.update(st); alld.update(d)
            for k, v in iss.items(): allis[k] += [(rel,)+tuple(x) if isinstance(x, tuple) else (rel, x) for x in v]
            for k, v in s.items(): alls.setdefault(k, (rel, v))
    return tot, allis, alld, alls

if __name__ == '__main__':
    base = sys.argv[1]   # 예: dimensions/minecraft/overworld
    only = sys.argv[2:]  # 리전 이름 일부만
    jobs = []
    for kind in ('region', 'entities', 'poi'):
        names = set()
        for W in (OLD, NEW):
            d = W/base/kind
            if d.exists(): names |= {p.name for p in d.glob('*.mca')}
        for nm in sorted(names):
            if only and nm not in only: continue
            jobs.append((kind, f'{base}/{kind}/{nm}'))
        on = {p.name for p in (OLD/base/kind).glob('*.mca')} if (OLD/base/kind).exists() else set()
        nn = {p.name for p in (NEW/base/kind).glob('*.mca')} if (NEW/base/kind).exists() else set()
        print(kind, '파일 옛', len(on), '새', len(nn), '옛에만', sorted(on-nn), '새에만', sorted(nn-on))
    tot, iss, d, s = run(jobs, base)
    lost = {k: v for k, v in tot.items() if k.startswith('잃음:')}
    print('합계', json.dumps({k: v for k, v in sorted(tot.items()) if not k.startswith('잃음:')}, ensure_ascii=False))
    print('잃은 옛 y-64..-17 블록 상위', json.dumps(dict(Counter(lost).most_common(60)), ensure_ascii=False))
    for k, v in iss.items(): print('문제', k, len(v), json.dumps(v[:40], ensure_ascii=False))
    print('필드차이', json.dumps(d.most_common(80), ensure_ascii=False))
    for k, v in s.items(): print('예', k, json.dumps(v, ensure_ascii=False, default=str)[:400])
