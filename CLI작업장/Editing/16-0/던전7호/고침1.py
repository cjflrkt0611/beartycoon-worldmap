from pathlib import Path
def rep(f, a, b):
    t = Path(f).read_text(encoding='utf8'); assert t.count(a) == 1, (f, t.count(a), a[:50]); Path(f).write_text(t.replace(a, b), encoding='utf8')
rep('만들기7.py', "@a[{DROP},x=2936,y=58,z=4422,dx=7,dy=3,dz=6] bt_d7t 0", "@a[x=2936,y=58,z=4422,dx=7,dy=3,dz=6] bt_d7t 0")
rep('던전7호_설계.py', "seen = {a}; q = collections.deque([a])", "seen = {a}; q = collections.deque([a]); s.par = {}")
rep('던전7호_설계.py', "39 <= p[1] <= 90 and BZ[0] < p[2] < BZ[1] - 1: seen.add(p); q.append(p)", "39 <= p[1] <= 90 and BZ[0] < p[2] < BZ[1] - 1: seen.add(p); q.append(p); s.par[p] = (x, y, z)")
rep('봇.py', "s.riding = getattr(s, 'eid', None) in ps if (ps or s.riding == v) else s.riding; s.riding = v if s.riding is True else s.riding", "s.riding = v if s.eid in ps else False if s.riding == v else s.riding")
rep('봇.py', "            elif n == 'login': s.eid", "            elif n == 'add_entity': v = r.vi(); r.i += 16; s.ent[v] = r.vi()\n            elif n == 'remove_entities': [s.ent.pop(r.vi(), None) for _ in range(r.vi())]\n            elif n == 'login': s.eid")
rep('봇.py', "    def close(s):", "    def mount(s, e): s.send('interact', vi(e) + vi(0) + b'\\x00' + b'\\x00'); time.sleep(.4)\n    def close(s):")
