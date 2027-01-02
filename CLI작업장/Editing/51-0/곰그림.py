import sys,os; E='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing'; os.chdir(E+'/37-1'); sys.path[:0]=[E+'/40-1',E+'/43-0',E+'/40-0',E+'/37-1']
import numpy as np; from PIL import Image; from multiprocessing import Pool
OUT='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/51-0/곰/'
def one(a):
    from 사람그림 import draw; import 곰돌이 as C, 땅곰 as T
    i,p=a; 종=[(x[1],x[3]) for x in C.샘플]+[(x[1],x[3]) for x in T.땅샘플]; nm,f=종[i]; sz=(300,330); q=4.3
    g=lambda B:np.asarray(draw(None,None,B,(0,1.15,q),(0,.66,0),32,sz,ss=3).convert('RGB')).astype(float)
    A=g(f(포즈=p).world(0,0,0,-22 if p=='서' else -16,1.)); 
    from 몸 import Body; b=Body(1); b.box((0,-400,0),(1,1,1),'888888','천'); Z=g(b.world(0,0,0,0,1.))
    d=np.abs(A-Z).max(2); al=np.clip((d-3)/14,0,1)*255; I=Image.fromarray(np.dstack([A,al]).astype('uint8'),'RGBA'); bb=Image.fromarray((al>40).astype('uint8')*255).getbbox(); I.crop(bb).save(f'{OUT}{i+1:02d}_{nm}_{p}.png'); return nm,bb
if __name__=='__main__':
    with Pool(6) as P: print(P.map(one,[(i,p) for i in range(22) for p in('서','숨')],chunksize=2))
