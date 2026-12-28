"""벽의 좁은 틈(긁힌 자국): 절벽 띠에서 양옆이 막힌 폭 1~2칸, 세로 5칸 이상 파인 칸"""
import sys,json,time; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import collections; t=time.time(); V=np.load('_언덕.npy',mmap_mode='r'); T_=ids(json.load(open('_언덕_이름.json'))); X0,Z0,Y0=2560,2540,-64; TT=C.tables(); d=np.load('_언덕높이.npz'); g=d['g'].astype(int); art=d['art']
mx=ND.maximum_filter(g,13); mn=ND.minimum_filter(g,13); cl=(mx-mn>=14)&~art; print('절벽 띠 칸',int(cl.sum()))
s0=~(TT['air'][T_]|TT['plant'][T_]|TT['fluid'][T_]|TT['tree'][T_]); y0,y1=-30,150; S=s0[np.array(V[y0-Y0:y1-Y0])]; H,Z,X=S.shape; A=~S; slit=np.zeros_like(S)
for ax in(1,2):
    R=lambda k:np.roll(S,k,ax)
    slit|=A&R(1)&R(-1)                                  # 폭 1
    a1=A&np.roll(A,-1,ax)&R(1)&np.roll(S,-2,ax); slit|=a1|np.roll(a1,1,ax)   # 폭 2
slit&=cl[None]; run=np.zeros((Z,X),np.int16); best=run.copy()
for y in range(H): run=np.where(slit[y],run+1,0); best=np.maximum(best,run)
m=best>=5; lab,n=ND.label(m,np.ones((3,3))); print('틈 열',int(m.sum()),'덩이',n,round(time.time()-t,1)); R_=[]
for i,sl in enumerate(ND.find_objects(lab),1):
    q=lab[sl]==i; R_.append(dict(칸=int(q.sum()),높이=int(best[sl][q].max()),x=int(sl[1].start+X0),z=int(sl[0].start+Z0),x2=int(sl[1].stop-1+X0),z2=int(sl[0].stop-1+Z0)))
R_.sort(key=lambda r:-r['칸']*r['높이']); json.dump(R_,open('_틈.json','w'),ensure_ascii=False); np.savez_compressed('_틈.npz',best=best,cl=cl); print('세로 10칸↑',sum(r['높이']>=10 for r in R_)); [print(r) for r in R_[:25]]
