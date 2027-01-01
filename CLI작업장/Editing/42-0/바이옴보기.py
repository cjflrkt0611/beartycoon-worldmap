"""정본에서 못 수면의 바이옴을 읽음(읽기만) → _바이옴<자리>.npy: 바이옴보기.py <자리>…"""
import sys; sys.path.insert(0,'검토'); sys.path.insert(0,'.'); exec(open('검토/c_바이옴.py',encoding='utf8').read().split("AR=CLI")[0]); import 공
AR=공.L.AR; print(AR)
for k in sys.argv[1:]:
    p=P(k); b=p.B; wat=p.F['wat']; LV=p.F['LV']; G=p.F['G']; raws={}; Z,X=wat.shape; out=np.full(wat.shape,-1)
    for cx in range(b[0]>>4,((b[1]-1)>>4)+1):
        for cz in range(b[2]>>4,((b[3]-1)>>4)+1):
            rg=(cx>>5,cz>>5)
            if rg not in raws: raws[rg]=(AR/f'r.{rg[0]}.{rg[1]}.mca').read_bytes()
            B=io.chunk_biomes(io.parse(io.payload(raws[rg],(cz&31)*32+(cx&31)))[1])
            for z in range(max(cz*16,b[2]),min(cz*16+16,b[3])):
                for x in range(max(cx*16,b[0]),min(cx*16+16,b[1])):
                    i,j=z-b[2],x-b[0]; y=int(LV[i,j] if wat[i,j] else G[i,j]+1)+64; out[i,j]=B[y>>4,((y&15)>>2)*16+((z&15)>>2)*4+((x&15)>>2)]
    v,n=np.unique(out[wat],return_counts=True); print(k,'물',[(io.BIO.names[a],int(c)) for a,c in zip(v,n)]); np.save(f'_바이옴{k}.npy',out); json.dump(io.BIO.names,open(f'_바이옴이름{k}.json','w'))
