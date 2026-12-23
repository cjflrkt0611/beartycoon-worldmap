"""겉에서 보이는 벽 재료 얼룩: 옛 짙은 판자였던 겉벽이 회벽/가문비로 갈린 곳, 돌 굴뚝이 나무로 바뀐 곳. 정면(면·깊이)마다 묶음으로."""
from cm import *; from scipy import ndimage as ND
n0=lambda s:s.split('[')[0][10:]
for no in map(int,sys.argv[1:]):
    b=E[no]['box']; w=World(no,'후'); v=World(no,'전'); o=w.o; print('##',no,NAMES[no])
    ch={q[:3]:(n0(q[3]),n0(q[4])) for q in LIST if b['x1']-4<=q[0]<=b['x2']+4 and b['z1']-4<=q[2]<=b['z2']+4}
    for a,bb in(('dark_oak_planks','spruce_planks'),('stone_bricks','dark_oak_planks')):
        M=np.zeros(w.sh,bool)
        for c,t in ch.items():
            if t==(a,bb): M[c[1]-o[1],c[2]-o[2],c[0]-o[0]]=1
        l,k=ND.label(M,np.ones((3,3,3)))
        for i,s in enumerate(ND.find_objects(l),1):
            m=l[s]==i; p0=(s[2].start+o[0],s[0].start+o[1],s[1].start+o[2]); p1=(s[2].stop-1+o[0],s[0].stop-1+o[1],s[1].stop-1+o[2])
            # 같은 면에서 맞붙은 회벽 수
            D=ND.binary_dilation(l==i,ND.generate_binary_structure(3,1)); nb=collections.Counter(io.REG.names[j] for j in w.V[D&~(l==i)]); 
            print('  ',a,'→',bb,int(m.sum()),p0,p1,'맞붙음',{q:c for q,c in nb.most_common(7) if not q.endswith('air')})
