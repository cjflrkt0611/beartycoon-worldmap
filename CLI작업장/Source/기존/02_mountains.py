from terrain_io import *
import heapq,math,importlib
from collections import defaultdict
q=importlib.import_module('02_verify'); canyon=importlib.import_module('02_canyon')
G=np.load(ROOT/'통합월드_W05/QA/actual/ground.npy',mmap_mode='r'); F=np.load(ROOT/'통합월드_W05/QA/actual/fluid.npy',mmap_mode='r')
def route(start,end,box,barriers,penalty):
    todo=[(0,0,start)];prev={start:None};dist={start:0}
    while todo:
        _,cost,p=heapq.heappop(todo)
        if p==end:break
        if dist[p]!=cost:continue
        x,z=p;h=int(G[z,x])
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            a,b=x+dx,z+dz
            if not box[0]<=a<=box[2] or not box[1]<=b<=box[3] or (a,b) in barriers:continue
            dif=abs(int(G[b,a])-h)
            nc=cost+1+.28*dif+3*max(0,dif-1)**2+penalty.get((a,b),0)
            if F[b,a]>=G[b,a]:nc+=18
            if nc>=dist.get((a,b),1e20):continue
            dist[a,b]=nc;prev[a,b]=p;heapq.heappush(todo,(nc+abs(end[0]-a)+abs(end[1]-b),nc,(a,b)))
    line=[end]
    while line[-1]!=start:line.append(prev[line[-1]])
    return line[::-1]
def design(label,start,junction,summit,other,box,cave):
    blocked={(x,z) for x in range(1861,1940) for z in range(3846,3883)}
    blocked|={(x,z) for x in range(1770,1801) for z in range(3786,3816)}
    tracks=[]; penalty={}; floors=defaultdict(list)
    for a,b in [(start,junction),(junction,summit),(junction,other)]:
        line=route(a,b,box,blocked,penalty)
        ys=[]
        for x,z in line:
            # Keep the fork under the western shoulder, within reach of daylight.
            depression=max(0,1-math.hypot(x-junction[0],z-junction[1])/17)*7 if cave else 0
            ys.append(round(int(G[z,x])-depression))
        for i in range(1,len(ys)):ys[i]=min(ys[i],ys[i-1]+1)
        for i in range(len(ys)-2,-1,-1):ys[i]=min(ys[i],ys[i+1]+1)
        tracks.append([(x,z,int(y)) for (x,z),y in zip(line,ys)])
        for (x,z),y in zip(line,ys):
            for dz in range(-5,6):
                for dx in range(-5,6):
                    r=math.hypot(dx,dz)
                    if r>3.9+.45*math.sin(x/31+z/28):continue
                    p=x+dx,z+dz
                    if p not in blocked:floors[p].append((r,y))
                    if math.hypot(x-junction[0],z-junction[1])>14:penalty[p]=9
    return floors,tracks
def run():
    specs=[('서봉',(1660,3585),(1707,3718),(1749,3775),(1676,3994),(1570,3560,1773,4010),True),('동봉',(1847,3982),(1844,3865),(1838,3787),(1856,3580),(1802,3560,1989,4010),False)]
    floors={}; peaks=[];tracks={}
    for label,a,b,c,e,box,cave in specs:
        f,t=design(label,a,b,c,e,box,cave);floors.update(f);peaks.append(c);tracks[label]=t
    # Replace only the earlier trial mountain routes, using W05 plus the canyon revision.
    oldcol=importlib.import_module('02_local').column
    def edit(x,z,g,col):
        col[:]=oldcol(x,z)
        canyon.bank(x,z,int(G[z,x]),col)
        f=floors.get((x,z))
        if f:
            y=min(f)[1];h=int(G[z,x])
            if y-h<=2:
                if h<y:col[h+65:y+64]=getid('stone')
                col[y+64]=getid('dirt_path')
                roof=math.hypot(x-1707,z-3718)<=10 and h>=y+6
                col[y+65:y+69 if roof else max(y+70,h+69)]=0
        for sx,sz in peaks:
            if max(abs(x-sx),abs(z-sz))<=4:
                y=int(G[sz,sx]);h=int(G[z,x]);col[min(y,h)+64:y+64]=getid('stone');col[y+64]=getid('grass_block');col[y+65:]=0
    box=(1558,3558,2005,4010)
    a,b=edit_area('쌍둥이산최종',box,edit)
    for label,_,_,c,_,_,_ in specs:
        ls=tracks[label];(OUT/f'Editing/02_{label}_최종경로.json').write_text(json.dumps(ls),encoding='utf8')
    plot('쌍둥이산최종',a,b,box,3775)
if __name__=='__main__':run()
