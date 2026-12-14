import sys, os, gzip, io as _io, contextlib, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
d = plain(10, io.parse(gzip.decompress((NEW/'data/minecraft/scoreboard.dat').read_bytes()))[1])
sc = d['data'].get('PlayerScores', [])
print(len(sc))
for s in sc:
    if re.search(r'y|h$|hi|lo|top|G$', s['Name']) and s['Name'].startswith('#'): print(s['Name'], s['Objective'], s.get('Score', s))
