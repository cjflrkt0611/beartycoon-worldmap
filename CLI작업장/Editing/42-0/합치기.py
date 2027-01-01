"""자리마다의 목록을 하나로: 합_물가.npz, 시험용 _합A·_합B"""
import numpy as np,자리
def merge(ks,f):
    C,B,A,K=[],[],[],{}
    for k in ks:
        d=np.load(f'_{k}.npz'); m=np.array([K.setdefault(str(q),len(K)) for q in d['keys']]); C.append(d['c']); B.append(m[d['b']]); A.append(m[d['a']])
    c=np.concatenate(C); assert len(np.unique(c,axis=0))==len(c),'겹친 칸'; np.savez_compressed(f,c=c,b=np.concatenate(B).astype(np.int32),a=np.concatenate(A).astype(np.int32),keys=np.array(list(K))); print(f,len(c),'리전',len(np.unique(c[:,[0,2]]>>9,axis=0)))
al=list(자리.S); merge(al,'합_물가.npz'); merge(['1','4가','4나','4다','7나','폭','6가'],'_합A.npz'); merge(['2','5가','5나','5다','7가','6나'],'_합B.npz')
