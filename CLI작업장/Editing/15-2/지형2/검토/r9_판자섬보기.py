import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
for x, z in [(641, 2694), (610, 2613), (1364, 3179), (795, 2569)]:
    V, (OX, OZ) = L.read_box(x-14, z-14, x+14, z+14); nm = io.REG.names
    v = V[:, z-14-OZ:z+15-OZ, x-14-OX:x+15-OX]
    c = collections.Counter(nm[i] for i in v.ravel())
    print((x, z), [(k, n) for k, n in c.most_common(30) if k not in ('air', 'stone', 'dirt', 'deepslate', 'cave_air', 'grass_block', 'tuff', 'andesite', 'granite', 'diorite', 'gravel', 'water', 'coal_ore', 'iron_ore', 'copper_ore', 'bedrock')][:14])
