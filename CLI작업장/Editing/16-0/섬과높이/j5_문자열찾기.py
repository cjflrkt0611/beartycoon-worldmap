# 26.2 jar 클래스 중 주어진 문자열을 담은 것을 찾고 꺼낸다(읽기만). 사용: j5_문자열찾기.py 문자열 [문자열...]
import zipfile, os, sys
from pathlib import Path
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
OUT = Path(__file__).parent/'jar_클래스'
z = zipfile.ZipFile(J)
keys = [a.encode() for a in sys.argv[1:]]
for n in z.namelist():
    if n.endswith('.class'):
        b = z.read(n)
        hit = [k.decode() for k in keys if k in b]
        if hit:
            print(n, hit); p = OUT/n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
