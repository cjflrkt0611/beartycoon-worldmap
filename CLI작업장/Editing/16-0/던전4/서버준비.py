r"""시험 서버 던전4\서버\ 준비(프로젝트 안 자료만. 정본은 판독.py 가 읽어 둔 기준월드 복사본).
세계 설정 = 던전반복/서버1b/world 의 level.dat·data, 리전 = 기준월드 r.3.8 에 던전4_칸.json '후'를 쓴 것, 데이터팩 = 공용 bt_dungeon(던전옮김 판) + d4(모의).
python -I -X utf8 서버준비.py   (다시 돌리면 리전·데이터팩·점수판을 처음 것으로 되돌림. 서버가 꺼져 있을 때만)"""
import json, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import 칸넣기
REF = HERE.parent / '던전반복/서버1b'; S = HERE / '서버'; W = S / 'world'; OW = W / 'dimensions/minecraft/overworld'
for p in (OW / 'region', OW / 'entities', W / 'datapacks', S / 'in'): p.mkdir(parents=True, exist_ok=True)
if not (W / 'level.dat').exists():
    shutil.copyfile(REF / 'world/level.dat', W / 'level.dat')
    shutil.copyfile(REF / 'cp.txt', S / 'cp.txt'); (S / 'eula.txt').write_text('eula=true\n')
    t = (REF / 'server.properties').read_text(encoding='utf8'); t = re.sub(r'(?m)^server-port=\d+', 'server-port=25621', t); t = re.sub(r'(?m)^management-server-port=\d+', 'management-server-port=25622', t)
    t = re.sub(r'(?m)^pause-when-empty-seconds=.*', 'pause-when-empty-seconds=-1', t); (S / 'server.properties').write_text(t, encoding='utf8')
if (W / 'data').exists(): shutil.rmtree(W / 'data')
shutil.copytree(REF / 'world/data', W / 'data')            # 점수판·예약도 처음 것으로
for f in (OW / 'region').glob('*.mca'): f.unlink()
shutil.copyfile(HERE / '기준월드/region/r.3.8.mca', OW / 'region/r.3.8.mca')
if (HERE / '기준월드/entities/r.3.8.mca').exists(): shutil.copyfile(HERE / '기준월드/entities/r.3.8.mca', OW / 'entities/r.3.8.mca')
r = 칸넣기.put(OW / 'region/r.3.8.mca', json.load(open(HERE / '던전4_칸.json', encoding='utf8'))['칸']); print('칸 넣기', r)
json.dump(r, open(HERE / '넣기4_결과.json', 'w', encoding='utf8'), ensure_ascii=False)
if (W / 'datapacks/bt_dungeon').exists(): shutil.rmtree(W / 'datapacks/bt_dungeon')
print(subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / '만들기4.py'), '합치기', str(W / 'datapacks/bt_dungeon'), *sys.argv[1:2]], capture_output=True, text=True, encoding='utf8'))
