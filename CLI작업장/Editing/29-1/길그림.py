"""29-1 길 셋 그림. 길그림.py <이름> <번호,…>"""
from 고원길 import *; import 그림도구 as T; PV=Path('../../Preview/29-1')
VW={'골목':[('마을 쪽 하늘에서',(5232,62,3098),(5268,14,3000),72,1),('길 가운데서 내려다봄',None,.52,82,1)],'골짜기':[('사막 쪽 하늘에서',(4488,58,3742),(4378,16,3782),78,1),('골짜기 안에서 올려다봄',None,.36,85,1)],'비탈':[('북서쪽 하늘에서',(4392,62,2772),(4500,16,2838),75,1),('비탈 가운데서',None,.45,85,1)]}
if __name__=='__main__':
    n=sys.argv[1]; L=np.load(f'_줄_{n}.npz'); cs,y=L['cs'],L['y']
    for src in(sys.argv[3].split(',') if len(sys.argv)>3 else ['지금','길']):
        d=np.load(f'{src}_{n}.npz'); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); S=Sc(V,O)
        for k in map(int,sys.argv[2].split(',')):
            t,e,l,f,_=VW[n][k]
            if e is None: i=int(l*len(cs)); j=min(i+44,len(cs)-1); e=(cs[i,0],y[i]+3.1,cs[i,1]); l=(cs[j,0],y[j]+3,cs[j,1])
            pic(S,e,l,f,size=(960,600),sun=(.3,.75,.55),title=f'{"지금" if src=="지금" else "시안"} · {t}').save(PV/f'_v_{n}_{src}_{k}.png')
