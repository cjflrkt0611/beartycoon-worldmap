"""디자인 월드의 표지판 글자를 모두 읽는다(읽기만)."""
import os, sys, json
B = r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0, B + r"\CLI작업장\Source"); import b31_io as io
W = B + r"\input\나무디자인_worldsave_20261115\dimensions\minecraft\overworld\region"
def val(t):
    tag, v = t
    if tag == 10: return {k: val(x) for k, x in v.items()}
    if tag == 9: return [val((v[0], x)) for x in v[1]]
    if tag == 8: return v
    try: return io.I(v, tag)
    except Exception: return None
out = []
for f in sorted(os.listdir(W)):
    if not f.endswith('.mca'): continue
    raw = open(os.path.join(W, f), 'rb').read()
    for i in range(1024):
        p = io.payload(raw, i)
        if p is None: continue
        _, c = io.parse(p)
        be = c.get('block_entities') or c.get('Level', (0, {}))[1].get('TileEntities')
        if not be: continue
        for e in be[1][1]:
            e = val((10, e)); idv = e.get('id', '')
            if 'sign' not in idv: continue
            txt = []
            for side in ('front_text', 'back_text'):
                if side in e: txt += [m if isinstance(m, str) else json.dumps(m, ensure_ascii=False) for m in e[side].get('messages', [])]
            for k in ('Text1', 'Text2', 'Text3', 'Text4'):
                if k in e: txt.append(e[k])
            out.append((e.get('x'), e.get('y'), e.get('z'), [t for t in txt if t not in ('', '""', '{"text":""}')]))
json.dump(out, open('표지판.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out))
for o in sorted(out, key=lambda o: (o[2], o[0]))[:400]: print(o)
