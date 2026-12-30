"""마을·지역 규모 재기(읽기만): 사람이 지은 칸(art)을 마을 둘레에서 세고, 바이옴 넓이를 잰다"""
import numpy as np, scipy.ndimage as ND
d=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); art=d['art']; gr=d['ground']; bi=d['biome']; bn=[str(b) for b in d['biomes']]; print('box',d['box'])
S={'새벽녘':(3122,3194,190),'매마린':(5208,3103,130),'모락모락':(1070,1080,150),'재투성이':(1000,1570,150),'소곤잎새':(1010,2870,250),'그믐달':(1980,4230,130),'잠긴종':(1630,4220,110),'휘파람SE':(5430,2130,130),'휘파람S':(5067,2214,110),'휘파람W':(4500,1950,150),'휘파람NE':(5420,1470,130),'휘파람NW':(4700,1470,140),'삐거덕':(3063,4466,200),'뭉게굴뚝':(3123,5031,240),'산장언덕':(3750,370,110)}
for n,(x,z,r) in S.items():
    b=np.s_[z-r:z+r,x-r:x+r]; a=art[b]; l,k=ND.label(ND.binary_closing(a,iterations=1)); sz=ND.sum(a,l,range(1,k+1)) if k else []
    big=[(int(s),tuple(int(v)+o for v,o in zip(c[::-1],(x-r,z-r)))) for s,c in zip(sz,ND.center_of_mass(a,l,range(1,k+1))) if s>=60]
    print(n,'지은 칸',int(a.sum()),'60칸 넘는 덩이',len(big),sorted(big,reverse=True)[:26])
