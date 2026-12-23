"""출입문(기록 상자의 모든 문)에서 폭 0.6·키 1.8 몸으로 점프 없이 걸어 닿는 칸, 전/후. 추락(>2칸) 가장자리."""
import sys,time; from lib import *
def run(no,w,step=.6):
    k=Walk(w); b=E[no]['box']; doors=[]
    for i in [j for j,n in enumerate(io.REG.names) if n.endswith('_door') and io.REG.props[j].get('half')=='lower']:
        for Y,Zz,X in np.argwhere(w.V==i): doors.append((int(X)+w.o[0],int(Y)+w.o[1],int(Zz)+w.o[2]))
    res=[];seen=set();fall={}
    for x,y,z in sorted(doors,key=lambda c:c[1]):
        s=(x*4+2,z*4+2,y); 
        f=k.floors(s[0],s[1],y-.6,y+.6)
        if not f: res.append(((x,y,z),'문 칸에 설 수 없음')); continue
        s=(s[0],s[1],f[0])
        if s in seen: res.append(((x,y,z),'이어짐')); continue
        S,F=k.bfs(s,step); seen|=S; fall.update(F); res.append(((x,y,z),len(S)))
    return k,seen,fall,res
def lv(S,b): 
    c=collections.defaultdict(set)
    for x,z,h in S:
        if b['x1']<=x//4<=b['x2'] and b['z1']<=z//4<=b['z2']: c[int(np.floor(h+.01))].add((x//4,z//4))
    return {h:len(v) for h,v in sorted(c.items()) if len(v)>=6}
if __name__=='__main__':
    for no in map(int,sys.argv[1:]):
        t=time.time(); b=E[no]['box']
        for wh in('전','후'):
            w=World(no,wh); k,S,F,r=run(no,w); print(no,NAMES[no],wh,'문',r); print('   층(높이:칸)',lv(S,b))
            lad=[(int(X)+w.o[0],int(Zz)+w.o[2],int(Y)+w.o[1]) for i,n in enumerate(io.REG.names) if n=='ladder' for Y,Zz,X in np.argwhere(w.V==i)]; col=collections.defaultdict(list)
            for x,z,y in lad: col[x,z].append(y)
            print('   사다리',{c:(min(v),max(v),len(v)) for c,v in col.items()})
            if wh=='후':
                ed=collections.defaultdict(float)
                for (x,z,h),d in F.items():
                    if d>2.1 and b['x1']-1<=x//4<=b['x2']+1 and b['z1']-1<=z//4<=b['z2']+1: ed[(x//4,round(h,1),z//4)]=max(ed[(x//4,round(h,1),z//4)],d)
                nr={(q[0],q[2]) for q in LIST}
                print('   추락 자리(바꾼 칸 2칸 안)',[(c,d) for c,d in sorted(ed.items()) if any((c[0]+i,c[2]+j) in nr for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2))][:60], '전체',len(ed))
        print('  초',round(time.time()-t,1),flush=True)
