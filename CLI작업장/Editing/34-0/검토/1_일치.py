from 공통검 import *
import glob
tot=0
for f in sorted(glob.glob('합_*.npz')):
    d=np.load(f,allow_pickle=True); c=d['c']; K=np.asarray(ids(d['keys'])); a=K[d['a']]; b=K[d['b']]; bad=0; badb=0; ex=[]
    # 256 칸 묶음으로
    g=(c[:,0]//256)*100000+(c[:,2]//256)
    for u in np.unique(g):
        q=np.nonzero(g==u)[0]; cc=c[q]; lo=cc.min(0); hi=cc.max(0)+1
        for y0 in range(lo[1],hi[1],200):
            y1=min(y0+200,hi[1]); w=(cc[:,1]>=y0)&(cc[:,1]<y1)
            if not w.any(): continue
            V=rdw(lo[0],hi[0],lo[2],hi[2],y0,y1); v=V[cc[w,1]-y0,cc[w,2]-lo[2],cc[w,0]-lo[0]]; m=v!=a[q[w]]; bad+=int(m.sum())
            for i in np.nonzero(m)[0][:6-len(ex)]: ex.append((tuple(int(t) for t in cc[w][i]),io.REG.keys[a[q[w]][i]][:50],io.REG.keys[v[i]][:50]))
    dup=len(c)-len(np.unique(c,axis=0)); tot+=bad
    print(f,'칸',len(c),'겹친 칸',dup,'a==b',int((a==b).sum()),'다름',bad,'범위',c.min(0).tolist(),c.max(0).tolist(),ex)
print('모두 다름',tot)
