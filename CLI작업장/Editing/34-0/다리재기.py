"""고원 다리 일곱 개: 축을 따라 상판 높이·가운데 줄·폭을 잼(읽기만)"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.chdir('../33-0'); sys.path.insert(0,'.'); from 도구 import *
B=[('북서-서',4633,1755,'z',1590,1905),('북서-가운데',4774,1625,'z',1555,1700),('서-가운데',4692,1893,'x',4615,4770),('가운데-남',5054,2060,'z',1965,2145),('가운데-남동',5277,2010,'z',1890,2125),('북동-가운데',5354,1688,'z',1615,1750),('남-남동',5225,2177,'x',5170,5290)]
if __name__=='__main__':
    for t,bx,bz,ax,p0,p1 in B:
        x0,x1,z0,z1=(bx-20,bx+21,p0,p1) if ax=='z' else (p0,p1,bz-20,bz+21); V=rdw(x0,x1,z0,z1,90,215); O=(x0,90,z0); n=names(V); art=TT['art'][V]; print('==',t,ax,collections.Counter(n[art].tolist()).most_common(9)); R=[]
        deck=np.char.find(n,'planks')>=0; deck|=np.char.find(n,'slab')>=0; deck|=np.char.find(n,'stairs')>=0; deck|=n=='rope'
        for p in range(p0,p1):
            s=deck[:,p-p0,:] if ax=='z' else deck[:,:,p-p0]
            if s.sum()<3: R.append((p,None)); continue
            ys=np.argwhere(s); top=collections.Counter(ys[:,0].tolist()).most_common(1)[0][0]; q=ys[ys[:,0]==top][:,1]; R.append((p,int(top)+90,int(q.min())+(x0 if ax=='z' else z0),int(q.max())+(x0 if ax=='z' else z0)))
        last=None; out=[]
        for r in R:
            k=r[1:]; 
            if k!=last: out.append(r); last=k
        print(' '.join('%d:%s'%(r[0],'-' if r[1] is None else 'y%d[%d~%d]'%r[1:]) for r in out))
