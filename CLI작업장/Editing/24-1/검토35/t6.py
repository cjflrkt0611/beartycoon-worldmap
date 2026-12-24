"""끊김 시간이 지난 뒤 돌아왔을 때 자리"""
from sn import *
class L(B2):
    log=[]
    def on(s,i,b):
        if s.state=='play' and i in(72,82,49,57,107,125,35): L.log.append((round(time.time()%1000,2),i,(lambda t,p:struct.unpack_from('>6d2fi',b,p))(*rv(b)) if i==72 else len(b),list(s.pos) if s.pos else None))
        super().on(i,b)
s=S2('t6',25805,[24],2,60); k=24
def join(n): b=L(s.port,n); s.wait(lambda:b.state=='play' and b.pos,20); return b
try:
    a=join('pA')
    for ride in(0,1):
        pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]; A,e=m.st[0]; d=m.D[0]; h=d['n']//2
        if ride:
            i,r=next((i,r) for i in range(1,8) for r in range(1,8) if d['판'][i][r]>=4 and d['판'][i+Q.D4[d['판'][i][r]-4][0]][r+Q.D4[d['판'][i][r]-4][1]]==0); s.to(a,k,i-h+.5,0,A+3.5+r); s.wait(lambda:'bt_sl' in s.tags('pA'),2)
        a.close(); s.wait(lambda:'No entity' in s.ask('data get entity pA Pos'),8); time.sleep(5); pr('칸 상태',s.score('#st_24_1','bt_s')); L.log=[]; a=join('pA'); time.sleep(1.5); pr('탄 채 끊음' if ride else '서서 끊음',s.pos('pA'),s.dim('pA')); [pr('   ',q) for q in L.log[:12]]
        s.ask('tp pA 2400 -60 9'); time.sleep(.5)
finally: s.stop()
