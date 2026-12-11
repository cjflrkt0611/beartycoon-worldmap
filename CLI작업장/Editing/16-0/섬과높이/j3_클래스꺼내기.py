# 26.2 jar 에서 환경 속성 관련 클래스 몇 개를 꺼내 javap 로 볼 수 있게 둔다(읽기만, 꺼낸 곳은 이 폴더의 jar_클래스\).
import zipfile, os
from pathlib import Path
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
OUT = Path(__file__).parent/'jar_클래스'
z = zipfile.ZipFile(J)
want = ['net/minecraft/world/attribute/EnvironmentAttributes.class', 'net/minecraft/world/attribute/EnvironmentAttribute$Builder.class',
        'net/minecraft/world/attribute/EnvironmentAttribute.class', 'net/minecraft/world/level/dimension/DimensionType.class',
        'net/minecraft/world/level/dimension/DimensionDefaults.class', 'net/minecraft/client/renderer/extract/LevelExtractor.class',
        'net/minecraft/world/attribute/EnvironmentAttributeMap.class', 'net/minecraft/world/level/biome/Biome.class',
        'net/minecraft/core/registries/Registries.class', 'net/minecraft/resources/RegistryDataLoader.class']
for w in want:
    if w in z.namelist():
        p = OUT/w; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(w)); print('꺼냄', w)
    else: print('없음', w)
# 차원 종류를 고친 데이터팩을 경고하는 화면 관련 문자열을 찾는다
keys = [b'experimental', b'Experimental', b'selectWorld.warning.experimental', b'worldgen']
for n in z.namelist():
    if n.startswith('assets/minecraft/lang/en_us.json'):
        t = z.read(n).decode('utf8')
        import json; d = json.loads(t)
        for k, v in d.items():
            if 'xperimental' in k or 'xperimental' in v or 'dimension' in k.lower() and 'warning' in k.lower():
                print('lang', k, '=', v[:200])
