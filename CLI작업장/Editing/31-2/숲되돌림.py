"""고목 둘레: 28-0에서 솎은 나무를 되살림(줄기·잎·덩굴·밑동 땅). 유리·조명 장식은 되살리지 않고 잎으로. → _숲되돌림.npz (정본 쓰기 0)"""
import sys,time; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *; t=time.time()
B0,O=rd('../28-0/고목안.npz'); A,_=rd('_고목지금.npz'); H,Z,X=A.shape; R=A.copy(); N0,NA=Nm(B0),Nm(A); d=A!=B0
a=np.load('../28-0/_고목안_보조.npz'); KP=np.unpackbits(a['keep'])[:np.prod(a['sh'])].reshape(a['sh']).astype(bool)[O[1]+64:,O[2]-2520:O[2]-2520+Z,O[0]-640:O[0]-640+X][:H]
wood=N0.end(('_log','_wood'))&~N0.isin(['dark_oak_wood','dark_oak_log']); leaf=N0.end(('_leaves',))&~N0.isin(['dark_oak_leaves']); hang=N0.isin(['vine','moss_carpet','cocoa','hanging_roots']); deco=N0.end(('_glass','_froglight'))|N0.isin(['glowstone','sea_lantern','shroomlight'])
nat=NA.isin(['air','short_grass','tall_grass','fern','large_fern','azure_bluet','oxeye_daisy','allium','cornflower','poppy','dandelion','bush','leaf_litter','moss_carpet','snow','vine','grass_block','dirt','moss_block','podzol','coarse_dirt','rooted_dirt'])|NA.end(('_leaves',))
W=d&wood&nat&~KP; Lf=d&leaf&nat&~KP; S8=np.ones((3,3,3)); lab,n=ND.label(wood&~KP,S8); back=np.bincount(lab[W],minlength=n+1); tot=np.bincount(lab.ravel(),minlength=n+1); back[0]=0; tr=np.flatnonzero(back>=8); print('되살릴 줄기 덩이',len(tr),'칸',int(W.sum()),'잎',int(Lf.sum()),round(time.time()-t,1))
R[W]=B0[W]; R[Lf]=B0[Lf]
LV=N0.end(('_leaves',)); OAK=io.REG.get('oak_leaves',distance='1',persistent='true',waterlogged='false')
dc=d&deco&nat&~KP&NA.isin(['air']); near=ND.binary_dilation(Lf|W,S8); cnt=ND.convolve((Nm(R).end(('_leaves',))).astype(np.int8),np.ones((3,3,3),np.int8),mode='constant'); fill=dc&(cnt>=5); R[fill]=OAK; print('장식 자리',int(dc.sum()),'잎으로 메움',int(fill.sum()))
# 밑동 땅: 되살린 줄기가 땅에 닿는 둘레 4칸
soil=['grass_block','dirt','podzol','moss_block','coarse_dirt','rooted_dirt','stone','andesite','tuff','gravel','mud']; S0=N0.isin(soil); SA=NA.isin(soil)|NA.isin(['air','short_grass','fern','azure_bluet','oxeye_daisy','allium','cornflower','dandelion','bush','leaf_litter','large_fern','tall_grass','snow'])
bs=W&ND.binary_dilation(S0,S8); foot=ND.binary_dilation(bs.any(0),iterations=4); yb=np.where(bs.any(0),np.argmax(bs,0),999); g=d&(S0|N0.isin(['air']+STAND))&SA&foot[None]&~KP&(np.arange(H)[:,None,None]<80); R[g]=B0[g]; print('밑동 땅',int(g.sum()))
hg=d&hang&nat&~KP&ND.binary_dilation(W|Lf|g,S8); R[hg]=B0[hg]; print('덩굴 등',int(hg.sum()))
ch=R!=A; print('받침 없는 것',support(R,ch)); l2,n2=ND.label(solidmask(R),S8); z2=np.bincount(l2.ravel(),minlength=n2+1); z2[0]=0; q2=ch&(l2!=z2.argmax())&(l2>0); print('26방으로도 안 이어진 되살린 칸 지움',int(q2.sum()),collections.Counter(NM[R[q2]].tolist()).most_common(5)); R[q2]=AIR; ch=R!=A
# 줄기에 안 이어진 되살린 잎(26방 한 덩이 안에 줄기가 없음)
NR=Nm(R); wl=NR.end(('_leaves','_log','_wood')); lb,m=ND.label(wl,S8); hw=np.zeros(m+1,bool); hw[np.unique(lb[NR.end(('_log','_wood'))])]=1; q=wl&~hw[lb]&ch; R[q]=AIR; print('줄기 없는 잎 지움',int(q.sum()))
ch=R!=A; print('바뀐 칸',int(ch.sum()),collections.Counter(NM[R[ch]].tolist()).most_common(14),round(time.time()-t,1)); b=Bd(R,O); save('_숲되돌림.npz',b)
import 고목땅그림 as Gm; hs,zs,xs=A.shape; ims=[Gm.label(Gm.shade(q_[:200]).resize((xs*3//2,zs*3//2)),s_,26) for s_,q_ in (('지금',A),('나무 되살림',R))]; Gm.grid_im(ims,2).save('../../Preview/31-3/_위_되살림.png'); print(round(time.time()-t,1))
