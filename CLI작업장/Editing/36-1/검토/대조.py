import hashlib,sys,os,zlib,gzip
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
N=Path(r'C:\Users\처리\AppData\Roaming\.minecraft\saves\BearTycoon_W07_건축배치'); P=Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261230_1839')
def ls(R): return {str(f.relative_to(R)):f for f in R.rglob('*') if f.is_file()}
a,b=ls(N),ls(P); print('파일',len(a),len(b)); print('정본에만',[k for k in a if k not in b][:20]); print('사본에만',[k for k in b if k not in a][:20])
def h(f): 
    with open(f,'rb') as q: return hashlib.file_digest(q,'md5').hexdigest()
K=[k for k in a if k in b]
with ThreadPoolExecutor(8) as ex: d=list(ex.map(lambda k:h(a[k])!=h(b[k]),K))
D=[k for k,v in zip(K,d) if v]; print('다른 파일',len(D)); [print(k,a[k].stat().st_size,b[k].stat().st_size) for k in D]
