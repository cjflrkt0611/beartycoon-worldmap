import sys,zlib,gzip,struct; sys.path[:0]=['../24-1','../26-0','../../Source']; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
import 사당이름
OLD={k:v.encode() for k,v in 사당이름.OLD.items()}
def ch(p,only=None):
    b=Path(p).read_bytes(); o=[]; n=0
    for i in range(1024) if len(b)>=8192 else []:
        off=int.from_bytes(b[i*4:i*4+3],'big')*4096
        if not off or (only is not None and i not in only): continue
        L,t=struct.unpack('>IB',b[off:off+5]); d=b[off+5:off+4+L]; d=zlib.decompress(d) if t==2 else gzip.decompress(d) if t==1 else d; n+=d.count(b'minecraft:text_display')
        for k,v in OLD.items():
            c=d.count(v)
            if c: o.append((Path(p).parent.name,Path(p).name,i,k,v.decode(),c))
    return o,n
if __name__=='__main__':
    import 공통 as C; AR=Path(C.L.AR); W=AR.parents[3]; J=[(str(p),None) for p in (AR.parent/'entities').glob('*.mca')]
    sys.argv=['x']; import 입구쓰기 as I; S={}
    for k in I.SITE:
        q=I.자리(k); x,z=int(q[0]),int(q[-1] if len(q)<4 else q[2])
        for cx in range((x>>4)-3,(x>>4)+4):
            for cz in range((z>>4)-3,(z>>4)+4): S.setdefault((cx>>5,cz>>5),set()).add((cx&31)+(cz&31)*32)
    J+=[(str(AR/f'r.{a}.{b}.mca'),s) for (a,b),s in S.items() if (AR/f'r.{a}.{b}.mca').exists()]; print('볼 파일',len(J),'사당',len(I.SITE),I.자리(list(I.SITE)[0]))
    with ProcessPoolExecutor(6) as ex: R=list(ex.map(ch,*zip(*J),chunksize=4))
    print('글자 표시 엔티티',sum(n for _,n in R)); [print(q) for o,_ in R for q in o]
