"""마을 하나를 정본에서 읽어(읽기만) 침대·문·불·일터를 센다. python 마을읽기.py <이름> <저장 폴더>"""
from 공용 import *
S={'새벽녘마을':(3122,3194,190),'매마린마을':(5208,3103,130),'모락모락마을':(1070,1080,150),'재투성이마을':(1000,1570,150),'소곤잎새마을':(1010,2870,250),'그믐달마을':(1980,4230,130),'잠긴종마을':(1630,4220,110),'휘파람남동':(5430,2130,150),'휘파람남':(5067,2214,130),'휘파람서':(4520,1930,170),'휘파람북동':(5420,1470,150),'휘파람북서':(4710,1470,150),'삐거덕마을':(3063,4466,220),'뭉게굴뚝단지':(3123,5031,250),'산장언덕':(3750,400,130)}
if __name__=='__main__':
    n,out=sys.argv[1:3]; x,z,r=S[n]; V=rdw(x-r,x+r,z-r,z+r,-64,320); N=np.array(io.REG.names+['?']).astype(str); K=np.array(io.REG.keys+['?']).astype(str)
    c=np.bincount(V.ravel(),minlength=len(N)); C=collections.Counter()
    for i in np.nonzero(c)[0]:
        k=N[i]
        if k.endswith('_bed'):
            if 'part=head' in K[i]: C['침대']+=int(c[i])
        elif k.endswith('_door') and 'trapdoor' not in k:
            if 'half=lower' in K[i]: C['문']+=int(c[i])
        elif k in('campfire','furnace','blast_furnace','smoker','crafting_table','anvil','loom','cartography_table','brewing_stand','barrel','chest','lectern','bookshelf','composter','cauldron','water_cauldron','bell','farmland','wheat','carrots','potatoes','stonecutter','grindstone','smithing_table','fletching_table','hay_block','lantern'): C[k]+=int(c[i])
    y,zz,xx=np.nonzero(np.char.endswith(N,'_bed')[V]&(np.char.find(K,'part=head')>=0)[V]) if C['침대'] else ([],[],[])
    np.savez_compressed(f'{out}/{n}.npz',V=V.astype(np.int32),O=(x-r,-64,z-r),names=N[:-1],keys=K[:-1]); print(n,dict(C.most_common()),'| 침대 자리',[(int(a)+x-r,int(b)-64,int(q)+z-r) for a,b,q in zip(xx,y,zz)][:14],flush=True)
