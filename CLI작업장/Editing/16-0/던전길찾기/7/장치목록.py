import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sys, collections
from q7 import *
pat = ('door', 'trapdoor', 'button', 'lever', 'sign', 'chest', 'barrel', 'rail', 'bulb', 'redstone', 'piston', 'observer', 'repeater', 'comparator', 'pressure_plate', 'tripwire', 'hopper', 'dispenser', 'dropper', 'target', 'daylight', 'note_block', 'bell', 'lectern', 'tnt')
c = collections.Counter(); out = []
for y in range(-12, 40):
    for z in range(4280, 4366):
        for x in range(3005, 3092):
            s = S(x, y, z); n = nm(s)
            if any(p in n for p in pat): c[n] += 1; out.append(f'{x} {y} {z} {s}')
print(c)
open(HERE / '장치목록.txt', 'w', encoding='utf8').write('\n'.join(out))
