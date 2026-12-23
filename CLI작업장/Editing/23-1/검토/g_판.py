"""벽 판(겉 판자였던 칸을 같은 면·이어진 것끼리 묶음) 안에 회벽과 가문비 판자가 섞인 것 / 같은 층·같은 면에서 판마다 다른 것 / 남은 짙은 판자(맨 벽) 섞임"""
from cm import *; from scipy import ndimage as ND
from d_붙임 import lab
n0=lambda s:s.split('[')[0][10:]
def main(no):
    w=World(no,'후'); v=World(no,'전'); b=E[no]['box']; o=w.o; nm=np.array(io.REG.names); A=nm[v.V]; B=nm[w.V]; _,out,sol=lab(v); print('##',no,NAMES[no])
    for d,(dx,dz) in DV.items():
        f=np.roll(out,(-dz,-dx),(1,2))&(A=='dark_oak_planks')
        ax=1 if dz else 2; other=2 if ax==1 else 1; R=[]
        for t in range(f.shape[ax]):
            F=np.take(f,t,ax); 
            if F.sum()<3: continue
            l,k=ND.label(F); BB=np.take(B,t,ax)
            for i,s in enumerate(ND.find_objects(l),1):
                m=l[s]==i; c=collections.Counter(BB[s][m].tolist())
                if len(c)>1 and min(c.get('white_terracotta',0),1)+min(c.get('spruce_planks',0),1)+min(c.get('dark_oak_planks',0),1)>1 : R.append(((t+o[2 if ax==1 else 0]),s[0].start+o[1],s[0].stop-1+o[1],s[1].start+(o[0] if ax==1 else o[2]),s[1].stop-1+(o[0] if ax==1 else o[2]),dict(c)))
            # 층(높이)마다 판 색
            for y in range(F.shape[0]):
                c=collections.Counter(BB[y][F[y]].tolist())
                if c.get('white_terracotta',0)>=2 and c.get('spruce_planks',0)>=2: print('   한 줄에 섞임',d,'면',('z','x')[ax-1],t+o[2 if ax==1 else 0],'y',y+o[1],dict(c),'가문비 자리',[int(u)+(o[0] if ax==1 else o[2]) for u in np.nonzero(F[y]&(BB[y]=='spruce_planks'))[0]])
        for r in R: print('   판 안 섞임',d,('z=','x=')[ax-1],r[0],'y',r[1:3],'옆',r[3:5],r[5])
for n in map(int,sys.argv[1:]): main(n)
