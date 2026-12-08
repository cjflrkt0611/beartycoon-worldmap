"""창 번호 목록. python -I -X utf8 창목록.py <지역> [x z]  → x z 를 주면 그 자리가 든 창 번호"""
import sys, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
WS_ = s3.windows(s3.SITES[sys.argv[1]])
print('창 수', len(WS_))
if len(sys.argv) > 3:
    x, z = int(sys.argv[2]), int(sys.argv[3])
    print([k for k, (wx, wz) in WS_.items() if wx <= x < wx+128 and wz <= z < wz+128])
else:
    print(WS_)
