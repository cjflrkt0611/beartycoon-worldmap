"""리소스팩 안 부품 모형을 꺼내 설계 모서리와 함께 적음. python 모형대조39.py <폴더>"""
import sys,zipfile,pathlib,itertools; from 팩만들기 import *
def one(a):
    k,B=make(a); id_=k if k not in 짐승 else 'beast'+str(list(짐승).index(k)); o=[]
    for p,(m,s,J) in B['O'].items():
        L=[q for q in B['b'].L if q['p']==p]; T=[]
        for q in L: T+=[(q['t']+q['R']@(q['h']*np.array(g)))*U for g in itertools.product((-1,1),repeat=3)]
        o.append((f'{id_}/{PN[p]}',s,J*U,np.array(T)))
    return o
if __name__=='__main__':
    D=pathlib.Path(sys.argv[1]); D.mkdir(parents=True,exist_ok=True); z=zipfile.ZipFile('팩/resources.zip')
    with Pool(7) as p: R=p.map(one,[(k,0) for g in G for k in g['사람']]+[(k,1) for k in 짐승],chunksize=6)
    n=0
    for o in R:
        for f_,s,J,T in o:
            q=D/f_.replace('/','__'); (q.with_suffix('.json')).write_bytes(z.read(f'assets/bt_npc/models/item/npc/{f_}.json')); q.with_suffix('.cfg').write_text(f'{s} {J[0]} {J[1]} {J[2]}'); q.with_suffix('.txt').write_text('\n'.join(' '.join(f'{v:.6f}' for v in r) for r in T)); n+=1
    # 부품·그림·item 연결
    N=set(z.namelist()); bad=[]
    for q in N:
        if '/items/npc/' in q: m=json.loads(z.read(q))['model']['model'].split(':')[1]; m='assets/bt_npc/models/'+m+'.json'; (m in N) or bad.append(q); t=list(json.loads(z.read(m))['textures'].values()); bad+=[(q,x) for x in t if 'assets/bt_npc/textures/'+x.split(':')[1]+'.png' not in N]
    print('모형',n,'zip 안 모형',sum('/models/' in q for q in N),'연결 끊김',bad[:5])
