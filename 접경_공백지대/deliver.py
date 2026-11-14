from build import *
from pack8 import archive
def main():
 original=Image.open(folder/'실제_지역사이_공백.png').convert('RGB')
 im=Image.new('RGB',(1550,1710),atlas.BG);im.paste(original,(25,80));d=ImageDraw.Draw(im);atlas.label(d,(26,17),'두 지역 사이의 실제 공백   |   W1–W10',36,atlas.INK,True)
 for n,x,z in [('화산',1050,1050),('엘프',940,2870),('황혼',2770,1470),('툰드라',4180,825),('바람',5190,1810),('로비',3060,3090),('사막',5160,3520),('늪',1720,4490),('네 섬',3720,4740)]:atlas.stamp(d,25+x/4,80+z/4,n,21)
 atlas.scale(d,54,1530,125,500,17);atlas.label(d,(25,1600),'회색  지역 핵심부    ·    색면  접경 전체    ·    어두운 바탕  공용 필드와 바다    ·    북쪽 −Z',22,atlas.MUT);im.save(folder/'접경_배치.png')
 top=mmap(folder/'top4.npy');h=mmap(folder/'y4.npy');colors=np.array([atlas.color('minecraft:'+n) for n in names],float)
 for i,n in enumerate(names):
  if n=='pale_oak_leaves':colors[i]=[163,171,155]
  if n=='grass_block':colors[i]=[121,155,82]
 dz,dx=np.gradient(h.astype(float));rgb=colors[top]*np.clip(.94+.035*dx+.045*dz,.55,1.25)[:,:,None];Image.fromarray(np.uint8(rgb.clip(0,255))).save(folder/'최종_지표.png')
 a=js(folder/'저장본_실측.json');sp=js(folder/'공간_바이옴_실측.json');areas=np.bincount(mask.ravel());rows=js(folder/'allocation.json')
 report=['# 실제 지역 사이 공백의 접경 수정','',f'직전 Borders 월드의 사본에서 {sum(areas[1:]):,}블록²를 열 곳의 접경 범위로 식별했다. 이 가운데 {int((mmap(folder/"floor.npy")>0).sum()):,}열에 지표 재료를 지정했다. 총 면적과 비율 측정용 중심 면적은 서로 다르다.','', '본토는 기존 지역 점유 지도의 실제 외곽을 사용했다. 두 지역이 서로 마주 보고 가장 가까운 공백을 연결했고, 제3지역이 끼거나 외해로 돌아 나가는 곳은 제외했다. 바다에서는 현재 본토 해안선, 이동한 섬의 해안, 항로, 늪 하구를 사용했다. 해안은 4블록 격자 근사이며 본토 핵심부는 블록 단위로 다시 제외했다. 실제 적용 배열은 mask.npy, 중심부는 center.npy다.','', '중심은 양쪽 경계까지 거리의 상대 비율을 사용했다. 바다에서는 육상·수중 횡단면을 짝지었다. 목표는 중심에만 적용하고, 양 끝은 인접 지역 방향으로 변화한다. 길과 구조 표면을 분모에서 제외했다. 바람–사막은 W8이며 쌍둥이 산에 겹쳐 쓰지 않았다.','', '| 접경 | 전체 블록² | 중심 측정 열 | 식생·공간 목표 → 실측 (%) | 바닥 목표 → 실측 (%) |','|---|---:|---:|---|---|']
 def fmt(vals):return ' / '.join(f'{v:.2f}' for v in vals)
 for j,n in enumerate(['화산–엘프','황혼–툰드라','툰드라–바람','로비–엘프','로비–바람','로비–사막','엘프–늪','바람–사막','본토–군도','남부 해안–외해'],1):
  num=rows[2*j-2][2];ground=np.array([a[f'W{j}_{k}'] for k in range(3)]);trees=j in (1,2,7);vals=np.array([a[f'tree{j}_{k}'] for k in (1,2,3)] if trees else [sp.get(f'W{j}_{k}',0) for k in range(3)])
  rowsum=vals.sum() if trees else num;report.append(f'| W{j} {n} | {areas[j]:,} | {num:,} | {fmt(space[j-1])} → {fmt(100*vals/rowsum)} | {fmt(targets[j-1])} → {fmt(100*ground/num)} |')
 report+=['','W1·W2·W7은 중심부 수목 배치 기록과 저장된 뿌리 위치의 목재를 대조한 개체 수다. 나머지 공간 비율은 중심 마스크에서 실제 저장 바이옴을 수평 투영한 서식환경 분류다. 수관 투영 면적이나 수면 피복률을 뜻하지 않는다. 바이옴 한 셀이 4×4블록을 차지하여 경계에서 목표와 작은 차이가 있다. 분류 밖 셀도 전체 분모에 포함했다. 바닥은 각 실제 블록열의 기존 자연 지반 높이에서 납품본 블록을 재판독했다.','',f'140,625청크의 저장 위치를 확인하고 수정 청크와 중심부 청크를 재판독했다. 변경 청크 {a["changed_chunks"]:,}개. 목표 팔레트와 중심부 바닥의 불일치 {a.get("ground_difference",0)}열. 지정 수목 중심의 목재 누락 {a.get("missing_roots",0)}곳. 공식 Java 26.2 로더에서 월드 및 블록 상태, 경계, 높이와 충돌 표본을 검사했다. 이 판본의 게임 클라이언트 전 구간 보행, 보트 재주행, 장시간 유체 검사는 미실행이다.','', '재현 순서는 gaps.py, build.py, forest.py, edges.py, quarts.py, verify.py, mapqa.py, loader.py, deliver.py다. 같은 프로젝트 폴더 구조의 Borders 원본과 이전 편집 라이브러리를 사용한다. 압축을 풀어 BearTycoon_W05_Passages 폴더를 saves에 넣는다.']
 (folder/'접경_검수.md').write_text('\n'.join(report),encoding='utf8')
 meta=parse(gzip.decompress((dest/'level.dat').read_bytes()));meta['Data'][1]['LevelName']=(8,'BearTycoon W05 | Regional Passages');(dest/'level.dat').write_bytes(gzip.compress(serialize(meta),mtime=0))
 print(archive(dest,folder/'BearTycoon_W05_Passages.zip',[p for p in dest.rglob('*') if p.is_file()],dest.name))
 print(archive(folder,folder/'접경_편집자료.zip',[p for p in folder.iterdir() if p.is_file() and p.suffix not in ('.zip','.part')],folder.name))
if __name__=='__main__':main()


