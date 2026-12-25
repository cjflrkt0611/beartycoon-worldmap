"""고른 자리 다듬기(읽기만): 둘레 60칸 안에서 가장 평평한 자리(자리찾기2)로 옮기고, 지금 정본에서 90칸 안의 지은 블록(깎은 돌·판자·등·울타리 등)을 셈. 인자: 사당 번호들"""
import sys,json,os,subprocess; from pathlib import Path; H=Path(__file__).resolve().parent; W=H.parents[1]; sys.path[:0]=[str(W/'Source')]
import importlib,numpy as np,b31_io as io,b94_lib as L; C=importlib.import_module('12-13_공통'); A=json.load(open(os.environ['TEMP']+'/rev42/자리.json'))
KEY=('planks','brick','stairs','slab','fence','_wall','lantern','door','glass','polished','chiseled','campfire','torch','banner','barrel','chest','bed','carpet','concrete','wool','cut_','smooth_s','pillar','rail','bell','sign','ladder','candle')
for k in sys.argv[1:]:
    x,z=A[k]; y=None; inf='그대로'
    if k not in('1','2','15','16','17','21'):
        o=subprocess.run([sys.executable,'-X','utf8',str(H/'자리찾기2.py'),k,str(x),str(z),'60'],capture_output=True,text=True,encoding='utf8').stdout.split('\t'); x,y,z=map(int,o[1].split()); inf=' '.join(s.strip() for s in o[2:])
    R=90; V=C.load_box(L.AR,x-R,x+R,z-R,z+R,-40,150); nm=[str(n) for n in io.REG.names]; M=np.array([any(q in n for q in KEY) and 'moss_carpet' not in n for n in nm]); a=np.argwhere(M[V]); q=np.hypot(a[:,2]-R,a[:,1]-R) if len(a) else np.array([999.]); c=lambda r:int((q<=r).sum())
    near=a[q<=60] if len(a) else a; u,ct=np.unique([nm[V[tuple(p)]] for p in near[:4000]],return_counts=True) if len(near) else ([],[]); top=' '.join(f'{u[i]}{ct[i]}' for i in np.argsort(-np.array(ct))[:3]) if len(near) else ''
    print(k,x,y,z,'|',inf,'| 30·60·90칸:',c(30),c(60),c(90),'최단',round(float(q.min())),top,flush=True)
