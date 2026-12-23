"""문이 없는 사막 3채·길드 회관 위층: 바깥/그 층에서 시작해 점프 없이 닿는 칸, 전/후."""
import importlib; c=importlib.import_module('c_걷기'); from lib import *
def seed(no,sx,sz,y,step=.6,show=True):
    b=E[no]['box']; r={}
    for wh in('전','후'):
        w=World(no,wh); k=Walk(w)
        f=[h for h in k.floors(sx*4+2,sz*4+2,y-3,y+3)]
        if not f: print(no,wh,'씨앗에 못 섬',[w.k(sx,q,sz) for q in range(y-2,y+3)]); continue
        S,F=k.bfs((sx*4+2,sz*4+2,min(f,key=lambda h:abs(h-y))),step); r[wh]=(w,k,S,F); print(no,NAMES[no],wh,'시작',(sx,f[0],sz),'층',c.lv(S,b))
        if wh=='후':
            ed={}
            for (x,z,h),d in F.items():
                if d>2.1 and any(abs(x/4-q[0])<3 and abs(z/4-q[2])<3 for q in LIST): ed[(x//4,round(h,1),z//4)]=d
            print('   추락 자리',sorted(ed.items()))
    return r
if __name__=='__main__':
    seed(4,3238,3218,130)
    for no in(49,54,55):
        b=E[no]['box']; e=E[no]; print(no,'기록 놓은 점',e['px'],e['pz'],e['y'])
        seed(no,e['px'],e['pz']-0,e['y'])
