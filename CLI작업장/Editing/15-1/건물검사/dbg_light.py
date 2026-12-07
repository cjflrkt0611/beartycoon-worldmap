import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
o = json.load(open(OUT/'res'/'X기둥신전.json', encoding='utf8'))
for r in o['방']:
    x, y, z = r['예']
    V = read_region(x - 3, z - 3, x + 3, z + 3, y - 2, y + 3)
    print(r['y'], r['칸'], r['광원'])
    for dy in range(-1, 3):
        print('  ', y + dy, [io.REG.names[v] for v in V[dy + 2, 3, :]])
