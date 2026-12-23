"""읽기만. 면(같은 평면에 이어진 벽)마다 뼈대 좌우 대칭 비율과, 지금 창 + 새로 낼 창의 좌우 짝을 잰다."""
from 창내기 import *
def faces(no,w,extra=()):
    N,solid,out=prep(w); H,Z,X=N.shape; ex=set(extra); res=[]
    for d,(dx,dz) in D.items():
        s_=dz or dx; M=Z if dz else X
        for ln in range(3,M-3):
            A=N[:,ln,:] if dz else N[:,:,ln]; O=out[:,ln+s_,:] if dz else out[:,:,ln+s_]
            body=(np.isin(A,WALLS+(FR,'glass_pane'))|np.char.endswith(A.astype(str),'_door'))&O
            lb,k=ND.label(body)
            for c,sl in enumerate(ND.find_objects(lb),1):
                m=lb[sl]==c; h,L=m.shape
                if L<7 or h<4 or m.sum()<35: continue
                a=A[sl]; post=(a==FR)&m; door=np.char.endswith(a.astype(str),'_door')&m; pn=(a=='glass_pane')&m
                new=np.zeros(m.shape,bool)
                for dd,l2,y0,y1,u,wd,one in ex:
                    if dd==d and l2==ln:
                        for y in range(y0,y1+1):
                            for q in range(u,u+wd):
                                if sl[0].start<=y<sl[0].stop and sl[1].start<=q<sl[1].stop: new[y-sl[0].start,q-sl[1].start]=1
                fr=lambda z:(z&z[:,::-1]).sum()/max(z.sum(),1)
                sil=(m&m[:,::-1]).sum()/m.sum(); g=pn|new; bad=g&~g[:,::-1]
                res.append(dict(d=d,ln=int(ln+(w.o[2] if dz else w.o[0])),u0=int(sl[1].start+(w.o[0] if dz else w.o[2])),L=L,y0=int(sl[0].start+w.o[1]),h=h,윤곽=round(float(sil),2),기둥=round(float(fr(post)),2),창전=round(float(fr(pn)),2),창후=round(float(fr(g)),2),짝없음=[(int(y+sl[0].start+w.o[1]),int(q+sl[1].start+(w.o[0] if dz else w.o[2])),'새' if new[y,q] else '원래',str(a[y,L-1-q])) for y,q in np.argwhere(bad)],문=int(door.sum())))
    return res
if __name__=='__main__':
    no=int(sys.argv[1]); w=World(no,'후',m=5); win,_,blk,dor,keep,_2=plan(no,w); print('==',no,E[no]['label'])
    for r in faces(no,w,[(d,ln,a,b,u,wd,0) for d,ln,a,b,u,wd in win]):
        if r['윤곽']>=.85 and r['기둥']>=.8: print(' ',{k:v for k,v in r.items() if k!='짝없음'},'짝없음',len(r['짝없음']),r['짝없음'][:8])
        else: print('  (비대칭 면)',r['d'],r['ln'],r['u0'],r['L'],'y',r['y0'],'윤곽',r['윤곽'],'기둥',r['기둥'],'창',r['창전'],'→',r['창후'])
