from 도구 import *; Q=[np.load(f'_고원{k}.npz') for k in range(4)]; G=np.concatenate([q['G'] for q in Q]); F=np.concatenate([q['F'] for q in Q]); X0,Z0=4230,1030
np.savez_compressed('_고원.npz',G=G,F=F); h=np.clip((G.astype(int)-60)*1.6,0,255).astype(np.uint8); im=np.stack([h//2,h,h//3],-1); im[F&2>0]=(20,80,30); im[F&8>0]=(170,170,170); im[F&4>0]=(50,90,220); im[F&1>0]=(230,60,200)
I=Image.fromarray(im); d=ImageDraw.Draw(I)
for x in range(4300,5690,100): d.line([(x-X0,0),(x-X0,I.height)],fill=(255,255,255)); d.text((x-X0+2,2),str(x),fill=(255,255,0))
for z in range(1100,2370,100): d.line([(0,z-Z0),(I.width,z-Z0)],fill=(255,255,255)); d.text((2,z-Z0+2),str(z),fill=(255,255,0))
I.save(PV/'_고원.png')
S=json.load(open('../24-1/입구_N.json',encoding='utf8')) if Path('../24-1/입구_N.json').exists() else {}; print(type(S),str(S)[:300])
