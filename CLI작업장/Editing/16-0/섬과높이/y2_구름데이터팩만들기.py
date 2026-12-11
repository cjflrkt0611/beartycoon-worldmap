# 구름 높이 데이터팩을 만든다(세계 datapacks 에 넣지 않음, 이 폴더 구름데이터팩\ 안에만).
# 26.2 jar 의 data/minecraft/dimension_type/overworld.json 을 그대로 복사하고 구름 높이 한 줄만 바꾼다.
# 사용: python -I -X utf8 y2_구름데이터팩만들기.py [높이, 기본 320]
import zipfile, os, sys, json
from pathlib import Path
H = float(sys.argv[1]) if len(sys.argv) > 1 else 320.0
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
z = zipfile.ZipFile(J)
src = json.loads(z.read('data/minecraft/dimension_type/overworld.json'))
v = json.loads(z.read('version.json'))['pack_version']
old = src['attributes']['minecraft:visual/cloud_height']
src['attributes']['minecraft:visual/cloud_height'] = H
OUT = Path(__file__).resolve().parent/'구름데이터팩'/'beartycoon_clouds'
(OUT/'data/minecraft/dimension_type').mkdir(parents=True, exist_ok=True)
pack = {'pack': {'description': f'BearTycoon 구름 높이 {H:g} (지상 차원, 바닐라 {old:g})', 'min_format': [v['data_major'], v['data_minor']], 'max_format': [v['data_major'], v['data_minor']]}}
(OUT/'pack.mcmeta').write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding='utf8')
(OUT/'data/minecraft/dimension_type/overworld.json').write_text(json.dumps(src, ensure_ascii=False, indent=2), encoding='utf8')
# 바뀐 것이 구름 높이 한 줄뿐인지 대조
a = json.loads(z.read('data/minecraft/dimension_type/overworld.json')); b = json.loads((OUT/'data/minecraft/dimension_type/overworld.json').read_text(encoding='utf8'))
diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
da = [k for k in set(a['attributes']) | set(b['attributes']) if a['attributes'].get(k) != b['attributes'].get(k)]
print('만든 곳', OUT); print('데이터 형식', pack['pack']['min_format'], '바뀐 최상위 키', diff, '바뀐 속성', da, old, '→', H)
