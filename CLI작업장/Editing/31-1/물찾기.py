"""고리 고원 둘레 물·폭포 지도. 물찾기.py <rx> → _물_<rx>.npz (겉 높이, 물 윗면, 흐르는 물 세로 길이, 겉 재질 색)"""
import sys; sys.path[:0]=['../26-0']; from 공통 import *
rx=int(sys.argv[1]); H=[];WT=[];FL=[];SF=[]
for rz in range(4,9):
    V=C.load_box(Path(L.AR),rx*512,rx*512+512,rz*512,rz*512+512,-40,200); N=np.array(io.REG.names); T=C.tables(); n=len(N); w=(N=='water')[V]; so=~(T['air'][:n]|T['plant'][:n]|T['tree'][:n]|T['fluid'][:n])[V]; top=lambda m:np.where(m.any(0),m.shape[0]-1-np.argmax(m[::-1],0)-40,-99).astype(np.int16); h=top(so); H.append(h); WT.append(top(w)); lv=np.array([p.get('level','0')!='0' for p in io.REG.props])[V]; FL.append((w&(top(w)[None]>-99)&(np.concatenate([w[1:],w[:1]*0])) & lv).sum(0).astype(np.int16)); SF.append(np.take_along_axis(V,np.maximum(h,-39)[None]+40,0)[0])
u,i=np.unique(np.concatenate(SF),return_inverse=True); np.savez_compressed(f'_물_{rx}.npz',h=np.concatenate(H),w=np.concatenate(WT),f=np.concatenate(FL),s=i.reshape(-1,512).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
