"""하늘제단 모닥불 4개에 빈 블록 엔티티를 더함(블록은 안 바꿈). 모닥불자료.py plan|write"""
from 공통 import *; import shutil
G_=mod('G',WS/'Source/15-1_고침.py'); TAG='26-0_하늘제단모닥불'; mode=sys.argv[1]; Q=[(5054,207,1752),(5070,207,1752),(5054,207,1808),(5070,207,1808)]
if mode=='write' and G_.game_on(): sys.exit('게임이 켜져 있음')
f=Path(L.AR)/'r.9.3.mca'; raw=f.read_bytes(); Pp={}
for x,y,z in Q:
    assert x>>9==9 and z>>9==3; i=((z&511)>>4)*32+((x&511)>>4)
    nm,r=io.parse(Pp[i]) if i in Pp else io.parse(io.payload(raw,i)); v=io.chunk_volume(r); b=io.REG.names[v[y+64,z&15,x&15]]; assert b=='campfire',(x,y,z,b)
    et,arr=r['block_entities'][1] if 'block_entities' in r else (10,[]); have=any((io.gint(g,'x'),io.gint(g,'y'),io.gint(g,'z'))==(x,y,z) for g in arr); print((x,y,z),b,'자료 있음' if have else '없음')
    if not have: r['block_entities']=(9,(10,list(arr)+[G_.be_new({'후':'campfire','x':x,'y':y,'z':z})])); Pp[i]=io.serialize(nm,r)
if mode=='write' and Pp:
    bk=WS/f'백업/15-1/{TAG}_전/region'; bk.mkdir(parents=True,exist_ok=True); (bk/f.name).exists() or shutil.copy2(f,bk); G_.lock(TAG,True)
    try: io.write_region(f,raw,Pp)
    finally: G_.lock(TAG,False)
    r2=f.read_bytes(); bad=sum(io.payload(raw,i)!=io.payload(r2,i) for i in range(1024) if i not in Pp)+sum(not (io.chunk_volume(io.parse(io.payload(raw,i))[1])==io.chunk_volume(io.parse(io.payload(r2,i))[1])).all() for i in Pp); print('쓴 청크',len(Pp),'어긋난 청크',bad)
