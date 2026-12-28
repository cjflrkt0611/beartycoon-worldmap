from 도구 import *; d=np.load('_네모합.npz'); N,S,T=d['N'],d['S'],d['T']; D=json.load(open('../../QA/22-8/건물재기.json',encoding='utf8'))
m=ND.binary_closing(N>=3,iterations=4); m=ND.binary_opening(m,iterations=2); l,k=ND.label(m,np.ones((3,3))); sl=ND.find_objects(l); R=[]
SK=[(4815,5130,3340,3655),(1500,1900,4480,4940),(4700,5400,1550,2300)]
for i,s in enumerate(sl):
    h,w=s[0].stop-s[0].start,s[1].stop-s[1].start; z0,x0=s[0].start,s[1].start
    if max(h,w)<28 or min(h,w)<16: continue
    if any(a<=x0+w/2<b and c<=z0+h/2<e for a,b,c,e in SK): continue
    nm={r['이름'] for r in D if r['자리'][0]-3<x0+w/2<r['자리'][0]+r['크기'][0]+3 and r['자리'][2]-3<z0+h/2<r['자리'][2]+r['크기'][2]+3}
    if nm: continue
    q=l[s]==i+1; R.append((h*w,x0,z0,w,h,round(float(q.mean()),2),int(np.median(T[s][q])),int(np.median(N[s][q])),int(np.median(S[s][q]))))
R=sorted(R,reverse=True); print(len(R)); [print(i,r[1:]) for i,r in enumerate(R[:48])]
P=[]; 
for i,(a,x0,z0,w,h,f,t,n,s) in enumerate(R[:48]):
    p=8; W=min(max(w,h)+2*p,130); cx,cz=x0+w//2,z0+h//2; x1,z1=max(0,cx-W//2),max(0,cz-W//2); V=rdw(x1,x1+W,z1,z1+W,max(-60,t-25),min(215,t+40)); topmap(V,(x1,0,z1),'_t.png',1); I=Image.open(PV/'_t.png').convert('RGB').resize((230,230),0); dd=ImageDraw.Draw(I); dd.text((3,3),f'{i} {x0},{z0} {w}x{h} y{t}',fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0)); P.append(I)
O_=Image.new('RGB',(230*8,230*((len(P)+7)//8))); [O_.paste(p,((i%8)*230,(i//8)*230)) for i,p in enumerate(P)]; O_.save(PV/'_네모모음.png')
