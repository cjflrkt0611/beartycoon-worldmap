import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
for f in ['r.2.1','r.5.10','r.5.7','r.7.1','r.7.7','r.9.5']:
    p = OLD/'dimensions/minecraft/overworld/entities'/(f+'.mca'); raw = p.read_bytes()
    locs = sum(1 for i in range(1024) if int.from_bytes(raw[i*4:i*4+4],'big'))
    n = 0; ents = []
    for i, r in chunks(p):
        n += 1; ents += [(e['id'][1], [round(x,1) for x in plain(*e['Pos'])]) for e in r['Entities'][1][1]] if 'Entities' in r else []
    print(f, 'loc', locs, 'chunks', n, 'ents', ents[:10])
