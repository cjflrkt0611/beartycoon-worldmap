"""Re-route 동봉2 (branch→summit) along the east ridge from 동봉3, away from the new basin."""
import sys; sys.path.insert(0,'/home/claude/r2/scripts')
from route import *
from basin_geo import r_wall, polar, PROT_BOX
G=np.load('/home/claude/r2/g.npy')
def barrier(x,z):
    r,t=polar(x,z)
    if r<r_wall(t)+10: return True
    if 1836<=x<=1952 and 3826<=z<=3906: return True      # sakura shelf/pond untouched
    if 1834<=x<=1842 and 3783<=z<=3791 and not (x,z)==(1840,3791): return True
    return False
start=(1910,3786); end=(1840,3792)       # 동봉3 ridge crossing → summit pad south edge
line=astar(G,start,end,(1830,3765,1918,3826),barrier,slope=1.6)
line=smooth_line(line,5)
ys=profile(G,line,y0=None,y1=234)
n=len(ys); ys=[max(y,234-(n-1-i)) for i,y in enumerate(ys)]
track=[(int(x),int(z),int(y)) for (x,z),y in zip(line,ys)]
print(len(track),track[::10],track[-3:])
print('max fill', max(y-int(G[z,x]) for x,z,y in track),'max cut',max(int(G[z,x])-y for x,z,y in track))
json.dump(track,open('/home/claude/r2/log/동봉2_새경로.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    pad=lambda x,z: 1834<=x<=1842 and 3783<=z<=3791 or (1836<=x<=1952 and 3828<=z<=3906)
    carve('동봉2_재경로',track,3.6,pad)
