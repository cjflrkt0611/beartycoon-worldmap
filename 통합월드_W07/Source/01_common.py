import numpy as np, json, pathlib
U=pathlib.Path('/mnt/user-data/uploads/베어타이쿤 월드맵')
W=pathlib.Path('/home/claude/work')
pal=json.load(open(U/'통합월드_W01/Editing/palette.json',encoding='utf-8-sig'))
names=[p['Name'].split(':')[-1] for p in pal]
biomes=json.load(open(U/'통합월드_W01/Editing/biomes.json',encoding='utf-8-sig'))
def A(k): return np.load(W/f'work/rb_{k}.npy',mmap_mode='r') if (W/f'work/rb_{k}.npy').exists() else np.load(W/f'rb_{k}.npy',mmap_mode='r')
IDS={1:'D 화산',2:'C 엘프',3:'T 황혼',4:'TN 툰드라',5:'B 바람',6:'A 로비',7:'E 사막',8:'포니',9:'멜레멜레',10:'아칼라',11:'버려진 섬',12:'TM 쌍둥이산·늪'}
def nid(n): return [i for i,x in enumerate(names) if x==n]
def isin_names(arr,ns): 
    ids=[i for i,x in enumerate(names) if x in ns]; return np.isin(arr,ids)
