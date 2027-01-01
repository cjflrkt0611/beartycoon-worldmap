"""자리마다 정본 땅과 맞는지: 설 수 있는 칸인가, 높이가 맞나, 길 위·NPC 곁은 아닌가(읽기만)"""
import numpy as np,math; from 자리 import 자리
z=np.load('../40-0/본/마을2.npz',allow_pickle=True); V,W,g,f,O,nm,fre,bd,D=[z[k] for k in('V','W','g','f','O','names','fre','bd','D')]; nm=np.append(nm.astype(str),'?')
def 땅(x,zz,y=None):
    a,b=int(math.floor(zz))-O[2],int(math.floor(x))-O[0]; q=[k+O[1] for k in np.where(W[:,a,b]&fre[:,a,b])[0]]; return q if y is None else y in q
def 층(x,zz): a,b=int(math.floor(zz))-O[2],int(math.floor(x))-O[0]; return nm[V[:,a,b]]
if __name__=='__main__':
    for i,s in 자리.items():
        P=[('곰',s['곰자리'][:3]),('보기',s['보기'])]+[('길',p) for p in s.get('길',[])]+[('등',p) for p in s.get('등',[])]+[('고리',p[:3]) for p in s.get('고리',[]) if isinstance(p,tuple)]+[('꽃',p[:3]) for p in s.get('꽃',[])]+[(k,s[k]) for k in('돌','그루터기') if k in s]
        for n,(x,y,zz) in P:
            ok=땅(x,zz,y); a,b=int(zz)-O[2],int(x)-O[0]
            if not ok: print('틀림',i,n,(x,y,zz),'설 수 있는 높이',땅(x,zz),'위아래',[(k+O[1],q) for k,q in enumerate(층(x,zz)) if q not in('air','cave_air') and abs(k+O[1]-(y or 90))<4])
        x,y,zz=s['보기'] if s['퍼즐']!='풍덩' else s['고리']; a,b=int(zz)-O[2],int(x)-O[0]; print(i,s['곰'],'동선',round(float(f[a,b]),2),'(8칸 둘레 최대',round(float(f[a-8:a+9,b-8:b+9].max()),1),') 가까운 NPC',round(float(D[a,b])),'건물',round(float(bd[a,b])))
    x0,x1,z0,z1,y=자리[4]['밭']; bad=[(x,zz,땅(x+.5,zz+.5)) for x in range(int(x0)-1,int(x1)+2) for zz in range(int(z0)-1,int(z1)+2) if not 땅(x+.5,zz+.5,y)]; print('도토리 밭 안 맞는 칸',bad)
    c=자리[3]['가운데']; print('돌 원',[(k,땅(c[0]+2.35*math.cos(k*math.pi/4),c[2]+2.35*math.sin(k*math.pi/4),128)) for k in range(8)]); print('물가',{x:[(k+O[1],q) for k,q in enumerate(층(x,3170)) if 86<=k+O[1]<=92 and q not in('air',)] for x in range(3309,3320)})
