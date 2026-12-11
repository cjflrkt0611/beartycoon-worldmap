# 26.2 jar 에서 구름 그리기·POI 관련 클래스를 꺼낸다(읽기만, 꺼낸 곳은 jar_클래스\).
import zipfile, os
from pathlib import Path
J = os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar')
OUT = Path(__file__).parent/'jar_클래스'
z = zipfile.ZipFile(J)
for n in z.namelist():
    if n.endswith('.class') and (('Cloud' in n and 'renderer' in n) or n.startswith('net/minecraft/world/entity/ai/village/poi/PoiManager') or n.startswith('net/minecraft/world/entity/ai/village/poi/PoiSection')
                                 or n == 'net/minecraft/world/level/border/WorldBorder.class' or n.startswith('net/minecraft/world/level/border/WorldBorder$Settings')):
        p = OUT/n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(n)); print('꺼냄', n)
for n in ('data/minecraft/worldgen/noise_settings/large_biomes.json', 'data/minecraft/worldgen/noise_settings/overworld.json'):
    if n in z.namelist():
        import json; d = json.loads(z.read(n)); print(n, 'sea_level', d.get('sea_level'), 'noise', d.get('noise'), 'default_fluid', d.get('default_fluid'))
