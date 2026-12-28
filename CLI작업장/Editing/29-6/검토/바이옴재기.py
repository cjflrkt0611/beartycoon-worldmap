from 공검 import *; from 위지도 import TINT
A,B=[np.load(HERE/f'지도_황혼_{w}.npz') for w in('전','후')]; o=A['o']; m=A['bio']!=B['bio']; bn=A['bn'].astype(str); q=np.argwhere(m); print('바이옴 바뀐 열',int(m.sum()),'x',q[:,1].min()+o[0],q[:,1].max()+o[0],'z',q[:,0].min()+o[1],q[:,0].max()+o[1])
for (a,b),n in collections.Counter(zip(bn[A['bio'][m]][::16].tolist(),bn[B['bio'][m]][::16].tolist())).most_common(14): print('  ',a,'→',b,n*16)
# 바뀐 영역 바깥 테두리의 곧은 구간
for ax in(0,1):
    e=np.diff(m.astype(np.int8),axis=ax)!=0; e=e if ax==1 else e.T; R=[]
    p=np.zeros((e.shape[0]+2,e.shape[1]),np.int8); p[1:-1]=e; d=np.diff(p,axis=0)
    for x in np.nonzero(e.any(0))[0]:
        for s,t in zip(np.nonzero(d[:,x]==1)[0],np.nonzero(d[:,x]==-1)[0]): R.append((int(t-s),int(x+o[0 if ax==1 else 1]),int(s+o[1 if ax==1 else 0])))
    print('테두리 곧은 구간', 'x' if ax else 'z',sorted(R,reverse=True)[:6])
SV=AR.parents[3]; J={}
for f in (SV/'datapacks').rglob('worldgen/biome/*.json'): j=json.load(open(f,encoding='utf8')); J[f.stem]=(j.get('temperature'),j.get('has_precipitation'),{k:len(v) for k,v in j.get('spawners',{}).items() if v},j.get('effects',{}).get('foliage_color'))
for k in('russet','maple','amber','olive','copper','old_lakebed'): print(k,J.get(k))
# 게임 색 섞기(5×5 평균, 기본값) 뒤에도 남는 곧은 경계
for w,M in(('전',A),('후',B)):
    ft=np.array([TINT.get(k,((145,189,89),(119,171,47)))[1] for k in bn],float); im=ND.uniform_filter(ft[M['bio']],(5,5,1)); g=abs(im[:,6:]-im[:,:-6]).sum(-1)>45; g=ND.uniform_filter1d(g.astype(float),24,axis=0)>.99; print(w,'섞은 뒤 24칸 곧은 남북 경계 칸',int(g[820-o[1]:2060-o[1]].sum()))
# 던전·사당·건물 상자 가까이 심은 나무
c,b,a,_=diffs(); 
V=ld('후',2465,2490,1945,1970,0,30); P=ld('전',2465,2490,1945,1970,0,30); N=names(); 
for y in(9,10,11,12,13,14,16): print('y',y); [print(''.join({'air':'.','grass_block':'g'}.get(N[V[y,z,x]],N[V[y,z,x]][0].upper() if V[y,z,x]==P[y,z,x] else '*') for x in range(25))) for z in range(4,24)] if y in(11,13) else None
print(collections.Counter(N[V[V!=P]].tolist()))
