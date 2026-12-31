"""둘째 묶음 모습(앞·뒤), 한 장에 35명. python 모습그림.py"""
from 사람그림 import *; from 카드2 import M2; from multiprocessing import Pool
W,H=190,300
def one(k): 
    a=[draw(None,None,person(k,0,0,0,yaw,4,False),(0,1.5,4.6),(0,1.02,0),32,(W,H),title=M[k]['이름'] if yaw<90 else None,ss=1) for yaw in (25,205)]; I=Image.new('RGB',(W*2,H)); I.paste(a[0],(0,0)); I.paste(a[1],(W,0)); return I
if __name__=='__main__':
    ks=list(M2)
    with Pool(6) as p: L=p.map(one,ks,chunksize=4)
    for part in range(-(-len(L)//35)):
        q=L[part*35:part*35+35]; I=Image.new('RGB',(W*2*7,H*5)); [I.paste(a,((i%7)*W*2,(i//7)*H)) for i,a in enumerate(q)]; I.save(PV/f'모습2_{part+1}.png')
