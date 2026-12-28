import sys; sys.path.insert(0,'검토A'); from 공 import *
for t in sys.argv[1:]:
    tag='합_풍화바위_'+t; b=box([tag],14,14); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,[tag]); nv=names(V); ch=V!=N; n=names(N)
    # 바위 덩이별
    add=ch&TT['air'][V]; col=ch.any(0); l,k=ND.label(ND.binary_dilation(col,iterations=2)); h0,h1=hmap(V,O),hmap(N,O)
    print('==',t,'바위',k)
    art=TT['art'][V]; log=np.char.endswith(nv,('_log')) if False else np.array([q.endswith(('_log','_wood','_leaves')) for q in io.REG.names]+[False])[V]
    path=np.array([q in('dirt_path','gravel','coarse_dirt','cobblestone','stone_bricks','packed_mud','rooted_dirt') for q in io.REG.names]+[False])[V]
    print(' 덮은 인공물 칸',int((ch&art).sum()),'나무 칸',int((ch&log).sum()),'길 재료 칸',int((ch&path).sum()))
    wool=np.array([q.endswith('_wool') or q.endswith('_fence') or q.endswith('_planks') for q in io.REG.names]+[False])[V]; near=ND.binary_dilation(ch,iterations=2)
    q=np.argwhere(wool&near); print(' 2칸 안 천막·널',len(q),[(P(O,p),str(nv[tuple(p)])) for p in q[:4]])
    for i,s in enumerate(ND.find_objects(l)):
        m=(l[s]==i+1)&col[s]; hh=(h1-h0)[s][m]
        if m.sum()>6: print('  바위',i+1,'x',s[1].start+O[0],s[1].stop+O[0]-1,'z',s[0].start+O[2],s[0].stop+O[2]-1,'칸',int(m.sum()),'높이',int(hh.max()),'땅 Y',int(h0[s][m].min()),int(h0[s][m].max()))
    topmap(N,O,f'_검토A_5위_{t}.png',scale=max(2,min(5,900//N.shape[2])),grid=50)
