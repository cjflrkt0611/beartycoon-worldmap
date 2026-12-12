# 16-0 12/12 독립 검토 공용(읽기만). 정본 사본(SNAP)과 백업을 읽는다.
import sys, json, time, collections
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).resolve().parent; PRE = WS/'Preview/16-0'
SNAP = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad\snap')
E16 = WS/'Editing/16-0'
JOBS = {
 '엘프고리길': E16/'엘프2/엘프고리길_칸.json', '섬나무_아칼라': E16/'섬나무/아칼라_칸.json', '섬나무_멜레멜레': E16/'섬나무/멜레멜레_칸.json',
 '섬나무_포니': E16/'섬나무/포니_칸.json', '평야_합친': E16/'평야/평야시안_합친_칸.json', '화산동굴2': E16/'화산동굴2/화산동굴2_칸.json'}
def bk(tag): return WS/f'백업/16-0/16-0_{tag}_전/region'
def cells(tag):
    c = json.load(open(JOBS[tag], encoding='utf8')); return c['칸'] if isinstance(c, dict) else c
def ps(s):
    s = s.strip()
    if '[' in s: nm, pr = s[:-1].split('[', 1); p = dict(kv.split('=') for kv in pr.split(',') if kv)
    else: nm, p = s, {}
    return io.REG.get(nm, **p)
K = io.REG.keys; N = io.REG.names
def lut(f): return np.array([bool(f(n)) for n in N])
def box(base, x0, z0, x1, z1):
    if base is SNAP:      # 사본에 없는 이웃 리전은 그때 읽어 더함(세계는 읽기만)
        for a in range(x0//512, x1//512+1):
            for b in range(z0//512, z1//512+1):
                f = SNAP/f'r.{a}.{b}.mca'
                if not f.exists(): f.write_bytes((L.AR/f.name).read_bytes())
    return L.read_box(x0, z0, x1, z1, base=base)
