"""05-0A 바이옴 정보(읽기만): 26.2 jar 의 바닐라 바이옴 + 황혼 데이터팩 바이옴 json 에서
기온·강수·기온보정·색(풀·잎·물·하늘·안개)·배경 음악·생성 몹(creature/monster/water)을 뽑는다.
26.2 지표 식물·지면 블록 후보가 blockstates 에 있는지도 같이 적는다.
출력: Editing/05-0A_바이옴정보.json, QA/05-0A_26.2블록목록.json
실행: python -I Source/05-0A_바이옴정보.py"""
import json, zipfile
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
JAR = Path.home()/'AppData/Roaming/.minecraft/versions/26.2/26.2.jar'
DP = WS/'월드/BearTycoon_W07_6000/datapacks/twilight_autumn/data/beartycoon/worldgen/biome'
z = zipfile.ZipFile(JAR); names = z.namelist()
def summ(j):
    at = j.get('attributes', {}); ef = j.get('effects', {})
    def g(k):
        v = at.get(k)
        if isinstance(v, dict): v = v.get('default', v)
        return v
    mus = g('minecraft:audio/background_music')
    if isinstance(mus, dict): mus = mus.get('sound', mus)
    sp = j.get('spawners', {})
    mobs = {c: sorted({e['type'].split(':')[-1] for e in (v if isinstance(v, list) else v.get('entries', v) if isinstance(v, dict) else [])
                       if isinstance(e, dict) and 'type' in e}) for c, v in sp.items()}
    return dict(기온=j.get('temperature'), 강수=j.get('has_precipitation'), 기온보정=j.get('temperature_modifier', 'none'), 습도=j.get('downfall'),
                풀색=ef.get('grass_color'), 풀색보정=ef.get('grass_color_modifier'), 잎색=ef.get('foliage_color'), 마른잎색=ef.get('dry_foliage_color'),
                물색=ef.get('water_color'), 하늘=g('minecraft:visual/sky_color'), 안개=g('minecraft:visual/fog_color'), 물안개=g('minecraft:visual/water_fog_color'),
                음악=mus, 몹=mobs)
out = {}
for n in names:
    if n.startswith('data/minecraft/worldgen/biome/') and n.endswith('.json'):
        out[n.split('/')[-1][:-5]] = summ(json.loads(z.read(n)))
for p in DP.glob('*.json'):
    out[p.stem] = dict(summ(json.loads(p.read_text(encoding='utf8'))), 데이터팩=True)
(ED/'05-0A_바이옴정보.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
bs = sorted(n.split('/')[-1][:-5] for n in names if n.startswith('assets/minecraft/blockstates/'))
WANT = ['short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'wildflowers', 'pink_petals',
        'leaf_litter', 'sweet_berry_bush', 'moss_carpet', 'moss_block', 'dandelion', 'golden_dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
        'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'lilac', 'peony', 'rose_bush', 'sunflower', 'torchflower',
        'open_eyeblossom', 'closed_eyeblossom', 'pale_moss_carpet', 'pale_moss_block', 'cactus', 'cactus_flower', 'podzol', 'coarse_dirt', 'rooted_dirt', 'mud',
        'packed_mud', 'clay', 'gravel', 'cobblestone', 'mossy_cobblestone', 'stone', 'andesite', 'tuff', 'calcite', 'granite', 'diorite', 'snow', 'snow_block',
        'powder_snow', 'sand', 'red_sand', 'terracotta', 'dirt', 'grass_block', 'mycelium', 'suspicious_gravel']
res = {w: (w in bs) for w in WANT}
(QA/'05-0A_26.2블록목록.json').write_text(json.dumps(dict(있음=[w for w in WANT if res[w]], 없음=[w for w in WANT if not res[w]], 블록상태파일수=len(bs)), ensure_ascii=False, indent=1), encoding='utf8')
print('바이옴', len(out), '없는 블록', [w for w in WANT if not res[w]])
for k in ('meadow', 'plains', 'snowy_taiga', 'maple', 'cold_ocean', 'pale_garden', 'badlands', 'stony_peaks'):
    print(k, {a: out[k][a] for a in ('기온', '강수', '풀색', '잎색', '음악', '몹')})
