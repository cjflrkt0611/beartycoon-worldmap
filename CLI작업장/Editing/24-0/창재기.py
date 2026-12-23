"""새벽녘마을 창 재기(읽기만): 층·면마다 벽 길이, 창 수, 기존 창 높이, 창 없이 이어진 가장 긴 벽"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'22-8/검토')]
from lib import *; from scipy import ndimage as ND
D={'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}
WALLS=('white_terracotta','stone_bricks','mossy_stone_bricks','cracked_stone_bricks','spruce_planks','dark_oak_planks')
def prep(w):
    N=np.array(io.REG.names)[w.V]; nm=io.REG.names
    solid=np.array([bool(boxes(i)) and 'leaves' not in nm[i] for i in range(len(nm))])[w.V]|(np.char.endswith(N.astype(str),'_door'))|(N=='glass_pane')
    seal=ND.binary_dilation(solid,np.ones((3,3,3))); lb,k=ND.label(~seal); out=ND.binary_dilation(lb==lb[-1,0,0],iterations=3,mask=~solid)
    return N,solid,out
sh=lambda a,dz,dx:np.roll(a,(dz,dx),(1,2))
if __name__=='__main__':
    for no in map(int,sys.argv[1:]):
        w=World(no,'후',m=5); N,solid,out=prep(w); b=E[no]['box']; print('==',no,E[no]['label'],b)
        air=~solid; inn=air&~out
        for d,(dx,dz) in D.items():
            f=sh(out,-dz,-dx)&sh(inn,dz,dx)   # 앞은 바깥, 뒤는 실내
            pane=(N=='glass_pane')&sh(out,-dz,-dx); lb,k=ND.label(pane); sp=collections.Counter()
            for c,sl in enumerate(ND.find_objects(lb),1): sp[(sl[0].start+w.o[1],sl[0].stop-1+w.o[1],(sl[2] if dz else sl[1]).stop-(sl[2] if dz else sl[1]).start)]+=1
            wl=f&np.isin(N,WALLS); rows={y+w.o[1]:int(wl[y].sum()) for y in range(len(wl)) if wl[y].sum()>5}
            print(d,'창(아래,위,폭):',dict(sorted(sp.items())),'| 뒤가 방인 벽',rows)
