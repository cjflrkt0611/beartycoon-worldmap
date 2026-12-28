from 도구 import *; L=json.loads(sys.argv[1]); f=sys.argv[2]; I=[]
for t,x,z,R,dy in L:
    b=(x-R-6,x+R+6,z-R-6,z+R+6,-40,215); V=rdw(*b); O=(b[0],b[4],b[2]); h=hmap(V,O); g=int(np.percentile(h[4:-4,4:-4],20)); c=(x,g+dy*.35,z); mt=int(h[:, :].max())
    s=Sc(V,O); I.append(pic(s,(x+R*.75,max(g+dy,1+int(h[int(min(z+R*.9,z+R+4))-b[2],int(x+R*.75)-b[0]])+3),z+R*.9),c,72,size=(620,400),ss=1,title=f'{t} ({x},{g},{z})'))
n=len(I); W_=Image.new('RGB',(620*3,400*((n+2)//3))); [W_.paste(i,((q%3)*620,(q//3)*400)) for q,i in enumerate(I)]; W_.save(PV/f)
