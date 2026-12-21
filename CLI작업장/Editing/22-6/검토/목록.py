import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import 건물대조 as G
E = G.log_entries()
print(len(E), E[0].keys())
for i, d in enumerate(E):
    if any(k in d['label'] for k in ('분수', '우물', '샘', '물')): print(i, d['label'], d['box'], d.get('n'))
