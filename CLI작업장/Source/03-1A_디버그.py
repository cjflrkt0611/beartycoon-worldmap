"""설계3 중간값 점검 (임시). python -I Source/03-1A_디버그.py"""
import runpy, sys
from pathlib import Path
import numpy as np
src = Path(__file__).with_name('03-1A_설계3.py').read_text(encoding='utf8')
src = src.split('# ======================= 마무리')[0] + src.split('# ======================= 마무리')[1].split('def priority_fill')[0]
ns = {'__file__': str(Path(__file__).with_name('03-1A_설계3.py'))}
exec(compile(src, 'dbg', 'exec'), ns)
want, wc = ns['core_design']()
g0 = ns['g0']
pts = [(4860, 1300), (4980, 1295), (5130, 1285), (5270, 1262), (5380, 1195), (5465, 1085), (5530, 975), (5585, 905), (5050, 1250), (5050, 1200), (5000, 1350)]
for x, z in pts:
    print((x, z), 'want', round(float(want[z, x]), 1), 'w', round(float(wc[z, x]), 2), 'g0', g0[z, x], 'dsea', round(float(ns['dsea'][z, x])))
