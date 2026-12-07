import sys, numpy as np, collections
sys.path.insert(0,'CLI작업장/Source'); import b31_io as io, b94_lib as L
B={'낚시 산장':(3638,67,4452,3668,81,4492),'그물 창고':(3644,83,4594,3676,97,4624),'어부의 집':(3781,75,4469,3823,88,4495)}
NATS={'grass_block','mud','dirt','coarse_dirt','podzol','stone','andesite','diorite','granite','gravel','clay','sand','sandstone','moss_block','rooted_dirt','tuff','deepslate','cobblestone','red_sand','terracotta'}
for lab,(x1,y1,z1,x2,y2,z2) in B.items():
  V,(X0,Z0)=L.read_box(x1-2,z1-2,x2+2,z2+2);N=io.REG.names;nm=[n.split('[')[0].split(':')[-1] for n in N]
  c=collections.Counter(); ex=[]
  for z in range(z1,z2+1):
    for x in range(x1,x2+1):
      col=V[:,z-Z0,x-X0]
      art=[y-64 for y in range(64+y1-6,64+y2+1) if nm[col[y]] not in NATS and nm[col[y]] not in('air','water','cave_air','short_grass','tall_grass','seagrass','kelp','kelp_plant','lily_pad') and not nm[col[y]].endswith(('_leaves',))]
      if not art: continue
      lo=min(art); below=nm[col[64+lo-1]]
      if below in('water','air','cave_air'):
        # 바닥까지 깊이
        y=lo-1; k=0
        while nm[col[64+y]] in('water','air','cave_air','seagrass','kelp','kelp_plant','tall_seagrass') and y>40: y-=1; k+=1
        c[below]+=1; c['깊이합']+=k
        if len(ex)<4: ex.append((x,lo,z,nm[col[64+lo]],below,k))
      c['열']+=1
  print(lab,dict(c),ex)
print('---- 물 위 열(가장 낮은 건물 블록 아래 첫 비공기 = 물)')
from PIL import Image
ims=[]
for lab,(x1,y1,z1,x2,y2,z2) in B.items():
  V,(X0,Z0)=L.read_box(x1-6,z1-6,x2+6,z2+6);N=io.REG.names;nm=[n.split('[')[0].split(':')[-1] for n in N]
  hz,wx=V.shape[1:]; img=np.zeros((hz,wx,3),np.uint8); c=collections.Counter(); gaps=collections.Counter()
  for z in range(hz):
    for x in range(wx):
      col=V[:,z,x]; ys=[y for y in range(64+40,64+120) if nm[col[y]] not in('air','cave_air')]
      top=max(ys); t=nm[col[top]]
      art=[y for y in ys if nm[col[y]] not in NATS and nm[col[y]] not in('water','short_grass','tall_grass','seagrass','kelp','kelp_plant','lily_pad','tall_seagrass') and not nm[col[y]].endswith('_leaves')]
      inbox=x1<=X0+x<=x2 and z1<=Z0+z<=z2
      if not art:
        img[z,x]=(40,110,210) if t=='water' else (90,150,70); continue
      lo=min(art); y=lo-1; k=0
      while nm[col[y]] in('air','cave_air') and y>64+40: y-=1; k+=1
      under=nm[col[y]]
      if under=='water': img[z,x]=(255,60,60) if k==0 else (255,170,0); c['물위_붙음' if k==0 else '물위_틈']+=1; gaps[k]+=1
      else: img[z,x]=(150,150,150) if k==0 else (200,120,200); c['땅위' if k==0 else '땅위_틈']+=1
  print(lab,dict(c),'틈분포',dict(sorted(gaps.items())))
  ims.append(Image.fromarray(img).resize((wx*6,hz*6),Image.NEAREST))
W=sum(i.width for i in ims)+40; H=max(i.height for i in ims); cv=Image.new('RGB',(W,H),'white'); x=0
for i in ims: cv.paste(i,(x,0)); x+=i.width+20
cv.save('CLI작업장/Preview/15-0/아칼라_물위.png')
