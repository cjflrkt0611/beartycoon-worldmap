"""정본 세계에서 아무 자리나 읽어 눈높이 그림으로 보여 준다(읽기만).
python -X utf8 보기.py <눈x> <눈y> <눈z> <볼곳x> <볼곳y> <볼곳z> <그림이름.png>
→ Preview/34-0/<그림이름.png> 와, 볼 곳 둘레 땅 높이·윗면 블록 수. 풀·꽃은 그림에 그려지지 않는다."""
from 공 import *
ex,ey,ez,lx,ly,lz=map(float,sys.argv[1:7]); f=sys.argv[7]; PV.mkdir(parents=True,exist_ok=True); m=40
x0,x1=int(min(ex,lx))-m,int(max(ex,lx))+m; z0,z1=int(min(ez,lz))-m,int(max(ez,lz))+m; y0,y1=int(min(ey,ly))-45,int(max(ey,ly))+75; y0,y1=max(y0,-64),min(y1,320)
V=rdw(x0,x1,z0,z1,y0,y1); O=(x0,y0,z0); eyes(V,O,[(f'{int(ex)},{int(ey)},{int(ez)} → {int(lx)},{int(lz)}',(ex,ey,ez),(lx,ly,lz),75)],f,size=(1100,640),cols=1)
h=hmap(V,O); i,j=int(lz)-z0,int(lx)-x0; r=np.s_[max(i-8,0):i+9,max(j-8,0):j+9]; t=names(np.take_along_axis(V,(h-y0)[None],0)[0]); print('볼 곳 땅 높이',int(h[i,j]),'둘레 17×17',int(h[r].min()),'~',int(h[r].max()),collections.Counter(t[r].ravel().tolist()).most_common(6)); print('그림',(PV/f).resolve())
