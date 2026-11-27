"""12-7 조사: 설계도 이름·기준점, 구리 이름, 고칠 건물 유리·사다리 자리."""
import sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib7 import *
import entrycheck as E, passcheck as PC
jb = jar_blocks()
print('jar 블록 수', len(jb), [n for n in sorted(jb) if 'waxed' in n and ('weathered_copper' in n or 'exposed_copper' in n) and not n.endswith(('_door', '_trapdoor', '_bars', '_chain', '_lantern', '_grate', '_bulb', '_chest', '_golem_statue', 'lightning_rod'))])
for k in ('bt_az_alchemy', 'bt_az_shop_obsidian', 'bt_az_house_m', 'bt_aka_h1_fisher', 'bt_aka_h4_smoke', 'bt_vol_v4_temple', 'bt_sp3_p1_powerplant', 'bt_sp_p11_base',
          'bt_sp3_p13_alchemy', 'bt_sp3_p21_arcade', 'bt_sp3_p5_lighthouse', 'bt_sp3_p4_shop_tea', 'bt_sp3_p2_trade', 'bt_des3_d6_alchemy',
          'bt_des3_d15_shrine', 'bt_des3_d8_house_dome', 'bt_lob10_s4_guild_o', 'bt_elf_e2_stump_big'):
    s = Schem(src_path(k))
    bad = sorted({p.split(':')[1].split('[')[0] for p in s.pal} - jb - {'air'})
    print(k, '| 이름:', s.name, '| 크기', s.W, s.H, s.L, '| WEOffset', s.off, 'Offset', s.offset_tag, '| BE', s.nbe, '| jar에 없는 이름', bad, '|', os.path.dirname(s.path)[-30:])
    for b_ in bad:
        print('    ', b_, sum(1 for v in s.blocks().values() if v.split('[')[0] == b_), '칸')
for k in ('bt_des3_d6_alchemy', 'bt_des3_d15_shrine', 'bt_des3_d8_house_dome', 'bt_lob10_s4_guild_o', 'bt_elf_e2_stump_big', 'bt_sp3_p21_arcade'):
    B = Schem(src_path(k)).blocks()
    gl = sorted(p for p, v in B.items() if 'glass' in v or v.startswith('iron_bars'))
    ys = Counter(p[1] for p in gl)
    print('==', k, '유리·철창 종류', Counter(E.nm(B[p]) for p in gl), 'y별', sorted(ys.items()))
    if k in ('bt_elf_e2_stump_big', 'bt_des3_d8_house_dome', 'bt_des3_d15_shrine'):
        print('   자리', [(p, B[p][:40]) for p in gl][:24])
    if k == 'bt_lob10_s4_guild_o':
        for (x, z, f, run) in PC.ladders(B):
            if -15 <= x <= -7 and -31 <= z <= -23:
                print('   사다리', (x, z), f, run[0], '~', run[-1], '위', [(yy, B.get((x, yy, z))) for yy in range(run[-1] + 1, run[-1] + 4)],
                      '옆 위', [((x + dx, run[-1] + 1, z + dz), B.get((x + dx, run[-1] + 1, z + dz)), B.get((x + dx, run[-1], z + dz))) for dx, dz in E.D4.values()])
        print('   다락 둘레 블록', Counter(E.nm(v) for p, v in B.items() if -15 <= p[0] <= -7 and 13 <= p[1] <= 16 and -31 <= p[2] <= -23).most_common(8))
        print('   다락 아래층 유리', [(p, B[p][:30]) for p in gl if -16 <= p[0] <= -6 and -32 <= p[2] <= -22][:20])
