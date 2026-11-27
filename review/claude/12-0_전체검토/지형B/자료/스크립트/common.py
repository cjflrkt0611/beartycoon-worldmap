import numpy as np, json
from pathlib import Path
M = Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\map')
A = Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\agent4')
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\12-0_전체검토\지형B')
FIG = OUT/'그림'
NM = json.load(open(M/'names.json', encoding='utf8'))
BL = NM['blocks']; BI = NM['biomes']
def load(k, mm=True): return np.load(M/f'{k}.npy', mmap_mode='r' if mm else None)
# 블록 색(위에서 본 지도)
COL = {'grass_block':(110,160,70),'dirt':(134,96,67),'coarse_dirt':(119,85,59),'podzol':(106,75,40),'rooted_dirt':(140,100,70),'mud':(60,56,58),
 'moss_block':(90,110,45),'sand':(219,207,160),'red_sand':(190,103,33),'gravel':(130,126,124),'clay':(160,166,179),'sandstone':(216,203,155),
 'red_sandstone':(186,99,29),'stone':(125,125,125),'andesite':(136,136,137),'diorite':(188,188,188),'granite':(149,103,85),'tuff':(108,109,102),
 'deepslate':(80,80,82),'calcite':(223,224,220),'snow_block':(240,245,250),'powder_snow':(245,248,252),'ice':(145,183,253),'packed_ice':(141,180,250),
 'blue_ice':(116,167,253),'basalt':(80,80,86),'smooth_basalt':(72,72,78),'blackstone':(42,36,41),'magma_block':(142,63,31),'obsidian':(20,18,30),
 'terracotta':(152,94,67),'white_terracotta':(209,178,161),'orange_terracotta':(161,83,37),'yellow_terracotta':(186,133,35),'brown_terracotta':(77,51,35),
 'red_terracotta':(143,61,46),'light_gray_terracotta':(135,107,98),'pale_moss_block':(105,112,100),'mycelium':(111,99,105),'dirt_path':(148,121,65),
 'water':(50,90,200),'lava':(230,100,20),'cobblestone':(120,120,120),'mossy_cobblestone':(105,120,95),'farmland':(110,75,45),'snow':(240,245,250)}
def blockcol():
    lut = np.zeros((len(BL)+1,3),np.uint8)
    for i,n in enumerate(BL):
        c = COL.get(n)
        if c is None:
            if 'terracotta' in n: c=(150,95,70)
            elif 'planks' in n or 'log' in n or 'wood' in n: c=(150,110,60)
            elif 'brick' in n or 'stone' in n: c=(130,125,120)
            elif 'leaves' in n: c=(60,110,40)
            else: c=(170,150,170)
        lut[i]=c
    lut[-1]=(0,0,0)
    return lut
def shade(h, az=315, alt=45, z=1.0):
    h = h.astype(np.float32)
    gy, gx = np.gradient(h)
    a = np.radians(az); e = np.radians(alt)
    nx, ny = -gx*z, -gy*z
    # 빛 방향 (북서 위)
    lx, ly, lz = -np.sin(a)*np.cos(e)*-1, np.cos(a)*np.cos(e)*-1, np.sin(e)
    lx, ly = -0.5, -0.5
    lz = np.sin(e); n = np.sqrt(nx*nx+ny*ny+1)
    s = (nx*lx + ny*ly + lz)/n/np.sqrt(lx*lx+ly*ly+lz*lz)
    return np.clip(s,0,1)
def topcolor(gname, ground, fluid, lava):
    lut = blockcol(); g = gname.copy(); g[g<0]=len(BL)
    rgb = lut[g].astype(np.float32)
    s = shade(ground)[...,None]
    rgb = rgb*(0.45+0.75*s)
    w = (fluid > ground)
    wc = np.where(lava[...,None], np.array([230,100,20],np.float32), np.array([50,90,200],np.float32))
    d = np.clip((fluid-ground).astype(np.float32),0,12)[...,None]/12
    rgb = np.where(w[...,None], wc*(1-0.5*d)+rgb*0.0*(d), rgb)
    return np.clip(rgb,0,255).astype(np.uint8)
# 지역 상자 [x0,z0,x1,z1) — 설정집 실측값(화산·황혼·툰드라) + 위에서 본 그림 판독(나머지). 상자는 겹칠 수 있음.
REG = {
 '화산': (256,227,1940,2010),
 '황혼': (2066,890,3492,1950),
 '툰드라': (3550,100,4825,1293),
 '북동설산': (4825,300,5750,1400),
 '바람': (4150,1400,5650,2450),
 '엘프': (350,2150,1650,3450),
 '로비': (2420,2620,3850,3800),
 '사막': (3980,2560,5900,4320),
 '쌍둥이산': (1400,3500,2100,3990),
 '늪': (1250,3990,2350,4900),
 '바다섬': (2850,4150,4080,5330),
 '중앙들판': (1950,1950,3950,2620),
}
