"""철거 자리 + 둘레 24칸: 던전풍 블록, 묻힌 빈굴(전/후·원래), 물, 뜬 식물·모래, 표면 이어짐, 위에서 본 그림"""
import sys,collections,json; from pathlib import Path
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Source')); import numpy as np,b31_io as io,b94_lib as L,importlib; C=importlib.import_module('12-13_공통'); from scipy import ndimage as ND; from PIL import Image,ImageDraw,ImageFont
def ps(s):
    n,_,q=s.strip().partition('['); return io.REG.get(n,**dict(t.split('=') for t in q[:-1].split(','))) if q else io.REG.get(n)
B={1:(3627,3722,2435,2555,'왕묘'),2:(4401,4475,3624,3705,'기계 무덤'),3:(3754,3838,693,769,'얼음 굴'),4:(1783,1858,4355,4426,'늪 저장고'),5:(2867,2938,1295,1378,'별똥 샘'),6:(508,595,2687,2778,'뿌리 서고'),7:(3009,3087,4285,4359,'밀수굴'),8:(2131,2202,2694,2755,'옛 왕묘')}
N=int(sys.argv[1]); x0,x1,z0,z1,t=B[N]; m=40; o=(x0-m,-64,z0-m); hi=(x1+m+1,320,z1+m+1)
V=C.load_box(L.AR,o[0],hi[0],o[2],hi[2],-64,300); A=C.load_box(WS/'백업/15-1/23-0_던전철거_전/region',o[0],hi[0],o[2],hi[2],-64,300)
d=np.load(WS/'Editing/23-0/철거_목록.npz'); c=d['c']; k=(c[:,0]>=x0-1)&(c[:,0]<=x1+1)&(c[:,2]>=z0-1)&(c[:,2]<=z1+1); q=c[k]; M=np.zeros(V.shape,bool); M[q[:,1]+64,q[:,2]-o[2],q[:,0]-o[0]]=1
nm=np.array(io.REG.names+['?']) ; NV=nm[V]; print('##',N,t,'칸',int(M.sum()),'y',q[:,1].min(),q[:,1].max())
H,Z,X=V.shape; box=np.zeros((Z,X),bool); box[m-24:Z-m+24,m-24:X-m+24]=1
ART=np.array([any(s in n for s in('deepslate_tile','deepslate_brick','polished','chiseled','bricks','brick_','cut_copper','redstone','iron_','lantern','chest','barrel','button','lever','pressure','bookshelf','piston','observer','repeater','comparator','dispenser','dropper','hopper','command','bulb','_door','trapdoor','torch','candle','ladder','stairs','_slab','_wall','glass','sculk','spawner','amethyst','soul_','carpet','wool','sign','banner','head','skull','pot','planks','fence','rail','tripwire','target','note_block','lamp','barrier','light','structure','concrete','end_rod','chain','copper','campfire','quartz','prismarine','purpur','bars')) and n not in('lightning_rod',) and 'bricks' not in('x',) for n in nm])
r=ART[V]&box; lo=dict(collections.Counter(NV[r].tolist()).most_common(16)); print(' 사람이 만든 블록(둘레 24칸)',int(r.sum()),lo)
l,n=ND.label(ND.binary_dilation(r,np.ones((3,3,3)),iterations=2)); 
for i,s in enumerate(ND.find_objects(l),1):
    e=r[s]&(l[s]==i); print('   묶음',int(e.sum()),'x',s[2].start+o[0],s[2].stop+o[0],'y',s[0].start-64,s[0].stop-64,'z',s[1].start+o[2],s[1].stop+o[2],dict(collections.Counter(NV[s][e].tolist()).most_common(4)),'목록 칸',int((M[s]&e).sum()),'백업에도',int((A[s]==V[s])[e].sum())) if i<=14 else None
air=np.array([x.endswith('air') for x in nm]); flu=np.array([C.FLUID(x) for x in nm]); pl=np.array([C.PLANT(x) or x.endswith('_leaves') or x=='vine' for x in nm]); op=(air|flu|pl)[V]
g=~op; top=np.where(g.any(0),H-1-np.argmax(g[::-1],0),0); Y=np.arange(H)[:,None,None]
under=op&(Y<top[None]); w=under&box; l,n=ND.label(op); sky=l[-1,0,0]; sz=np.bincount(l.ravel())
print(' 묻힌 빈칸: 하늘과 안 이어진 빈굴',[(int(sz[i]),(int(s[2].start+o[0]),int(s[0].start-64),int(s[1].start+o[2])),(int(s[2].stop+o[0]),int(s[0].stop-64),int(s[1].stop+o[2])),'목록 칸',int((M[s]&(l[s]==i)).sum()),dict(collections.Counter(NV[s][l[s]==i].tolist()).most_common(3))) for i,s in enumerate(ND.find_objects(l),1) if i!=sky and (l[s]==i).any() and (box[s[1:]].any()) and sz[i]>=8 and M[s].any()][:12])
print(' 목록 칸 가운데 지금 빈칸·물이면서 땅거죽 아래',int((M&under).sum()),collections.Counter(NV[M&under].tolist()).most_common(5),'y',dict(sorted(collections.Counter(((np.nonzero(M&under)[0]-64)//5*5).tolist()).items())))
# 뜬 것
P=np.array([C.PLANT(x) and x not in('vine','glow_lichen','snow','lily_pad','hanging_roots','cave_vines','pale_hanging_moss','cobweb') for x in nm]); fall=np.array([x in('sand','red_sand','gravel') or x.endswith('concrete_powder') for x in nm]); sup=np.vstack([op[:1],op[:-1]]); nr=ND.binary_dilation(M,np.ones((3,3,3)))
f=P[V]&(air|flu)[np.vstack([V[:1],V[:-1]])]&nr&box[None]; f&=~np.isin(NV,['kelp','kelp_plant','seagrass','tall_seagrass']); print(' 뜬 식물',int(f.sum()),[(int(x+o[0]),int(y-64),int(z+o[2]),NV[y,z,x]) for y,z,x in np.argwhere(f)[:8]])
f=fall[V]&sup&nr&box[None]; print(' 받침 없는 모래·자갈',int(f.sum()),[(int(x+o[0]),int(y-64),int(z+o[2]),NV[y,z,x],NV[y-1,z,x]) for y,z,x in np.argwhere(f)[:8]])
f=(NV=='snow')&sup&nr; print(' 뜬 눈',int(f.sum()),'풀밭 snowy 어긋남',sum(1 for y,z,x in np.argwhere((NV=='grass_block')&nr) if (io.REG.props[V[y,z,x]]['snowy']=='true')!=(NV[y+1,z,x] in('snow','snow_block','powder_snow'))))
f=(NV=='dirt')&nr&box[None]&np.vstack([(air|pl)[V][1:],np.zeros((1,Z,X),bool)]); print(' 드러난 흙(dirt)',int((f&M).sum()),[(int(x+o[0]),int(y-64),int(z+o[2])) for y,z,x in np.argwhere(f&M)[:5]])
f=NV=='water'; e=f&nr; ad=np.zeros(V.shape,bool)
for a,s in((1,1),(1,-1),(2,1),(2,-1),(0,-1)): ad|=np.roll(air[V],s,a)
src=np.array([x=='water' and io.REG.props[i].get('level','0')=='0' if i<len(io.REG.names) else False for i,x in enumerate(nm)]); print(' 옆이 빈 물(새는 곳)',int((e&ad&src[V]).sum()),[(int(x+o[0]),int(y-64),int(z+o[2])) for y,z,x in np.argwhere(e&ad&src[V])[:6]])
# 거죽
S=M.any(0); hT=top.astype(int); gr=np.zeros((Z,X),int)
for a in(0,1): gr=np.maximum(gr,np.abs(hT-np.roll(hT,1,a)))
sf=M[np.clip(top,0,H-1),np.arange(Z)[:,None],np.arange(X)[None]]; rim=ND.binary_dilation(sf,iterations=6)&~sf&box
topn=nm[np.take_along_axis(V,top[None],0)[0]]
fmt=lambda K:{a:round(c_/max(int(K.sum()),1),2) for a,c_ in collections.Counter(topn[K].tolist()).most_common(8)}
e=ND.binary_dilation(sf)&~sf; ed=[]
for z,x in np.argwhere(sf):
    for a,b in((0,1),(1,0),(0,-1),(-1,0)):
        if not sf[z+a,x+b]: ed.append(abs(int(hT[z,x]-hT[z+a,x+b])))
print(' 다시 놓인 거죽 칸',int(sf.sum()),'재질',fmt(sf),'\n   둘레',fmt(rim),'\n   이음 높이차',dict(sorted(collections.Counter(ed).items())),'단차 4↑ 안',int((gr[sf]>=4).sum()),'둘레',int((gr[rim]>=4).sum()))
# 그림: 전/후 위에서 + 자리 테
def im(V_,box=True):
    n_=nm[V_]; vis=~air[V_]; t_=H-1-np.argmax(vis[::-1],0); t2=np.take_along_axis(V_,t_[None],0)[0]; col=np.array([C.color_of(x) for x in nm],float)[t2]; gx=t_-np.roll(t_,1,1); gz=t_-np.roll(t_,1,0); sh=np.clip(1+(gx+gz)*.09,.55,1.4); return Image.fromarray(np.clip(col*sh[...,None],0,255).astype(np.uint8)).resize((X*4,Z*4),0)
F=ImageFont.truetype('malgun.ttf',18); I=Image.new('RGB',(X*8+8,Z*4+26),'white')
for j,(a,b) in enumerate((('철거 전',A),('지금',V))):
    p=im(b); dr=ImageDraw.Draw(p); dr.rectangle(((x0-o[0])*4,(z0-o[2])*4,(x1-o[0])*4,(z1-o[2])*4),outline=(255,0,0)); I.paste(p,(j*(X*4+8),26)); ImageDraw.Draw(I).text((j*(X*4+8)+4,1),f'{N} {t} {a} (x {o[0]}~{hi[0]-1}, z {o[2]}~{hi[2]-1})',font=F,fill=0)
I.save(Path(__file__).parent/f'철거_{N}_위.png')
