from 공 import *
import struct,gzip
raw=(Path(L.AR).parent/'entities/r.9.6.mca').read_bytes(); c=Counter()
for i in range(1024):
    pl=io.payload(raw,i)
    if pl is None: continue
    for g in io.parse(pl)[1]['Entities'][1][1]:
        if str(g['id'][1]).endswith('item'):
            c[(str(g['Item'][1]['id'][1]),io.gint(g,'Age') if 'Age' in g else None)]+=1
print(c)
W_=Path(L.AR).parents[3]
for f in list((W_/'players').rglob('*.dat')):
    b=gzip.decompress(f.read_bytes()); i=b.find(b'\x09\x00\x03Pos')
    if i<0: print(f.parent.name,f.name[:4],'Pos 없음'); continue
    x,y,z=struct.unpack('>3d',b[i+11:i+35]); print(f.parent.name,'가운데 기준',round(x-4968,1),round(y,1),round(z-3493,1),'피라미드 안' if max(abs(x-4968),abs(z-3493))<98 else '')
# 숨은 계단 문·기둥, 등 사이 거리, 못 깊이·벽 두께
air=N=='air'; ex=np.minimum.reduce([ndi.distance_transform_cdt(~air[y],'chessboard') for y in[0]])
# 바깥 공기까지 벽 두께(칸)
yy=np.arange(264)[:,None,None]-64; r=np.maximum(abs(np.arange(341)-170)[None,:,None],abs(np.arange(341)-170)[None,None,:]); 
ao=np.load(H/'_옛.npy'); sky=np.logical_and.accumulate((N=='air')[::-1],0)[::-1]; z0=slice(72,260); inn=air&~sky; inn[:,256:]=0
d=ndi.distance_transform_cdt(~sky,'chessboard'); q=np.where(inn&(yy>=4)&(r<=88),d,999); k=np.unravel_index(q.argmin(),q.shape); print('안쪽 빈칸에서 바깥까지 가장 얇은 곳',int(q.min())-1,'칸',rel(k)); 
for nm,s in(('별의 방',np.s_[148:160,145:185,155:190]),('왕의 방',np.s_[128:146]),('대회랑 위',np.s_[118:140]),('오름·전당',np.s_[68:92])): t=q[s]; print(nm,int(t.min())-1)
S=set(map(tuple,np.argwhere(np.isin(N,['lantern','soul_lantern'])&(r<=97)))); print('등 수',len(S))
