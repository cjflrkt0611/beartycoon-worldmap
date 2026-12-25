"""사당 둘레에서 단단한 블록 속에 묻힌 동물 찾기. 인자 '옮김'이면 그 자리 바로 위 빈 곳(사당 몸체면 문 앞 돌아올 자리 옆)으로 옮김(엔티티 리전 백업 뒤). 게임 꺼짐 확인"""
import sys,struct,shutil,subprocess; go='옮김' in sys.argv; sys.argv=['x']; from 입구쓰기 import *; ER=L.AR.parent/'entities'; B=W/'백업/15-1/24-1_사당엔티티2_전/entities'
f8=lambda q:q[1] if not isinstance(q[1],(bytes,bytearray)) else struct.unpack('>d',q[1])[0]
if go and b'javaw.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe','/NH'],capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있음')
n=0; P_={}
for k in SITE:
    sx,sy,sz,p=SITE[k]; R0=48; V=C.load_box(L.AR,sx-R0,sx+R0+1,sz-R0,sz+R0+1,sy-40,sy+60); nm=np.array([q.split(':')[-1] for q in io.REG.names]); hard=~np.array([q.endswith(('air','_carpet','_tulip','_slab','_leaves')) or q in('water','snow','fern','large_fern','bush','short_grass','tall_grass','short_dry_grass','tall_dry_grass','leaf_litter','dead_bush','lilac','dandelion','vine','sweet_berry_bush','cornflower','poppy','oxeye_daisy','azure_bluet','wildflowers','pink_petals','firefly_bush') for q in nm])[V]
    for cx in range((sx-R0)>>4,((sx+R0)>>4)+1):
        for cz in range((sz-R0)>>4,((sz+R0)>>4)+1):
            fn=ER/f'r.{cx>>5}.{cz>>5}.mca'
            if not fn.exists() or fn.stat().st_size==0: continue
            raw=P_.setdefault(fn,[fn.read_bytes(),{}])[0]; i=(cx&31)+(cz&31)*32; pl=io.payload(raw,i)
            if pl is None: continue
            name,root=io.parse(pl)
            if 'Entities' not in root: continue
            for e in root['Entities'][1][1]:
                pos=e['Pos'][1][1]; x_,y_,z_=[struct.unpack('>d',v)[0] if isinstance(v,(bytes,bytearray)) else float(v) for v in pos]; id_=e['id'][1]; a,b,c=int(np.floor(y_+.01))-sy+40,int(np.floor(z_))-sz+R0,int(np.floor(x_))-sx+R0
                if not(0<=a<98 and 0<=b<97 and 0<=c<97) : continue
                if any(q in str(id_) for q in('item_frame','painting','display','marker','interaction','armor_stand')): 
                    if np.hypot(b-R0,c-R0)<30: print(k,'표지류',id_,round(x_,1),round(y_,1),round(z_,1))
                    continue
                if hard[a,b,c]:
                    n+=1; print(k,'묻힘',id_,round(x_,1),round(y_,1),round(z_,1),nm[V[a,b,c]])
                    if go and 'item' not in str(id_):          # 같은 청크 안 가장 가까운, 딛고 설 수 있는 칸
                        best=None
                        for X in range(cx*16+1,cx*16+15):
                            for Z in range(cz*16+1,cz*16+15):
                                bb,cc=Z-sz+R0,X-sx+R0
                                if not(1<=bb<96 and 1<=cc<96): continue
                                for aa in range(max(a-12,1),min(a+14,97)):
                                    if hard[aa-1,bb,cc] and not hard[aa:aa+2,bb,cc].any(): d=3*hard[aa:aa+2,bb-1:bb+2,cc-1:cc+2].any()+abs(X+.5-x_)+abs(Z+.5-z_)+abs(aa-a)*.5; best=min(best or (9e9,),(d,X+.5,float(aa+sy-40),Z+.5))
                        assert best; print('   →',best[1:]); e['Pos'][1][1][:]=[struct.pack('>d',v) for v in best[1:]]; e['fall_distance']=(6,struct.pack('>d',0.)); P_[fn][1][i]=io.serialize(name,root)
print('묻힌 동물',n)
if go:
    B.mkdir(parents=True,exist_ok=True)
    for fn,(raw,pt) in P_.items():
        if pt: (B/fn.name).exists() or shutil.copy2(fn,B/fn.name); io.write_region(fn,raw,pt); q=fn.read_bytes(); print(fn.name,'고친 청크',len(pt),'다시 읽음',all(io.payload(q,i) is not None for i in pt))
