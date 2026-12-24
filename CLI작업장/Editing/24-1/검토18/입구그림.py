import sys; k,tag=sys.argv[1].split('_'); k=int(k); eyes=[tuple(float(v) for v in e.split(',')) for e in sys.argv[2:]]; from 입구더 import *; from PIL import Image
L,A,B,NA,NB,s=load(k); 
W_=Image.new('RGB',(760,300))
for i,e in enumerate(eyes):
    for j,V in enumerate((A,B)):
        q=I.M(X=48,Z=48,Y0=30,Y1=50,ground=False); q.V=V.copy(); W_.paste(I.shot(q,e[:3],e[3:],size=(380,300),fov=65,sun=(.7,.55,.75)),(380*j,0))
p=os.environ['TEMP']+f'/rev18/g{k}_{tag}.png'; W_.save(p); print(p,os.path.exists(p))
