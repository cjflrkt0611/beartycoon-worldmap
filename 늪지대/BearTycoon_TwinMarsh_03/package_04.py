from world_edit import *
from PIL import ImageDraw,ImageFont
import zipfile,hashlib
out=ROOT/'exports';world=out/'BearTycoon_TwinMarsh_04'
r=json.loads((ROOT/'changes_04.json').read_text());v=json.loads((out/'validation_04.json').read_text())
r['water_after']=v['mud_beds_checked']
(out/'changes_04.json').write_text(json.dumps(r,indent=2))
text='''BearTycoon — Twin Peaks & Marsh 04

공유 대화의 마지막 수정 요청을 이어 만든 별도 월드입니다.
03의 level.dat / data / region 원본은 변경하지 않았습니다.

설치
ZIP을 풀고 level.dat가 바로 들어 있는 BearTycoon_TwinMarsh_04 폴더를
사용 중인 Minecraft Java Edition의 saves 폴더에 넣으세요.
월드 목록 이름: BearTycoon - Twin Peaks & Marsh 04
원본과 같은 게임 버전에서 여세요. 원본 메타데이터와 청크 버전은 유지했습니다.
시작점은 기존 벚꽃 연못 옆 644, 138, 278입니다.
학원 터: /tp @s 512 83 824

적용 내용
- 학원 평탄 부지 4,171 → 20,858블록², 약 5배. 가장자리는 비대칭 사면.
- 학원 터 동쪽 석교 1개, 폭 7블록의 보행 데크와 측면 난간, 동쪽 길 연결.
- 늪 수면 약 10% 축소. 기존 1~2블록 수심을 유지하며 물가 일부를 육지화.
- 남쪽 늪 수역(z≥350)의 모든 물기둥 아래 첫 바닥을 진흙으로 통일.
- 인공 연잎 조형물의 초록/연두 테라코타 7,164블록 제거.
  자연 연잎(lily_pad)은 유지했습니다.
- 늪 구역(z≥352)의 바이옴 셀을 minecraft:swamp로 지정.
- 속 빈 통나무 7개, 오두막 2채, 무너진 석재 폐허 5곳 배치.
- 북쪽으로 256블록 지형을 연장해 쌍둥이산 뒤쪽을 저지대까지 연결.
- 쌍둥이산 양쪽 외벽에 넓은 턱과 굽이치는 보행 구간 추가.

검수 범위
저장된 6,144개 청크를 압축 해제하고 블록 배열을 제작 데이터와 전수 대조했습니다.
늪 바이옴 셀, 수중 진흙 바닥, 인공 연잎 제거, 오두막 문과 통나무 중심 공간을 검사했습니다.
게임 클라이언트 로딩/실제 보행 검수는 하지 않았습니다.
미리보기는 실제 블록 데이터를 단순 색상으로 렌더링한 것이며 게임 스크린샷이 아닙니다.
validation_04.json에 검사 수치, changes_04.json에 오브젝트 좌표를 기록했습니다.

주요 좌표
'''
labels={'hut':'오두막','hollow_log':'속 빈 통나무','ruin':'석재 폐허'}
for obj in r['objects']:
 x,y,z=obj['pos'];text+=f"{labels[obj['type']]}: /tp @s {x} {y+3} {z}\n"
text+='\n산 동선 시작점: /tp @s 305 70 348 또는 /tp @s 730 77 345\n'
text+='두 산 동선은 2블록 머리 공간과 최대 1블록 상승 조건의 격자 경로 탐색을 통과했습니다.\n'
(out/'04_설치와_변경사항.txt').write_text(text,encoding='utf-8-sig')
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',21)
board=Image.new('RGB',(1280,1010),(233,237,228));d=ImageDraw.Draw(board)
d.text((24,15),'BearTycoon 04 · 실제 블록 데이터 미리보기',font=font,fill=(32,49,37))
im=Image.open(out/'04_검수지도.png');im.thumbnail((600,920));board.paste(im,(16,65))
for file,y,title in [('04_오두막.png',65,'오두막 2채'),('04_통나무.png',382,'속 빈 통나무 7개'),('04_석교.png',695,'동쪽 석교 1개')]:
 im=Image.open(out/file);im.thumbnail((625,290));board.paste(im,(635,y));d.text((640,y+285),title,font=font,fill=(39,54,41))
board.save(out/'04_미리보기.png')
zip_path=out/'BearTycoon_TwinMarsh_04.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in world.rglob('*'):
  if p.is_file():z.write(p,p.relative_to(out))
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
digest=hashlib.sha256(zip_path.read_bytes()).hexdigest()
(out/'SHA256.txt').write_text(f'{digest}  {zip_path.name}\n')
print('ZIP verified',zip_path.stat().st_size,digest)
