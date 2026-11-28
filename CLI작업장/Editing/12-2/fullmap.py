# -*- coding: utf-8 -*-
"""정본 전체(6000×6000)를 한 장으로: 맨 위 블록 색 + 바이옴 풀·잎·물 색 + 높이 음영. 세계는 읽기만."""
import sys, os, json, glob
W_ = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261128_2014'
os.environ['C12_REGION'] = W_+r'\dimensions\minecraft\overworld\region'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
DST = ROOT/'output'/'월드맵_전체지도'; TAG = '20261128'
hx = lambda s: tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
GR = {'plains': '#91BD59', 'sunflower_plains': '#91BD59', 'forest': '#79C05A', 'flower_forest': '#79C05A', 'birch_forest': '#88BB67', 'dark_forest': '#507A32', 'pale_garden': '#778272', 'meadow': '#83BB6D', 'cherry_grove': '#B6DB61',
      'taiga': '#86B783', 'snowy_taiga': '#80B497', 'snowy_plains': '#80B497', 'frozen_peaks': '#80B497', 'snowy_slopes': '#80B497', 'jagged_peaks': '#80B497', 'grove': '#80B497', 'ice_spikes': '#80B497', 'windswept_hills': '#8AB689', 'windswept_forest': '#8AB689',
      'stony_peaks': '#9ABE4B', 'stony_shore': '#8AB689', 'swamp': '#6A7039', 'mangrove_swamp': '#6A7039', 'desert': '#BFB755', 'badlands': '#90814D', 'wooded_badlands': '#90814D', 'eroded_badlands': '#90814D', 'savanna': '#BFB755', 'savanna_plateau': '#BFB755',
      'jungle': '#59C93C', 'sparse_jungle': '#64C73F', 'bamboo_jungle': '#59C93C', 'beach': '#91BD59', 'river': '#8EB971', 'ocean': '#8EB971', 'warm_ocean': '#8EB971', 'lukewarm_ocean': '#8EB971', 'deep_ocean': '#8EB971', 'cold_ocean': '#8EB971', 'frozen_ocean': '#80B497', 'frozen_river': '#80B497', 'snowy_beach': '#83B593', 'mushroom_fields': '#55C93F', 'old_growth_pine_taiga': '#86B87F', 'old_growth_spruce_taiga': '#86B87F'}
FO = {'plains': '#77AB2F', 'forest': '#59AE30', 'flower_forest': '#59AE30', 'dark_forest': '#59AE30', 'pale_garden': '#878D76', 'meadow': '#63A948', 'cherry_grove': '#B6DB61', 'taiga': '#68A464', 'snowy_taiga': '#60A17B', 'snowy_plains': '#60A17B', 'windswept_hills': '#6DA36B',
      'swamp': '#6A7039', 'mangrove_swamp': '#8DB127', 'desert': '#AEA42A', 'badlands': '#9E814D', 'wooded_badlands': '#9E814D', 'savanna': '#AEA42A', 'jungle': '#30BB0B', 'sparse_jungle': '#3EB80F', 'stony_peaks': '#82AC1E', 'river': '#71A74D', 'ocean': '#71A74D', 'beach': '#77AB2F'}
WA = {'swamp': '#617B64', 'mangrove_swamp': '#3A7A6A', 'warm_ocean': '#43D5EE', 'lukewarm_ocean': '#45ADF2', 'deep_lukewarm_ocean': '#45ADF2', 'cold_ocean': '#3D57D6', 'deep_cold_ocean': '#3D57D6', 'frozen_ocean': '#3938C9', 'frozen_river': '#3938C9', 'meadow': '#0E4ECF', 'cherry_grove': '#5DB7EF', 'pale_garden': '#76889D'}
GRASSY = {'grass_block', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'sugar_cane'}
FOLI = {'oak_leaves', 'dark_oak_leaves', 'jungle_leaves', 'acacia_leaves', 'mangrove_leaves', 'vine'}
FIX = {'spruce_leaves': (62, 98, 62), 'birch_leaves': (86, 112, 57), 'cherry_leaves': (232, 165, 196), 'azalea_leaves': (86, 120, 46), 'flowering_azalea_leaves': (120, 110, 100), 'pale_oak_leaves': (108, 112, 104), 'snow': (240, 245, 250), 'water': (63, 118, 228), 'lava': (230, 100, 20),
       'short_dry_grass': (170, 160, 90), 'tall_dry_grass': (170, 160, 90), 'dead_bush': (130, 100, 60), 'lily_pad': (40, 110, 45), 'cactus': (80, 120, 50), 'wheat': (190, 170, 80), 'hay_block': (200, 170, 40), 'moss_carpet': (90, 110, 45), 'pale_moss_carpet': (105, 112, 100), 'leaf_litter': (150, 110, 60),
       'wildflowers': (190, 190, 120), 'pink_petals': (230, 170, 200), 'dandelion': (150, 180, 70), 'poppy': (150, 150, 70), 'red_mushroom_block': (180, 40, 35), 'brown_mushroom_block': (145, 110, 80), 'mushroom_stem': (200, 195, 185), 'ice': (145, 183, 253), 'packed_ice': (141, 180, 250), 'blue_ice': (116, 167, 253)}
def render():
    d = read_box('전체_'+TAG, 0, 0, 6000, 6000, procs=10)
    names = [str(s) for s in d['names']]; bn = [str(s) for s in d['biomes']]
    cust = {}
    for f in glob.glob(W_+r'\datapacks\*\data\*\worldgen\biome\*.json'):
        e = json.load(open(f, encoding='utf8')).get('effects', {}); cust[os.path.basename(f)[:-5]] = e
    def table(T, key, default):
        out = []
        for b in bn:
            if b in cust and cust[b].get(key): out.append(hx(cust[b][key]))
            else: out.append(hx(T.get(b, default)))
        return np.array(out+[hx(default)], np.float32)
    gt, ft, wt = table(GR, 'grass_color', '#8EB971'), table(FO, 'foliage_color', '#59AE30'), table(WA, 'water_color', '#3F76E4')
    bi = np.where(d['biome'] < 0, len(bn), d['biome'])
    tn = d['topname']; top = d['top'].astype(np.float32); gnd = d['ground'].astype(np.float32)
    lut = np.array([FIX.get(n) or color_of(n) for n in names]+[(0, 0, 0)], np.float32)
    rgb = lut[np.where(tn < 0, len(names), tn)]
    isin = lambda S: np.isin(tn, [names.index(n) for n in S if n in names])
    m = isin(GRASSY); rgb[m] = gt[bi][m]*0.80
    m = isin(FOLI); rgb[m] = ft[bi][m]*0.62
    wet = (tn == names.index('water')) | (d['fluid'] >= d['top']) & ~d['lava'] & (d['fluid'] > d['ground'])
    s = shade(np.where(wet, 62, top))
    out = rgb*(0.50+0.72*s[..., None])
    dep = np.clip((top-gnd), 0, 24)/24
    wc = wt[bi]*(1-0.45*dep[..., None])
    out = np.where(wet[..., None], wc, out)
    out = np.clip(out, 0, 255).astype(np.uint8)
    print('세계 높이 범위', d['ground'].min(), d['top'].max(), '빈 칸', int((d['top'] == NONE).sum()))
    return d, out
def stand(d, x, z, R=8, natural=False):
    """(x,z) 둘레에서 하늘이 열리고 물이 아닌 설 자리. 반환 x, y(발), z, 발밑 블록, 바이옴"""
    names = d['names']; best = None
    for r in range(0, R+1):
        for dz in range(-r, r+1):
            for dx in range(-r, r+1):
                if max(abs(dx), abs(dz)) != r: continue
                X, Z = x+dx, z+dz
                if not (0 <= X < 6000 and 0 <= Z < 6000): continue
                g = int(d['ground'][Z, X]); t = int(d['top'][Z, X])
                if g == NONE or d['fluid'][Z, X] > g: continue
                if natural and str(names[d['gname'][Z, X]]) not in ('grass_block', 'dirt', 'stone', 'sand', 'podzol', 'coarse_dirt', 'red_sand', 'terracotta', 'gravel'): continue
                if t-g <= 1:
                    return X, g+1, Z, str(names[d['gname'][Z, X]]), str(d['biomes'][d['biome'][Z, X]])
    return None
REGN = [('화산', 1080, 760), ('황혼의 숲', 2700, 1150), ('툰드라', 4150, 300), ('북동 설산', 5350, 760), ('바람 고원', 5000, 2130), ('엘프 숲', 700, 3240), ('로비 고원', 3100, 2930), ('사막', 4700, 3120), ('쌍둥이산', 1450, 3640), ('늪', 1650, 4700), ('바다 섬', 3400, 4780), ('중앙 들판', 2600, 2330)]
PLACES = [('로비 광장', 3076, 3214), ('화산 정상', 1048, 1204), ('화산마을 터', 1190, 1255), ('미니화산', 1115, 404), ('화산 온천', 995, 695),
          ('엘프마을(고리 안)', 1030, 2870), ('엘프 고목', 1125, 2745), ('엘프 호수', 1460, 2900), ('황혼 운석호', 2930, 1490), ('본류 발원 호수·폐허 섬', 3699, 1549),
          ('북부 설산 최고봉', 3664, 340), ('얼음 칼날', 4069, 614), ('결빙 협곡 석교', 3947, 862), ('툰드라 성채', 4420, 600), ('툰드라–바람 C 다리', 4694, 1894), ('바람마을(중앙 고원)', 5030, 1760), ('바람 북동 고원', 5252, 1640), ('유성의 폭포 동굴 입구', 4365, 1967),
          ('큰 피라미드', 4968, 3492), ('작은 피라미드', 5185, 3450), ('사막마을 터', 5160, 3700), ('사막 동쪽 아치', 5520, 3430), ('사막 남쪽 아치', 5015, 3975),
          ('쌍둥이산 서봉', 1748, 3792), ('쌍둥이산 동봉', 1838, 3787), ('보스 제단', 1768, 3852), ('사토리 벚꽃 연못', 1844, 3865), ('늪·마술학원 부지', 1783, 4440),
          ('버려진 섬', 3000, 4450), ('아칼라 섬', 3720, 4450), ('멜레멜레 섬', 3820, 5080), ('포니 섬', 3100, 5080), ('스팀 발전소', 3093, 5035)]
FIXTP = {}
def labeled(im, d):
    im = im.convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); S = 0.5
    for v in range(0, 6001, 500):
        p = min(int(v*S), im.width-1)
        dr.line([(p, 0), (p, im.height)], fill=(255, 255, 255, 70), width=1); dr.line([(0, p), (im.width, p)], fill=(255, 255, 255, 70), width=1)
    f = FN(20, True)
    for v in range(0, 6000, 500):
        p = int(v*S)
        for yy in (2, im.height-28): dr.text((p+4, yy), f'x {v}', fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
        for xx in (4, im.width-92): dr.text((xx, p+26 if v == 0 else p+3), f'z {v}', fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    dr.text((im.width//2-70, 34), '북 (z 작아짐)', fill=(255, 255, 255, 255), font=FN(22, True), stroke_width=3, stroke_fill=(0, 0, 0, 255))
    used = []
    def free(b):
        return all(b[2] < u[0] or b[0] > u[2] or b[3] < u[1] or b[1] > u[3] for u in used) and b[0] > 100 and b[1] > 62 and b[2] < im.width-100 and b[3] < im.height-34
    fr = FN(40, True)
    for nme, x, z in REGN:
        w = dr.textlength(nme, font=fr); X, Y = x*S-w/2, z*S-24
        dr.text((X, Y), nme, fill=(255, 255, 255, 235), font=fr, stroke_width=4, stroke_fill=(20, 20, 20, 230)); used.append((X-4, Y-2, X+w+4, Y+50))
    fp = FN(21, True); rows = []
    for nme, x, z in PLACES:
        st = stand(d, x, z, natural=(nme == '스팀 발전소'), R=30 if nme == '스팀 발전소' else 8) or stand(d, x, z, R=70)
        if nme in FIXTP: st = FIXTP[nme]
        if st is None: print('설 자리 못 찾음 → 뺌', nme, x, z); continue
        X, Y = x*S, z*S; w = dr.textlength(nme, font=fp); h = 26; placed = None
        MAN = {'쌍둥이산 서봉': (-w-14, -34), '쌍둥이산 동봉': (16, -44), '보스 제단': (-w-14, 2), '사토리 벚꽃 연못': (16, 6)}
        for ox, oy in ([MAN[nme]] if nme in MAN else []) + list(((9, -13), (-w-9, -13), (-w/2, -34), (-w/2, 9), (9, -34), (9, 8), (-w-9, -34), (-w-9, 8), (14, -56), (-w-14, 30), (-w/2, -58), (-w/2, 32))):
            b = (X+ox-2, Y+oy-1, X+ox+w+2, Y+oy+h)
            if free(b): placed = (X+ox, Y+oy, b); break
        if placed is None: placed = (X+9, Y-13, (X+7, Y-14, X+11+w, Y+13)); print('겹침 남음', nme)
        used.append(placed[2]); used.append((X-6, Y-6, X+6, Y+6))
        dr.line([(X, Y), (placed[0]+(0 if placed[0] > X else w), placed[1]+13)], fill=(0, 0, 0, 200), width=2)
        dr.ellipse([X-5, Y-5, X+5, Y+5], fill=(255, 60, 40, 255), outline=(255, 255, 255, 255), width=2)
        dr.text((placed[0], placed[1]), nme, fill=(255, 255, 255, 255), font=fp, stroke_width=3, stroke_fill=(0, 0, 0, 255))
        rows.append((nme, x, z, st))
    return Image.alpha_composite(im, ov).convert('RGB'), rows
if __name__ == '__main__':
    d, out = render()
    # 동굴 입구 홀은 땅속이라 열 판독으로는 못 찾는다 → 3차원으로 직접 확인
    V, keys = read_volume('전체_동굴입구', 4355, 1957, 4376, 1978, 70, 90)
    nm = [k.split('[')[0].split(':')[-1] for k in keys]; col = [nm[V[y-70, 1967-1957, 4365-4355]] for y in range(74, 84)]
    print('동굴 입구 (4365, y74..83, 1967):', col)
    if col[3] != 'air' and col[4].endswith('air') and col[5].endswith('air'): FIXTP['유성의 폭포 동굴 입구'] = (4365, 78, 1967, col[3], str(d['biomes'][d['biome'][1967, 4365]]))
    else: PLACES[:] = [p for p in PLACES if p[0] != '유성의 폭포 동굴 입구']; print('동굴 입구 확인 실패 → 뺌')
    bi = d['biome']; print('남서 바다 (900,5400) 바이옴', str(d['biomes'][bi[5400, 900]]), '맨 위', str(d['names'][d['topname'][5400, 900]]), '(1300,5700)', str(d['biomes'][bi[5700, 1300]]), str(d['names'][d['topname'][5700, 1300]]), d['top'][5700, 1300], d['ground'][5700, 1300])
    big = Image.fromarray(out); p4 = DST/f'전체지도_{TAG}_큰판.png'; big.save(p4, optimize=True)
    if p4.stat().st_size > 30*1024*1024:
        os.remove(p4); p4 = DST/f'전체지도_{TAG}_큰판.jpg'; big.save(p4, quality=92)     # 방금 내가 만든 파일만 바꿔 저장
    print('큰판', p4.name, p4.stat().st_size//1024, 'KB')
    small = big.resize((3000, 3000), Image.BOX); small.save(DST/f'전체지도_{TAG}.png', optimize=True)
    lab, rows = labeled(small, d); lab.save(DST/f'전체지도_{TAG}_이름표.png', optimize=True)
    json.dump([dict(이름=n, x=x, z=z, tp=list(st[:3]), 발밑=st[3], 바이옴=st[4]) for n, x, z, st in rows], open(ED/'전체지도_자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    L = ['# 전체 지도 — 가는 법 (2026-11-28)', '',
         '> **이 지도는 정본 백업 `BearTycoon_W07_건축배치_정본_20261128_2014` 을 읽어 그린 것입니다. 오늘 반영 전인 M6(서봉 정상)·M10(화산 평지)·M15(용암 수로)는 들어 있지 않습니다.** 반영 뒤에는 `CLI작업장/Editing/12-2/fullmap.py` 의 세계 경로와 날짜만 바꿔 다시 그리면 됩니다.', '',
         '- 깨끗한 지도: `전체지도_20261128.png` (3000×3000, 1점 = 2칸)', '- 이름표 지도: `전체지도_20261128_이름표.png` (500칸 격자, 가장자리에 x·z 숫자)', f'- 큰 판: `{p4.name}` (6000×6000, 1점 = 1칸 — 그림의 (가로, 세로) 점 위치가 곧 (x, z))',
         '- 북쪽(z 작은 쪽)이 위, 서쪽(x 작은 쪽)이 왼쪽입니다. 맨 위 블록 기준이라 나무·건물 지붕이 보입니다. 풀·잎·물 색은 바이옴 색(황혼 단풍 바이옴은 데이터팩 값)입니다.',
         '- `/tp` 자리는 이 백업에서 발밑 블록을 판독한 것입니다(하늘이 열린 땅, 물 아님). 게임 안에서 직접 가 본 것은 아닙니다(미실행).', '',
         '| 곳 | 지도 위 점 (x, z) | 명령 | 발밑 블록 | 바이옴 | 비고 |', '|---|---|---|---|---|---|']
    NOTE = {'유성의 폭포 동굴 입구': '땅속 동굴 홀(위 두 칸 빈 것 확인). 바람 고원으로 오르는 길', '스팀 발전소': '건물 옆 땅', '로비 광장': '분수 서쪽 풀밭', '화산 정상': '가장 높은 곳 Y299. 분화구 용암은 북쪽 100칸, 주의', '쌍둥이산 서봉': '꼭대기 바위(M6 반영 전 모습)', '큰 피라미드': '꼭대기', '작은 피라미드': '꼭대기',
            '북부 설산 최고봉': '꼭대기 얼음', '툰드라–바람 C 다리': '다리 위', '엘프 고목': '밑동 옆', '보스 제단': '보스 바닥 한가운데', '포니 섬': '스팀 건물 바닥'}
    for n, x, z, st in rows:
        mv = '' if (st[0], st[2]) == (x, z) else f'점에서 {max(abs(st[0]-x), abs(st[2]-z))}칸 옆(설 수 있는 가장 가까운 땅)'
        L.append(f'| {n} | {x}, {z} | `/tp @s {st[0]} {st[1]} {st[2]}` | {st[3]} | {st[4]} | {"; ".join(t for t in (NOTE.get(n, ""), mv) if t)} |')
    L += ['', '## 지역 이름(큰 글자)', '', '화산 · 황혼의 숲 · 툰드라 · 북동 설산 · 바람 고원 · 엘프 숲 · 로비 고원 · 사막 · 쌍둥이산 · 늪 · 바다 섬 · 중앙 들판 — 지역 가운데쯤에 적었고 경계선은 그리지 않았습니다.', '',
          '## 이름을 넣지 않은 것', '', '- 황혼 호숫가 사당(2750,1512), 중서부 이끼 석재 폐허(2277,2179): 구조물은 있지만 이름이 추정이라 뺐습니다.', '- 마을 건물은 정본에 대부분 없어(09-2 정리) 마을은 "터"·"부지"로 적었습니다.', '',
          '## 근거', '', '- 자리·이름: `review/claude/12-0_전체검토/지형A/자리목록.md`, `지형A_보고.md`, `12-0_개선안_선택표.md`(스팀 발전소 3093,5035), 설정집.', '- 좌표는 모두 이 백업에서 다시 판독했습니다.']
    (DST/f'전체지도_{TAG}_가는법.md').write_text(chr(10).join(L)+chr(10), encoding='utf8')
    for n, x, z, st in rows: print(n, x, z, '→', st)
    lab.crop((500, 1650, 1300, 2150)).save(ED/'v_full_a.png'); lab.crop((1750, 100, 2850, 1050)).save(ED/'v_full_b.png'); lab.crop((300, 200, 1100, 800)).save(ED/'v_full_c.png'); big.crop((2876, 3064, 3276, 3364)).resize((800, 600), Image.NEAREST).save(ED/'v_full_d.png')
