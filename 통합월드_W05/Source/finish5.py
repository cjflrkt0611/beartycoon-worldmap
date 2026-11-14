from build5 import *
import atlas, engine, zipfile, traceback
def main():
    # Each derived map starts from W04's decoded data, updating all W05 edited chunks.
    A=Q/'actual';A.mkdir(exist_ok=True)
    for k in ['ground','height','fluid','topid','biome']:shutil.copy2(ROOT/f'통합월드_W04/QA/actual/{k}.npy',A/(k+'.npy'))
    aa={k:np.load(A/(k+'.npy'),mmap_mode='r+') for k in ['height','topid']}
    patch=np.load(ED/'patches.npz')['xyz_state'];chunks=set((int(x)//16,int(z)//16) for x,y,z,k in patch)
    nonair=np.array([n not in ('air','cave_air','void_air') for n in names]); counts=0
    for rp in sorted((DST/REG).glob('*.mca')):
        rx,rz=map(int,rp.stem.split('.')[1:]);data=rp.read_bytes()
        for i in range(1024):
            rec=payload(data,i)
            if rec is None:continue
            cx,cz=rx*32+i%32,rz*32+i//32;assert 0<=cx<375 and 0<=cz<375;counts+=1
            if (cx,cz) not in chunks:continue
            root=parse(zlib.decompress(rec));assert(root['xPos'][1],root['zPos'][1])==(cx,cz)
            vv,_=volumes(root);h=319-np.argmax(nonair[vv][::-1],axis=0);zz,xx=np.mgrid[:16,:16];s=np.s_[cz*16:cz*16+16,cx*16:cx*16+16];aa['height'][s]=h;aa['topid'][s]=vv[h+64,zz,xx]
    assert counts==140625
    for v in aa.values():v.flush()
    atlas.actual=lambda k:np.load(A/(k+'.npy'),mmap_mode='r')
    _,im=atlas.read_img((0,0,6000,6000),3,'W02',True)
    plate=atlas.Image.new('RGB',(2180,2260),atlas.BG);plate.paste(im,(100,140));d=atlas.ImageDraw.Draw(plate)
    atlas.label(d,(100,24),'베어타이쿤 통합 월드 W05',42,b=True);atlas.label(d,(100,88),'저장 블록 기반 지도 · 북쪽 −Z · 동쪽 +X · Java 26.2',22)
    marks=atlas.MARKS[:8]+[('학원 부지',1785,4410),('늪지대',1800,4770)]
    shifts=js(ROOT/'통합월드_W04/QA/shift.json')
    trs=js(E/'transforms.json')
    for t in trs[7:11]:
        x,z=np.array(t['center'])+shifts[str(t['id'])];marks.append((t['name'].split(' F7')[0],x,z))
    for name,x,z in marks:atlas.stamp(d,100+x/3,140+z/3,name,22)
    for t in range(0,6001,1000):
        atlas.label(d,(100+t/3,2153),str(t),17,anchor='mt');atlas.label(d,(90,140+t/3),str(t),17,anchor='rm')
    atlas.north(d,145,160);atlas.scale(d,150,2080,500/3,500)
    atlas.label(d,(100,2200),'6,000 × 6,000 블록 · 황갈색: 이동로 · 청록–남색: 수계 · 표본 간격 3블록',20)
    plate.save(P/'W05_실제데이터_지도.png')
    # Reserve expansion defines usable planning ground, independently of building proposals.
    z,x=np.mgrid[450:720,4200:4610];core=(x>=4333)&(x<4517)&(z>=546)&(z<653)
    dist=nd.distance_transform_edt(~core);score=dist+.7*np.sin(x/31)*np.cos(z/23);idx=np.argsort(score.ravel(),kind='stable')[:184*107*2]
    reserve=np.zeros(core.shape,'u1');reserve.ravel()[idx]=1;np.save(ED/'castle_reserve.npy',reserve)
    save(ED/'sites.json',{'castle':{'origin_xz':[4200,450],'baseline_definition':'TN01 성벽 축간 184×107','before_area':184*107,'reserved_area':int(reserve.sum()),'ratio':2,'mask':'castle_reserve.npy','physical_grading':'기존 설원 지반 이용; 추가 건물 없음'},'academy':{'baseline_area':4171,'reference_expanded_area':20858,'ratio':20858/4171,'center_xz':[1787,4428],'status':'기존 확대 지반 활용; 본관과 탑 구성은 미확정 제안이며 시공하지 않음'}})
    for t in trs:
        dx,dz=shifts.get(str(t['id']),[0,0]);t['W05_translation_from_W01_xz']=[dx,dz];t['W05_bbox_xz']=(np.array(t['global_core_bbox_xz'])+[dx,dz,dx,dz]).tolist()
    save(ED/'transforms.json',trs)
    dump('extent.json',{'present_chunks':counts,'expected_chunks':140625,'design_bounds_xz':[0,0,5999,5999],'current_edited_chunks_decoded':len(chunks)})
    engine.NEW=DST;engine.QA=Q;engine.sample_points=lambda:shutil.copy2(Q/'collision.csv',Q/'collision_w02.csv')
    shutil.copytree(ROOT/'통합월드_W02/QA/regions',Q/'regions',dirs_exist_ok=True)
    save(Q/'collision_groups.json',{'W05_existing_main_routes':len((Q/'collision.csv').read_text().splitlines())})
    try:engine.main()
    except Exception: (Q/'engine_exception.txt').write_text(traceback.format_exc())
    log=(Q/'engine_26_2.log').read_text(encoding='utf8',errors='replace') if (Q/'engine_26_2.log').exists() else ''
    dump('current_engine.json',{'world_load_pass':'WORLD_LOAD_PASS' in log,'exact_border_pass':'EXACT_PLAY_BORDER_PASS' in log,'results':[l for l in log.splitlines() if any(k in l for k in ['CHUNK_CODEC_PASS','HEIGHT_FIELDS','COLLISION_SHAPE_CHECK'])],'client_walk':False,'long_fluid_ticks':False})
    checks=js(Q/'current_data_check.json');eng=js(Q/'current_engine.json')
    notes=f'''# W05 제작 결과

실행 폴더는 Minecraft/BearTycoon_W05_6000입니다. W04 실행 블록을 기반으로 6개 접경의 군락형 재질 전이를 수정했습니다. 원본 보존 의무는 적용하지 않았으며 기존 지역 지형과 동선은 재사용했습니다.

이번 수정은 표면 연결 품질을 보완한 작업입니다. 첨부 개념도 전체를 새 지형으로 재구축한 완성본이라고 판정하지 않습니다. 지역별 고유 특징 전수 검수, 길망의 실제 삼거리 전수 검사, 20청크 시야 검사와 장시간 유체 검사가 남았습니다.

설계 범위 X/Z 0–5999, 북쪽 −Z. 140,625청크의 저장 위치·페이로드를 확인했습니다. 수정 {checks['changed_chunks']:,}청크를 재판독했고 직렬화 차이 오류 {checks['edited_chunk_roundtrip_errors']}개입니다. 변경 지반 열 {checks['surface_columns']:,}개이며 높이는 유지했습니다. 상세 좌표·고도·면적·경계 마스크는 Editing/changes.json과 transition_mask.npy에 있습니다.

현재 로더 검사: {json.dumps(eng,ensure_ascii=False)}

## 자료와 부지

연결 설정은 로컬 여백 공간 채우기/여백공간_지역연결_설정자료.docx를 직접 읽었습니다. Library URL은 제공되지 않아 접근하지 않았습니다. 문서의 과거 명령은 참고 기록으로만 사용했습니다.

성채는 TN01 성벽 축간 184×107 면적을 명시적 기준으로 삼아 39,376블록²의 설원 부지 마스크를 확보했습니다. 이는 기존 시설 지반 전체의 실측 면적을 2배로 증명한 것은 아닙니다. 학원은 TwinMarsh04 기록의 4,171→20,858블록² 확대 지반을 재사용했습니다. 추가 건물은 미시공이며 부지 정보는 Editing/sites.json에 있습니다.

## 검수 구분

QA/current_data_check.json, current_engine.json, extent.json이 이번 작업 검사입니다. W01–W04 보고서는 과거 기록입니다. W04의 결과를 이번 검사 통과로 재기재하지 않았습니다. 기존 섬 배치와 수계는 재사용했으며 꽃 종류·지지, 섬 항로 전수 검사는 이번에 수행하지 않았습니다. 그래픽 클라이언트 보행·시야와 장시간 유체 틱도 미검증입니다.

Preview 지도는 실제 저장 블록과 바이옴에서 만든 북향 평면도입니다. 첨부 개념 이미지와 구분됩니다. 수정하지 않은 청크의 지도 데이터는 W04 판독 배열을 재사용했고 수정 청크는 W05 MCA에서 다시 판독했습니다.

## 재현

프로젝트 루트에서 Python 3.12로 Source/build5.py와 Source/finish5.py를 차례로 실행합니다. W01·W02 소스/편집 데이터, W04 실행본/판독 배열을 참조합니다. NumPy·SciPy·Pillow는 W01/Source/.deps에 있습니다. 로더 검사는 로컬 Minecraft 26.2와 JDK를 사용합니다. Editing/patches.npz는 실제 전역 X,Y,Z,블록 상태 ID 패치입니다. 상태 ID는 W01/Editing/palette.json을 참조합니다.
'''
    (OUT/'W05_제작_검수_보고서.md').write_text(notes,encoding='utf8')
    (OUT/'README_KO.md').write_text('BearTycoon_W05_Play_6000.zip을 풀고 level.dat가 있는 폴더를 Minecraft 26.2 saves에 넣으세요. 제작·검수 보고서에 남은 검수를 명시했습니다.',encoding='utf8')
    archive=OUT/'BearTycoon_W05_Play_6000.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as zp:
        for f in DST.rglob('*'):
            if f.is_file():zp.write(f,f.relative_to(DST.parent))
    with zipfile.ZipFile(archive) as zp:assert zp.testzip() is None
    (OUT/'SHA256SUMS.txt').write_text(digest(archive.read_bytes())+'  '+archive.name+'\n')
    print('FINISH_DONE',flush=True)
if __name__=='__main__':main()
