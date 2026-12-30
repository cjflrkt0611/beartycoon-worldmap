"""36-1에서 쓴 칸 목록을 짓기 직전 사본(12/30 18:39)에 쓴 순서대로 다시 얹어 마지막 모습을 만들고, 12/29판과 다른 칸만 25-0 형식으로. 게임이 연 세계는 읽지 않음. python 인계묶기.py <나갈 폴더>"""
import sys,json,lzma,base64,collections,importlib.util,re; from pathlib import Path
sys.argv,OUT=[sys.argv[0]],Path(sys.argv[1]).resolve(); sys.path.insert(0,'../26-0'); from 공통 import *; import numpy as np
G_=mod('G',WS/'Source/15-1_고침.py'); D=Path('../../../output/월드정본').resolve(); S0,S1=(D/f'BearTycoon_W07_건축배치_정본_{t}'/'dimensions/minecraft/overworld/region' for t in('20261229_0436','20261230_1839'))
순서='광1 광3 광4 광5 광6옛 광7 광8 광9 광10 고침 광6되돌림 광6 광1r 광3r 광4r 광5r 광7r 광8r 광9r 광10r 고침2 던1 던2 던3 던5 던6 던7 던8 던9 던2속 고침던2 고침던3 고침던8 고침던9'.split()
sp=importlib.util.spec_from_file_location('ap',OUT/'apply.py'); ap=importlib.util.module_from_spec(sp); sp.loader.exec_module(ap)
def rid(k): return io.REG.get(k.split('[')[0].split(':')[-1],**dict(e.split('=') for e in re.findall(r'\w+=\w+',k)))
L=[]
for n in 순서:
    z=np.load(f'합_{n}.npz'); K=np.array([rid(str(k)) for k in z['keys']]); L.append((n,z['c'],K[z['b']],K[z['a']]))
CH=sorted({(x>>4,q>>4) for _,c,_,_ in L for x,q in np.unique(c[:,[0,2]]>>4<<4,axis=0).tolist()}); R0,R1={},{}; W={}; BE0={}
def pay(Rc,S,cx,cz):
    r=(cx>>5,cz>>5); 
    if r not in Rc: Rc[r]=(S/f'r.{r[0]}.{r[1]}.mca').read_bytes()
    return io.payload(Rc[r],(cz&31)*32+(cx&31))
def vol(p): return io.chunk_volume(io.parse(p)[1])
for c in CH: p=pay(R0,S0,*c); W[c]=[vol(p),vol(pay(R1,S1,*c)).copy()]; BE0[c]=ap.held(ap.parse(p)[1])
M={c:np.zeros(W[c][0].shape,bool) for c in CH}; print('청크',len(CH),'짓기 전 사이에 저절로 달라진 칸(12/29→12/30)',sum(int((a!=b).sum()) for a,b in W.values())); 어긋=0
for n,c,b,a in L:
    key=(c[:,0]>>4)*100000+(c[:,2]>>4)
    for k in np.unique(key):
        m=key==k; t=(int(k)//100000,int(k)%100000); q=c[m]; i=(q[:,1]+64,q[:,2]&15,q[:,0]&15); v=W[t][1]; e=int((v[i]!=b[m]).sum()); 어긋+=e; 
        if e: print('전 블록 어긋남',n,t,e)
        v[i]=a[m]; M[t][i]=True
print('목록',len(L),'차례 전 블록 어긋남',어긋)
by=collections.defaultdict(list); [by[c[0]>>5,c[1]>>5].append(c) for c in CH]; T=collections.Counter(); known={}; 끝모습=[]
for r,C in by.items():
    pal={}; P=lambda g:pal.setdefault(int(g),len(pal)); chunks={}; bes=[]
    for cx,cz in C:
        vb,vn=W[cx,cz]; d=M[cx,cz]&(vb!=vn); idx=np.flatnonzero(d)
        if not len(idx): continue
        A,B=vb.reshape(-1)[idx],vn.reshape(-1)[idx]; cut=np.flatnonzero((np.diff(idx)!=1)|(np.diff(A)!=0)|(np.diff(B)!=0))+1; runs=[]; last=0
        for p,t in zip(np.append(0,cut).tolist(),np.append(cut,len(idx)).tolist()): runs+=[int(idx[p])-last,t-p,P(A[p]),P(B[p])]; last=int(idx[p])+t-p
        chunks[f'{cx},{cz}']=runs; T['칸']+=len(idx); T['청크']+=1
        for y,z,x in np.argwhere(d):
            k=(cx*16+int(x),int(y)-64,cz*16+int(z)); n=io.REG.names[int(vn[y,z,x])]; 끝모습.append((*k,int(vn[y,z,x])))
            if n in G_.BEID: bes.append([*k,base64.b64encode(io.serialize('',G_.be_new({'후':n,'x':k[0],'y':k[1],'z':k[2]}))).decode()])
            if k in BE0[cx,cz]: known['%d,%d,%d'%k]=BE0[cx,cz][k]
    T['엔티티']+=len(bes); T['리전']+=1
    with lzma.open(OUT/'blocks'/f'r.{r[0]}.{r[1]}.json.xz','wt',encoding='utf8',preset=9) as f: json.dump(dict(region=f'r.{r[0]}.{r[1]}',palette=[io.REG.keys[g] for g in pal],chunks=chunks,block_entities=bes),f,ensure_ascii=False,separators=(',',':'))
json.dump(dict(base='dev-2026.12.29-03',map_base='v2026.12.29',map_new='12/30 던전 입구 여덟 곳, 광산 입구 아홉 곳',world='BearTycoon_W07_Worldmap',add_datapacks=[],remove_datapacks=[],keep_open=[],keep_main=[[3228,90,3231,3228,121,3231]],remove_entities=[],known_items=known),open(OUT/'changes.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
q=np.array(끝모습); u,i=np.unique(q[:,3],return_inverse=True); np.savez_compressed('_인계끝모습.npz',c=q[:,:3].astype(np.int32),a=i,keys=np.array([io.REG.keys[int(j)] for j in u])); print(dict(T),'물건 든 옛 상자',len(known))
