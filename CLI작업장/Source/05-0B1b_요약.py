"""05-0B1b 보고 수치(읽기만): 경계 남긴띠·허용 범위 크기"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
E = np.load(ED/'05-0B1b_경계.npz'); Z = np.load(ED/'05-0B1b_설계.npz'); w = E['창']
zz, xx = np.mgrid[w[1]:w[3], w[0]:w[2]]
R37 = (xx >= 1536) & (xx < 2048) & (zz >= 3584) & (zz < 4096); R47 = (xx >= 2048) & (xx < 2560) & (zz >= 3584) & (zz < 4096)
L = E['남긴띠']; ZM = E['ZM']
o = dict(허용_r37남긴띠=int(Z['LEFT37'].sum()), 허용_r47판둘레=int(Z['NEAR4'].sum()), 칠한칸_r37=int((ZM & R37).sum()), 칠한칸_r47=int((ZM & R47).sum()),
         남긴띠_r37=int((L & R37).sum()), 남긴띠_r47=int((L & R47).sum()), 편집가능=int(Z['EDIT'].sum()),
         r47_칠한범위=dict(x=[int(xx[ZM & R47].min()), int(xx[ZM & R47].max())], z=[int(zz[ZM & R47].min()), int(zz[ZM & R47].max())]))
(QA/'05-0B1b_요약.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf8'); print(json.dumps(o, ensure_ascii=False))
