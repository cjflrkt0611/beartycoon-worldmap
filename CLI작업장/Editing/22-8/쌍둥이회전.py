"""탑 본채 10(앞) -> 5 회전 관계 찾기: 바꾸기 전 백업에서 모양(빈칸/찬칸) 일치율"""
import sys; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source')]
import importlib, numpy as np; C=importlib.import_module('12-13_공통'); import b31_io as io
B=WS/'백업/15-1/22-8_계단_전/region'
a=C.load_box(B,3287,3312,3138,3161,91,130); b=C.load_box(B,3045,3088,3599,3644,92,131)
nm=np.array([k.split('[')[0] for k in io.REG.keys]); A=nm[a]; M=nm[b]
R=[]
for r in range(4):
  for f in (0,1):
    T=np.rot90(A,r,(1,2)); T=T[:,:,::-1] if f else T
    for z in range(M.shape[1]-T.shape[1]+1):
      for x in range(M.shape[2]-T.shape[2]+1):
        S=M[5:9,z:z+T.shape[1],x:x+T.shape[2]]; R.append((float((S==T[5:9]).mean()),r,f,x+3045,z+3599))
R.sort(reverse=True); print(R[:4])
