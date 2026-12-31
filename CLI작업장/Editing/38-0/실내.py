"""38-0 새벽녘 건물 실내 재기·보기(정본 읽기만). python 실내.py 재기 | 보기 <저장> <번호…>"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.','../22-0','../../Source']
from 공용 import *; import scipy.ndimage as ND, 건물대조 as GG; from multiprocessing import Pool
이름={2:'목수네 집',3:'대장간',4:'길드 회관',6:'교역관',7:'풍차',8:'언덕 위 서재',9:'연구소',10:'탑 여관',11:'큰 식당',20:'모퉁이 상점'}
def 상자(i): b=GG.log_entries()[i]['box']; return min(b['x1'],b['x2']),max(b['x1'],b['x2']),min(b['z1'],b['z2']),max(b['z1'],b['z2']),b['y1'],b['y2']
def 읽기(i,m=2):
    x0,x1,z0,z1,y0,y1=상자(i); b=(x0-m,x1+m+1,z0-m,z1+m+1,y0-2,y1+3); V=rdw(*b); return V,np.array(io.REG.names).astype(str),(b[0],b[4],b[2])
가구=('chest','barrel','_bed','crafting_table','furnace','smoker','anvil','loom','lectern','bookshelf','cauldron','composter','_table','stonecutter','grindstone','brewing_stand','flower_pot','potted','candle','_carpet','painting','decorated_pot','bell','_shelf','banner','item_frame','enchanting','jukebox','note_block','hay_block','_head','cake')
넓힘={6:[(90,3,11,12,40)]}
def 방(i,V=None,nm=None):
    if V is None: V,nm,O=읽기(i)
    has=lambda *w:np.array([any(q in n for q in w) for n in nm]+[False])[V]; air=np.array([n in('air','cave_air','light','void_air') for n in nm]+[False])[V]; thin=has('_carpet','torch','lantern','_sign','banner','candle','_button','_pressure','potted','flower_pot')
    pas=air|thin; hard=~pas&~has('water','ladder'); up=np.zeros_like(pas); up[:-1]=pas[1:]; ok=np.zeros_like(pas); ok[1:]=(pas&up)[1:]&hard[:-1]
    roof=np.flip(np.cumsum(np.flip(hard,0),0),0)>0; r=ok&roof&~has('_leaves'); wall=np.zeros_like(r)
    # 바깥 처마 밑은 뺌: 사방으로 벽을 만나는 칸
    H=hard|has('_door','_pane','glass'); c=0
    for ax,rev in((1,0),(1,1),(2,0),(2,1)):
        A=np.flip(H,ax) if rev else H; A=np.maximum.accumulate(A|np.roll(A,-1,0),ax); c=c+(np.flip(A,ax) if rev else A)
    r0_=r.copy(); r&=c==4
    for y_,x0_,x1_,z0_,z1_ in 넓힘.get(i,[]): r[y_-상자(i)[4]+2,z0_:z1_+1,x0_:x1_+1]|=r0_[y_-상자(i)[4]+2,z0_:z1_+1,x0_:x1_+1]   # 벽 대신 기둥만 선 아케이드(m=1 칸)
    return r,has(*가구),hard,has('_door')
def 재기(i):
    V,nm,O=읽기(i); r,f,h,d=방(i,V,nm); L=[]
    for y in range(r.shape[0]):
        n=int(r[y].sum())
        if n>=25: near=f[y:y+3].any(0)&ND.binary_dilation(r[y],iterations=1); L.append((y+O[1],n,int(near.sum())))
    import collections; c=collections.Counter(nm[V[f&ND.binary_dilation(r,iterations=2)]]); return i,이름[i],O,L,c.most_common(14)
def 보기(i):
    from 사람그림 import draw; V,nm,O=읽기(i,6); r,f,h,d=방(i,V,nm); R=[]
    for y in range(r.shape[0]):
        n=int(r[y].sum())
        if n<40 or (R and y-R[-1][0]<3 and n<=R[-1][1]): continue
        if R and y-R[-1][0]<3: R.pop()
        R.append((y,n))
    T=[]
    for y,n in R:
        l,k=ND.label(ND.binary_dilation(r[y])&~h[y]&~h[y+1]); c=np.bincount((l*r[y]).ravel()); c[0]=0; l=l==c.argmax(); P=np.argwhere(l&r[y]); 
        # 가장 먼 두 칸: 구석에서 맞은편으로
        q=P[np.argmax(((P-P.mean(0))**2).sum(1))]; t=P[np.argmax(((P-q)**2).sum(1))]
        for a,b in((q,t),(t,q)): e=(O[0]+a[1]+.5,O[1]+y+1.62,O[2]+a[0]+.5); T.append((draw(V,O,[],e,(O[0]+b[1]+.5,O[1]+y+.9,O[2]+b[0]+.5),82,(560,360),title=f'{i} {이름[i]} y{y+O[1]} · {n}칸',ss=1)))
    return T
if __name__=='__main__':
    if sys.argv[1]=='재기':
        with Pool(5) as p:
            for i,n,O,L,c in p.map(재기,이름): print(i,n,O); print('  층(y,칸,가구 붙은 칸)',L); print('  ',c)
    else:
        ks=list(map(int,sys.argv[3:]))
        with Pool(5) as p: A=[t for T in p.map(보기,ks,chunksize=1) for t in T]
        n=4; I=Image.new('RGB',(560*n,360*-(-len(A)//n))); [I.paste(a,(i%n*560,i//n*360)) for i,a in enumerate(A)]; I.save(sys.argv[2]); print(I.size)
