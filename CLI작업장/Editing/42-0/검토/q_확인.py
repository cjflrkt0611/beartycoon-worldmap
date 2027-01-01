from 읽기 import *
from collections import Counter
from PIL import Image
for k in('5나','5다'):
    p=P(k); BL=p.T(lambda n,q:'basalt' in n or 'blackstone' in n); top=p.F['g']-p.O[1]; Z,X=top.shape; zz,xx=np.mgrid[:Z,:X]
    tv=p.V[top,zz,xx]; ch=p.F['ch']; r=BL[tv]; print(k,'겉이 현무암 계열인 칸',int(r.sum()),'그 가운데 바뀐 열',int((r&ch).sum()),'새 물 밑',int((r&p.F['wat']).sum()),Counter(p.nm[tv[r&ch]].tolist()))
    col=np.zeros((Z,X,3),np.uint8); nm=p.nm[tv]; col[:]=(90,150,70); 
    for n,c in(('stone',(150,150,150)),('tuff',(120,120,110)),('gravel',(170,160,150)),('dirt',(130,90,60)),('coarse_dirt',(120,80,50)),('basalt',(40,40,50)),('smooth_basalt',(70,70,90)),('blackstone',(20,15,25)),('polished_basalt',(255,0,255)),('polished_blackstone',(255,0,200)),('polished_blackstone_slab',(255,0,200))): col[nm==n]=c
    any_=np.zeros((Z,X),bool); pb=p.T(lambda n,q:n.startswith('polished'))[p.V].any(0); col[pb]=(255,0,255)
    e=ch.copy(); import scipy.ndimage as ND; ed=ch&~ND.binary_erosion(ch); w=p.F['wat']; we=w&~ND.binary_erosion(w); col2=col.copy(); col2[ed]=(255,220,0); col2[we]=(0,120,255)
    Image.fromarray(np.concatenate([col,col2],1)).resize((X*2*5,Z*5),0).save(f'../../Preview/42-0/검토_현무암_{k}.png'); print('   오른쪽: 노랑=바뀐 열 테두리 파랑=물가, 상자',p.B)
for k,L in(('7나',[(2833,17,2367),(2819,19,2365)]),('2',[(1781,-16,2954),(1773,-15,2952)])):
    p=P(k); tr=p.T(lambda n,q:TREE(n) or n.endswith('_fence'))
    for x,y,z in L:
        s=np.s_[y-p.O[1]-3:y-p.O[1]+6,z-p.O[2]-4:z-p.O[2]+5,x-p.O[0]-4:x-p.O[0]+5]; print(k,(x,y,z),'전 나무칸',int(tr[p.V[s]].sum()),'후',int(tr[p.N[s]].sum()),'땅 전후',int(p.F['g'][z-p.O[2],x-p.O[0]]),int(p.F['G'][z-p.O[2],x-p.O[0]]),'밑',[str(p.nm[p.N[y-p.O[1]-j,z-p.O[2],x-p.O[0]]]) for j in(1,2,3)])
