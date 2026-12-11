# 옮기기 도구 시험용: 정본의 바다 섬 해역 리전(region·entities)을 이 폴더 시험세계\ 로 복사한다(정본은 읽기만).
# 사용: python -I -X utf8 t0_시험사본.py rx0 rx1 rz0 rz1
import sys, os, shutil
from pathlib import Path
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
DST = Path(__file__).resolve().parent/'시험세계'/'overworld'
rx0, rx1, rz0, rz1 = [int(v) for v in sys.argv[1:5]]
n = 0
for kind in ('region', 'entities'):
    (DST/kind).mkdir(parents=True, exist_ok=True)
    for rx in range(rx0, rx1+1):
        for rz in range(rz0, rz1+1):
            f = OW/kind/f'r.{rx}.{rz}.mca'
            if f.exists(): shutil.copy2(f, DST/kind/f.name); n += 1
(DST.parent/'섬옮기기_적용목록.json').write_text('[]', encoding='utf8')     # 시험 적용 목록도 처음으로
print('복사', n, '파일 →', DST)
