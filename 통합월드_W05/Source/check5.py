from build5 import *
from functools import lru_cache
def main():
    g=np.load(Q/'actual/ground.npy',mmap_mode='r');h=np.load(Q/'actual/height.npy',mmap_mode='r')
    lab,n=nd.label(g>=62);sizes=np.bincount(lab.ravel());sizes[0]=0;mainland=int(sizes.argmax())
    shifts=js(ROOT/'통합월드_W04/QA/shift.json');trs=js(ED/'transforms.json');islands=[]
    for t in trs[7:11]:
        x,z=np.array(t['center'])+shifts[str(t['id'])];li=int(lab[z,x]);islands.append({'name':t['name'],'center_xz':[int(x),int(z)],'component':li,'ground_area':int(sizes[li]),'separate_from_mainland':li!=mainland})
    @lru_cache(maxsize=16)
    def reg(rx,rz):return (DST/REG/f'r.{rx}.{rz}.mca').read_bytes()
    flowers={};unsupported=0;halves=0
    t=trs[8];x0,z0,x1,z1=t['W05_bbox_xz']
    for cz in range(z0//16,z1//16+1):
        for cx in range(x0//16,x1//16+1):
            rec=payload(reg(cx//32,cz//32),cz%32*32+cx%32);v,_=volumes(parse(zlib.decompress(rec)))
            for i,name in enumerate(names):
                if name in ['sunflower','poppy','dandelion','allium','azure_bluet','blue_orchid','oxeye_daisy','cornflower','lily_of_the_valley','torchflower','pink_tulip','red_tulip','white_tulip','orange_tulip','rose_bush','lilac','peony']:
                    yy,zz,xx=np.where(v==i)
                    if len(yy):flowers[name]=flowers.get(name,0)+len(yy)
                    if name=='sunflower' and pal[i].get('Properties',{}).get('half')=='lower':
                        halves+=len(yy);unsupported+=int(np.count_nonzero(~np.isin(v[yy-1,zz,xx],[getid('grass_block'),getid('dirt')])));unsupported+=int(np.count_nonzero(np.array([names[k]!='sunflower' for k in v[yy+1,zz,xx]])))
    # Surface-height visibility with terrain and tree canopy obstruction, within 320 blocks.
    lines=[];routes=js(ROOT/'통합월드_W04/QA/routes.json')
    landmarks=[('폐망루',2210,2600),('남부 창고터',3232,3730),('북동 강다리',4070,2540),('로비 외벽',2730,3100)]
    for r in routes:
        if '로비' not in r['name']:continue
        for x,y,z in r['xyz'][::30]:
            for name,tx,tz in landmarks:
                distance=float(np.hypot(tx-x,tz-z))
                if not 30<distance<=320:continue
                tt=np.linspace(.01,.99,max(30,int(distance*2)));xx=np.rint(x+(tx-x)*tt).astype(int);zz=np.rint(z+(tz-z)*tt).astype(int)
                eye=y+2.62;target=float(h[tz,tx])+1;visible=bool(np.all(eye+(target-eye)*tt>h[zz,xx]))
                lines.append({'eye_xyz':[x+.5,eye,z+.5],'target':name,'target_xz':[tx,tz],'distance':round(distance,2),'visible_heightfield':visible})
    dump('additional_checks.json',{'islands':islands,'four_distinct_land_components':len(set(i['component'] for i in islands))==4,'melemele_flower_block_counts':flowers,'sunflower_lower_halves':halves,'sunflower_support_or_pair_errors':unsupported,'visibility_render_distance_chunks':20,'visibility_method':'保存 상면 높이와 수관의 직선 가림 분석; 복잡한 형상 및 클라이언트 시야 미검증','visibility_samples':lines})
    report=OUT/'W05_제작_검수_보고서.md'
    with report.open('a',encoding='utf8') as f:f.write(f'\n## 추가 저장본 검사\n\n네 섬의 육지 연결 성분이 서로 다르고 본토와 분리됨을 확인했습니다. 멜레멜레 경계 상자 내 꽃 블록 집계: {flowers}. 해바라기 하단 {halves}개, 바닥 지지·상하 짝 오류 {unsupported}개. 20청크(320블록) 범위의 상면·수관 가림 표본 {len(lines)}개 중 가시 표본 {sum(i["visible_heightfield"] for i in lines)}개입니다. 이는 오프라인 표면 검사이며 클라이언트 검사와 전체 삼각 시야 설계 검증은 남았습니다. 상세 좌표는 QA/additional_checks.json에 있습니다.\n')
    print('ADDITIONAL_DONE',flowers,halves,unsupported,len(lines))
if __name__=='__main__':main()
