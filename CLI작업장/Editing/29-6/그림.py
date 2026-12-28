import sys; from 공용 import *; from 눈그림 import *; PV=H_.parent.parent/'Preview/29-6'; PV.mkdir(exist_ok=True)
VW=json.load(open('_보기.json',encoding='utf8'))
for k in sys.argv[1:]:
    G,t,e,l,f=VW[k]; r=110 if G=='현재' else 70; yy=(-64,110) if l[0]<3600 else (110,230) if l[1]>100 else (-30,100); b=(min(e[0],l[0])-r,max(e[0],l[0])+r,min(e[2],l[2])-r,max(e[2],l[2])+r,*yy)
    V=C.load_box(AR,*b); c,_,a=rdl('고침3.npz' if G=='현재' else f'합_{G}.npz' if G in('사막','황혼','바람') else f'{G}.npz'); m=inb(c,b); c=c[m]; V[c[:,1]-b[4],c[:,2]-b[2],c[:,0]-b[0]]=a[m]; pic(Sc(V,(b[0],b[4],b[2])),e,l,f,size=(800,500),title=t).save(PV/f'{k}.png')
