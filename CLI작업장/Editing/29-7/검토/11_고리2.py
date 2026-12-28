from 공 import *
V,O=load(12); T=tabs(); N=names(); pas=T['pas']
nt=~pas&~tab(lambda n,p:n.endswith(('_leaves','_log','_wood','_wool','_fence')) or n in('lantern','hay_block','barrel','campfire'))
h=np.where(nt[V].any(0),V.shape[0]-1-np.argmax(nt[V][::-1],0),0)+O[1]; at=lambda x,z:h[int(round(z))-O[2],int(round(x))-O[0]]
AN=range(0,360,5); R={}
for y in range(161,182):
    r=[]
    for a in AN:
        d=4.5; miss=0
        while d<58:
            if at(4938+d*np.cos(np.radians(a)),1938+d*np.sin(np.radians(a)))<y: break
            d+=.5
        r.append(d)
    r=np.array(r); R[y]=r; s=r[r<57]; f=np.abs(np.fft.rfft(r-r.mean()))/len(r)*2; print(y,'평균',round(r.mean(),1),'흔들림',round(r.std()/r.mean(),3),'최소/최대',r.min(),r.max(),'한쪽 치우침 뺀 흔들림',round(float(np.sqrt((f[2:]**2).sum()/2)/r.mean()),3))
print('이웃 높이 고리끼리 간격(방위 8)'); 
for a in range(0,360,45): i=a//5; print(a,[float(R[y][i]) for y in range(161,170)])
# 동쪽 -30~60도 둔덕 단 간격의 고름
