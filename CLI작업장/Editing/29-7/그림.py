import sys; from 볼거리 import *; from 눈그림 import *; import json; PV=Path('../../Preview/29-7'); PV.mkdir(exist_ok=True)
J=json.load(open('_보기.json',encoding='utf8')); VW={**J['모두'],**J.get(sys.argv[1],{})}; n=sys.argv[1]; S=None
b=(4790,5180,1790,2200,100,262)
V=C.load_box(AR,*b)
if n!='지금': c,_,a=rdl(f'안_{n}.npz'); V[c[:,1]-b[4],c[:,2]-b[2],c[:,0]-b[0]]=a
S=Sc(V,(b[0],b[4],b[2]))
for k,(t,e,l,f) in VW.items():
    if len(sys.argv)>2 and k not in sys.argv[2:]: continue
    pic(S,e,l,f,size=(800,500),title=dict(바람배='가. 바람배',어워='나. 깃대 돌무지',돌무지='깃대 돌무지',지금='깃대 돌무지',바위='다. 바람이 뚫은 바위').get(n,n)+' - '+t).save(PV/f'_{n}_{k}.png')
