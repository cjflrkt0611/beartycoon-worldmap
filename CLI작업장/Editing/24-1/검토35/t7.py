"""33 실제 걸음으로 양 몰기·엉뚱한 우리, 30 곁가지, 22 사람 걸음, 24 대각선 지름길, 28 같은 말"""
from sn import *
s=S2('t7',25806,[24,33],2)
def sp(k,lv,i): return tuple(float(v)-o for v,o in zip(re.search(r'\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d',s.ask(IN+f'run data get entity @e[type=sheep,tag=sh{lv},tag=n{i},x=256,y=64,z={k*256},distance=..115,limit=1] Pos')).groups(),(256,64,k*256)))
try:
    a=s.join('pA'); k=24; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    # 대각선: 네 칸이 만나는 모서리를 비스듬히 걸어 넘기. 양옆이 화살인 하얀/노란 칸 두 개를 찾음
    n_=0
    for lv,(d,(A,e)) in enumerate(zip(m.D,m.st),1):
        n=d['n']; h=n//2; G=d['판']
        for i in range(n-1):
            for r in range(n-1):
                for q in(1,-1):
                    i0,i1=(i,i+1) if q==1 else (i+1,i)
                    if n_<3 and G[i0][r] in(0,2) and G[i1][r+1] in(0,2) and G[i1][r]>=4 and G[i0][r+1]>=4:
                        n_+=1; s.lvl(k,lv); w=0
                        for t in range(12):
                            X0,Z0=i0-h+.5,A+3.5+r; X1,Z1=i1-h+.5,A+4.5+r; j=random.uniform(-.06,.06) if 0 else ((t%5)-2)*.03; s.go(a,k,X0+j,Z0,sprint=False); s.run(a,k,[(X1+j,Z1)],2,.2); a.phys=False; time.sleep(.1); w+='bt_sl' not in s.tags('pA') and abs(s.rel(a,k)[0]-X1)<.6 and abs(s.rel(a,k)[2]-Z1)<.6; s.wait(lambda:'bt_sl' not in s.tags('pA'),5)
                        pr(24,f'{lv}번 방 대각선 ({i0},{r})→({i1},{r+1}): 화살에 안 실리고 넘어감',w,'/12')
    s.ask('scoreboard players set pA bt_quit 1'); s.wait(lambda:not s.dim('pA'),6); time.sleep(.8)
    k=33; pr('입장',s.enter(k,a)); time.sleep(1.2); m=s.rooms[k]
    for lv in(1,2):
        s.lvl(k,lv); A,e=m.st[lv-1]; d=m.D[lv-1]; kinds=[0]*d['흰']+[1]*d['검']; s.go(a,k,0,A+1); t00=time.time()
        for i,b in enumerate(kinds):
            gx=8.5 if b==0 else -8.5; t0=time.time(); inn=lambda:'in' in s.ask(IN+f'run tag @e[type=sheep,tag=sh{lv},tag=n{i},x=256,y=64,z={k*256},distance=..115,limit=1] list').split('tags:')[-1].split('\n')[0].replace('\r','').replace(' ','').split(',')
            while time.time()-t0<60 and not inn():
                x,_,z=sp(k,lv,i); w=(gx,e-9.5) if (abs(x-gx)>1.5) or z<e-10 else (gx,e-3); w=(x,e-13) if z>e-7.4 and abs(x-gx)>3.4 else w
                dx,dz=w[0]-x,w[1]-z; q=max(.1,math.hypot(dx,dz)); tx,tz=x-dx/q*2.6,z-dz/q*2.6; px,pz=a.pos[0]-256,a.pos[2]-k*256; 
                # 양을 치고 지나가지 않게 돌아감
                if (px-x)*dx+(pz-z)*dz>0 and math.hypot(px-x,pz-z)<5.5: ux,uz=-dz/q,dx/q; sg=1 if (px-x)*ux+(pz-z)*uz>0 else -1; tx,tz=x+ux*sg*5,z+uz*sg*5
                tx=max(-12.4,min(12.4,tx)); tz=max(A+.4,min(e+.6,tz)); vx,vz=tx-px,tz-pz; a.wish=(vx,vz) if math.hypot(vx,vz)>.25 else (0,0); time.sleep(.05)
            pr(33,lv,'양',i+1,'넣는 데',round(time.time()-t0,1),'초' if time.time()-t0<60 else '초(못 넣음) 양 자리 '+str(sp(k,lv,i)))
            if s.st(k)!=lv: break
        a.phys=False; pr('  단계',s.st(k),round(time.time()-t00),'초')
finally: s.stop()
