from 도구 import *
w=sys.argv[1]; d=np.load('_베른.npz' if w=='전' else '_베른_후.npz'); V=ids(d['keys'])[d['v']]; O=(2830,-40,4820); a,b,c,e=(int(q) for q in sys.argv[2:6]); V=V[:,c-O[2]:e-O[2],a-O[0]:b-O[0]]; O=(a,-40,c); h=hmap(V,O)
L=json.loads(sys.argv[6]); eyes(V,O,[(('지금 · ' if w=='전' else '고친 뒤 · ')+t,(x,int(h[z-c,x-a])+u,z),(x2,y2,z2),f) for t,x,u,z,x2,y2,z2,f in L],f'_베른눈_{w}.png')
