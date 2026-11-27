import json,os
R=r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\11-1'
for f in ('chk.json','summary.json'):
    d=json.load(open(os.path.join(R,f),encoding='utf-8'))
    print(f,type(d),len(d))
    if f=='chk.json':
        for k in ('sp3_p13_alchemy','sp3_p21_arcade','sp3_p8_foundry','sp3_p5_lighthouse','sp3_p4_shop_tea','sp3_p1_powerplant','des3_d15_shrine','des3_d6_alchemy','des3_d8_house_dome','elf_e2_stump_big','lob10_s4_guild_o','mel_h6_long','sp3_p2_trade','sp3_p20_subhangar','lob10_h3_t_tower','vol_v1_trade','emblem_alchemy_small','lob7_entry_tower4','sp_p11_base','sp3_p9_row','sp3_p3_shop_parts','lob10_h5_mansard','lob10_s16_gatehouse','lob10_s18_u_towers','lob10_s1_corner_shop'):
            for kk in (k,'bt_'+k):
                if kk in d: print(kk, d[kk].get('유리판'), d[kk].get('창없는방'), d[kk].get('창없는방예'))
    else: print(str(d)[:1500])
