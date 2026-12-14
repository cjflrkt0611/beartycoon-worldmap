r"""바탕 살핌(읽기만): 옛 칸이 정본 '후'와 맞는지, 입구 둘레 바탕 땅 높이, 던전 상자 안 덮개·자연 아닌 블록. python -I -X utf8 살핌.py"""
import sys, collections
sys.path.insert(0, __import__('os').path.dirname(__file__))
from 기반 import *
bad = [(p, cur(*p), b) for p, (a, b) in OLD.items() if cur(*p).replace('minecraft:', '') != b.replace('minecraft:', '')]
print('옛 칸', len(OLD), '정본≠후', len(bad), bad[:8])
print('입구 둘레 바탕 땅(행 z, 열 x2950..2968)')
for z in range(4404, 4421): print(z, ' '.join(f'{G(x, z):3d}' for x in range(2950, 2969)))
print('땅 윗블록', collections.Counter(basen(x, G(x, z), z) for x in range(2950, 2969) for z in range(4404, 4421)))
print('땅 위 것(바탕)', collections.Counter(basen(x, y, z) for x in range(2948, 2970) for z in range(4402, 4422) for y in range(G(x, z) + 1, G(x, z) + 8)))
# 상자 안 Y38-70 자연 아닌 것(옛 칸 제외)
odd = collections.Counter(); where = collections.defaultdict(list)
for x in range(2910, 2995):
    for z in range(4375, 4455):
        for y in range(38, min(71, G(x, z) - 1)):
            n = basen(x, y, z)
            if n not in NATURAL and n not in AIRS: odd[n] += 1; where[n].append((x, y, z))
print('상자 안 땅속 자연 아닌 것', odd.most_common(10), {k: v[:5] for k, v in where.items()})
air = [(x, y, z) for x in range(2910, 2995) for z in range(4375, 4455) for y in range(38, min(71, G(x, z) - 1)) if basen(x, y, z) in AIRS]
print('땅속 자연 빈칸(굴)', len(air), air[:10])
print('땅 높이 최소(상자 x2912-2992 z4376-4452)', min((G(x, z), x, z) for x in range(2912, 2993) for z in range(4376, 4453)))
for z in range(4376, 4454, 4): print(z, ' '.join(f'{G(x, z):2d}'[-2:] for x in range(2910, 2996, 3)))
