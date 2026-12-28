import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import json
_f=sys.argv[1]; V=np.load(_f,mmap_mode='r'); T_=ids(json.load(open('_언덕_이름.json'))); X0,Z0,Y0=2560,2540,-64
VW={'서남벽':((2745,40,3680),(2745,45,3570)),'북서벽':((2560,60,2960),(2625,60,2905)),'북벽':((3250,45,2620),(3250,45,2715)),'구덩이':((2800,18,3640),(2830,-6,3596)),'남벽':((3240,40,3700),(3235,50,3615)),'서구멍':((2672,115,3560),(2647,62,3536))}
def go(nm,out):
    e,l=VW[nm]; R=95; cx,cz=(e[0]+l[0])//2,(e[2]+l[2])//2; x0,x1,z0,z1=max(cx-R,X0),min(cx+R,X0+V.shape[2]),max(cz-R,Z0),min(cz+R,Z0+V.shape[1]); s=Sc(T_[np.array(V[44:,z0-Z0:z1-Z0,x0-X0:x1-X0])],(x0,Y0+44,z0)); im=pic(s,e,l,62,size=(900,600),title=nm); im.save(out)
for n in sys.argv[3].split(','): go(n,f'../../Preview/31-3/_벽{sys.argv[2]}_{n}.png')
