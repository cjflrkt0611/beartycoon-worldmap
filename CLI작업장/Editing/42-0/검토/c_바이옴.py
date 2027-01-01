"""물 자리 바이옴: 작업장 월드 복사본에서 읽기만 (정본 세이브 아님)"""
from 읽기 import *
import pathlib
CLI=pathlib.Path(H).parents[1]; sys.path.insert(0,str(CLI/'Source'))
import b31_io as io
AR=CLI/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
for k in sys.argv[1:]:
    p=P(k); b=p.B; wat=p.F['wat']; LV=p.F['LV']; raws={}; cs=np.argwhere(wat); out=np.full(wat.shape,-1)
    for cx,cz in np.unique(np.c_[(cs[:,1]+b[0])>>4,(cs[:,0]+b[2])>>4],axis=0):
        rg=(int(cx)>>5,int(cz)>>5)
        if rg not in raws: raws[rg]=(AR/f'r.{rg[0]}.{rg[1]}.mca').read_bytes()
        B=io.chunk_biomes(io.parse(io.payload(raws[rg],(int(cz)&31)*32+(int(cx)&31)))[1])
        for z,x in cs[((cs[:,1]+b[0])>>4==cx)&((cs[:,0]+b[2])>>4==cz)]:
            y=int(LV[z,x])+64; X_,Z_=int(x)+b[0],int(z)+b[2]; out[z,x]=B[y>>4,((y&15)>>2)*16+((Z_&15)>>2)*4+((X_&15)>>2)]
    v,n=np.unique(out[wat],return_counts=True); print(k,[(io.BIO.names[a],int(c)) for a,c in zip(v,n)]); np.save(f'검토/바이옴_{k}.npy',out); json.dump(io.BIO.names,open(f'검토/바이옴이름_{k}.json','w'))
