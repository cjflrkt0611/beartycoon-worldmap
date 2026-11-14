from shared import *
import atlas
from terrain import arrays
def final(k):return mmap(Q/'actual'/(k+'.npy'))
def plan():
    atlas.actual=final
    h,im=atlas.read_img((0,0,6000,6000),3,'W02',True)
    sm=im.resize((960,960),Image.Resampling.LANCZOS);sm.save(Q/'final_small.jpg')
    # North-up plan. Label offsets keep the four islands and river mouth legible.
    w=im.width;margin=76;top=117;plate=Image.new('RGB',(w+2*margin,w+220),atlas.BG);plate.paste(im,(margin,top))
    d=ImageDraw.Draw(plate);atlas.label(d,(margin,19),'베어타이쿤   |   대륙과 남쪽 군도',42,b=True)
    atlas.label(d,(margin,78),'W04     /     Java 26.2     ·     저장 블록 상면     ·     북쪽 −Z',20,atlas.MUT)
    shifts=js(Q/'shift.json')
    marks=atlas.MARKS[:8]+[('학원 초지',1785,4410),('늪지대',1800,4780)]
    names3={8:'포니',9:'멜레멜레',10:'아칼라',11:'버려진 섬'}
    for tr in js(E/'transforms.json')[7:11]:
        k=tr['id'];x,z=np.array(tr['center'])+shifts[str(k)];marks.append((names3[k],x,z))
    for name,x,z in marks:atlas.stamp(d,margin+x/3,top+z/3,name,22)
    for t in range(0,6001,1000):
        x=margin+t/3;y=top+t/3;atlas.label(d,(x,top+w+8),str(t),16,atlas.MUT,anchor='mt');atlas.label(d,(margin-9,y),str(t),16,atlas.MUT,anchor='rm')
    atlas.north(d,margin+46,top+18);atlas.scale(d,margin+50,top+w-40,500/3,500,17)
    atlas.label(d,(margin,top+w+53),'6,000 × 6,000 블록     ·     표본 간격 3블록     ·     수심에 따라 옅은 청록에서 남색으로 표시',18,atlas.MUT)
    plate.save(P/'W04_전체지도.png')
def gaps():
    def metrics(g,isnew):
        lab,n=nd.label(g>=62);main=np.bincount(lab.ravel())[1:].argmax()+1
        m=lab==main;edge=m^nd.binary_erosion(m);z,x=np.where(edge&(np.arange(6000)[:,None]>3300))
        info={0:np.stack([x,z],axis=1)};count={}
        for tr in js(E/'transforms.json')[7:11]:
            k=tr['id'];x,z=np.array(tr['center']);dx,dz=js(Q/'shift.json')[str(k)] if isnew else [0,0]
            xx0,zz0,xx1,zz1=np.array(tr['global_core_bbox_xz'])+[dx,dz,dx,dz]
            owner=arrays()['island'][zz0:zz1+1,xx0:xx1+1]==k if isnew else field_owner()[zz0:zz1+1,xx0:xx1+1]==k
            sl=np.s_[zz0:zz1+1,xx0:xx1+1];labels=np.unique(lab[sl][owner]);labels=labels[(labels!=0)&(labels!=main)];isle=np.isin(lab[sl],labels)
            assert not np.any((lab[sl]==main)&owner&(g[sl]>=62)),(k,'island merged')
            yy,xx=np.where(isle^nd.binary_erosion(isle));info[k]=np.stack([xx+xx0,yy+zz0],axis=1);count[k]=int(isle.sum())
        def distance(a,b):
            pts=info[a];other=info[b];d,ind=cKDTree(pts).query(other,k=8)
            v=pts[ind]-other[:,None,:];width=np.linalg.norm(np.maximum(abs(v)-1,0),axis=2)
            u,j=np.unravel_index(np.argmin(width),width.shape)
            return [round(float(width[u,j]),2),pts[ind[u,j]].tolist(),other[u].tolist()]
        pairs=[(11,10),(10,9),(9,8),(0,11),(0,10),(0,9),(0,8)]
        return {'emerged':count,'gaps':{f'{a}-{b}':distance(a,b) for a,b in pairs}}
    qsave('coast_comparison.json',{'W02':metrics(actual('ground'),False),'W04':metrics(final('ground'),True)})
def borders():
    M=arrays();g=final('ground');p=actual('ground');f=final('fluid');oldf=actual('fluid');total=Counter();peaks=[]
    for z in range(0,5999,160):
        zz=min(5999,z+160)
        for off in [(0,1),(1,0)]:
            dz,dx=off;a=np.s_[z:zz,:5999];b=np.s_[z+dz:zz+dz,dx:5999+dx]
            edit=M['mode'][a]!=M['mode'][b];dh=abs(g[a]-g[b]);dh0=abs(p[a]-p[b]);newbad=edit&(dh>6)&(dh>dh0+3)
            total['mode_boundary_pairs']+=int(edit.sum());total['new_edge_jumps_over_6']+=int(newbad.sum())
            y,x=np.where(newbad)
            if len(x):
                idx=np.argsort(dh[y,x])[-3:];peaks.extend([(int(dh[y[i],x[i]]),int(x[i]),int(z+y[i])) for i in idx])
            high=((f[a]>62)&(f[b]==62))|((f[b]>62)&(f[a]==62));old=((oldf[a]>62)&(oldf[b]==62))|((oldf[b]>62)&(oldf[a]==62))
            total['new_high_water_contacts']+=int((high&~old).sum())
            total['new_high_water_drops_over_one']+=int((high&~old&(abs(f[a]-f[b])>1)).sum())
    qsave('boundaries.json',{'measurements':dict(total),'largest_growth':sorted(peaks,reverse=True)[:20]})
from collections import Counter
if __name__=='__main__':plan();gaps();borders()
