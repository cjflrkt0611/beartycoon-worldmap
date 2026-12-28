"""박쥐: 저장된 박쥐 세기 / 지우기, 데이터팩 넣기. 박쥐.py scan | pack | clean"""
import sys,zlib,gzip,struct,collections,shutil,subprocess; sys.path[:0]=['../26-0','../../Source']; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor; import 공통 as C
AR=Path(C.L.AR); W=AR.parents[3]; ENT=AR.parent/'entities'
def scan(p):
    b=Path(p).read_bytes(); o=[]
    if len(b)<8192: return p,o,0
    n=0
    for i in range(1024):
        off=int.from_bytes(b[i*4:i*4+3],'big')*4096
        if not off: continue
        L,t=struct.unpack('>IB',b[off:off+5]); d=b[off+5:off+4+L]; d=zlib.decompress(d) if t==2 else gzip.decompress(d) if t==1 else d; n+=1
        k=d.count(b'\x00\x0dminecraft:bat')
        if k: o.append((i,k))
    return p,o,n
if __name__=='__main__':
    m=sys.argv[1]
    if m=='scan':
        fs=[str(p) for d in W.glob('dimensions/*/*/entities') for p in d.glob('*.mca')]; print('엔티티 파일',len(fs)); tot=0
        with ProcessPoolExecutor(6) as ex:
            for p,o,n in ex.map(scan,fs,chunksize=4):
                if o: k=sum(q for _,q in o); tot+=k; print(Path(p).parents[1].name,Path(p).name,k,'마리',len(o),'청크')
        print('저장된 박쥐',tot)
    if m=='pack':
        assert b'javaw.exe' not in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe','/NH'],capture_output=True).stdout.lower(),'게임 켜짐'
        D=W/'datapacks/beartycoon_nobats'; t=D/'data/minecraft/tags/block'; t.mkdir(parents=True,exist_ok=True)
        (D/'pack.mcmeta').write_text('{\n  "pack": {\n    "description": "BearTycoon 박쥐가 새로 나오지 않게 막음",\n    "min_format": [107, 1],\n    "max_format": [107, 1]\n  }\n}\n','utf8'); (t/'bats_spawnable_on.json').write_text('{\n  "replace": true,\n  "values": []\n}\n','utf8'); print([p.relative_to(D).as_posix() for p in D.rglob('*') if p.is_file()])
