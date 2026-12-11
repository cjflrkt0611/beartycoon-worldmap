# 26.2 jar 안의 지상 차원 종류·바이옴 파일에서 구름 높이 관련 내용을 읽는다(읽기만).
# 사용: python -I -X utf8 j1_jar보기.py
import zipfile, os, json, re, sys
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
z = zipfile.ZipFile(J)
names = z.namelist()
print('jar 파일 수', len(names))
for n in names:
    if n.startswith('data/minecraft/dimension_type/') and n.endswith('.json') and 'overworld.json' in n:
        print('==', n); print(z.read(n).decode('utf8'))
# 바이옴 파일에 attributes 가 있는지, cloud 관련 키가 있는지
bio = [n for n in names if n.startswith('data/minecraft/worldgen/biome/') and n.endswith('.json')]
print('바이옴 파일', len(bio))
keys = {}
for n in bio:
    d = json.loads(z.read(n))
    for k in d.get('attributes', {}): keys.setdefault(k, []).append(os.path.basename(n)[:-5])
for k, v in sorted(keys.items()): print('바이옴 attributes 키', k, len(v), v[:6])
# 예시 바이옴 하나 전체
for n in ('data/minecraft/worldgen/biome/plains.json',):
    print('==', n); print(z.read(n).decode('utf8')[:3000])
# 다른 곳에서 cloud 문자열이 나오는 데이터 파일
for n in names:
    if n.endswith('.json') and not n.startswith('assets/minecraft/lang'):
        b = z.read(n)
        if b'cloud' in b and 'worldgen/biome' not in n and 'dimension_type' not in n:
            print('cloud 문자열 있는 파일', n)
# 버전 정보
for n in ('version.json',):
    if n in names: print(z.read(n).decode('utf8')[:800])
