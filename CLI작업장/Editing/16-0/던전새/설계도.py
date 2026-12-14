"""16-0 던전 새 개념(얽힌 지하 맵) 대략 설계도 일곱 장. 세계 쓰기 없음.
python -I -X utf8 설계도.py → CLI작업장/Preview/16-0/던전새_N.png
방 좌표는 층마다 10x10 칸(한 칸 ≈ 9블록, 맵 ≈ 90x90). 대략안이라 실제 칸은 승인 뒤 땅에 맞춰 정한다."""
import json
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; OUT = HERE.parents[2]/'Preview'/'16-0'

# 방 종류 색
RC = {'in': ('#ffffff', '입구'), 'hub': ('#f6d55c', '거점(여러 길이 모임)'), 'room': ('#d9d9d9', '방·굴'), 'puzzle': ('#9fd3f0', '퍼즐'),
      'key': ('#f4a259', '열쇠·도구'), 'loot': ('#c9a66b', '곁가지 보물'), 'final': ('#ffcf33', '최종 목적지(증표)'), 'altar': ('#b48ee0', '일곱 증표 제단'), 'shaft': ('#7fc8b8', '가운데 큰 구멍(층을 내려다봄)')}
# 길 종류: (색, 선, 화살표, 뜻)
EC = {'w': ('#555555', '-', False, '오가는 길'), 'sc': ('#1b9e3a', '--', True, '지름길(한쪽에서 처음 열면 그 뒤 늘 열림)'),
      'drop': ('#2c6fd1', '-', True, '떨어지는 길(한쪽으로만)'), 'up': ('#8a4fd0', '-', False, '사다리·계단(층 사이, 오감)'),
      'lock': ('#d1342c', ':', False, '잠김(다른 곳의 열쇠·퍼즐이 있어야)'), 'cart': ('#e0841a', '-.', True, '수레 선로'), 'secret': ('#8b5a2b', ':', True, '숨은 길')}

D = {}
D[1] = dict(name='1호 지하 왕묘', place='가운데 들 동쪽(지금 자리, 봉분 입구는 다시 짓고 좌우 대칭으로)', depth='Y64 입구 → 1층 Y52 · 2층 Y40 · 3층 Y26',
  idea='가운데 "왕의 우물"이 세 층을 꿰뚫어, 어느 층에서나 아래·위가 보인다. 처음엔 우물 밑으로 못 내려가고 납골당을 돌아 내려가야 한다.',
  R={'in': (1, 0, 5, '입구 계단', 'in'), 'h1': (1, 3, 5, '대회랑', 'hub'), 'gk': (1, 3, 2, '묘지기 방', 'room'), 'ch': (1, 3, 8, '무너진 예배실', 'room'),
     'sh': (1, 6, 5, '왕의 우물 위 다리', 'shaft'), 'sl': (1, 8.5, 2, '봉인된 보물방', 'loot'), 'bt': (1, 8.5, 7.5, '종지기 탑', 'puzzle'),
     'pr': (2, 3, 8.5, '사제 숙소', 'key'), 'cf': (2, 1, 6, '관 창고', 'room'), 'os': (2, 2.5, 2, '납골당', 'room'), 'ring': (2, 6, 5, '우물 둘레 회랑', 'hub'),
     'fl': (2, 8.5, 8, '물에 잠긴 묘', 'puzzle'), 'nb': (2, 8.5, 2, '순장 행렬 방', 'puzzle'),
     'kw': (3, 6, 7, '왕의 길(우물 바닥)', 'room'), 'sp': (3, 3, 3.5, '순장 회랑', 'puzzle'), 'fin': (3, 6, 1.8, '왕의 묘실 · 증표', 'final'), 'al': (3, 6, 9.2, '일곱 증표 제단', 'altar')},
  E=[('in', 'h1', 'w'), ('h1', 'gk', 'w'), ('h1', 'ch', 'w'), ('h1', 'sh', 'w'), ('sh', 'bt', 'w'), ('sh', 'sl', 'lock', '묘지기 열쇠'),
     ('ch', 'pr', 'drop', '바닥이 꺼짐'), ('pr', 'cf', 'w'), ('cf', 'os', 'w'), ('os', 'gk', 'sc', '사다리 위 다락문(밑에서 엶)'), ('os', 'ring', 'w'),
     ('ring', 'fl', 'w'), ('ring', 'nb', 'w'), ('bt', 'ring', 'drop', '종을 치면 우물 덧문이 열림'), ('ring', 'kw', 'lock', '물에 잠긴 묘의 수문으로 우물 바닥 물을 뺌'),
     ('nb', 'sp', 'up', '돌계단'), ('kw', 'sp', 'w'), ('sp', 'fin', 'lock', '순장 행렬 순서'), ('kw', 'al', 'w'), ('fin', 'h1', 'sc', '사슬 승강기(묘실에서만 켬)')],
  loops=['대회랑 → 예배실(떨어짐) → 사제 숙소 → 관 창고 → 납골당 → (다락문) → 묘지기 방 → 대회랑', '우물 둘레 → 순장 행렬 → 순장 회랑 → 왕의 길 → 우물 둘레(우물 바닥 사다리)', '종지기 탑에서 바로 우물 둘레로 뛰어드는 두 번째 들어가는 길'])
D[2] = dict(name='2호 기계 무덤', place='사막 서남쪽(지금 자리, 사암 탑문 좌우 대칭으로 다시)', depth='Y71 입구 → 1층 Y66 · 2층 Y58 · 3층 Y50',
  idea='가운데 "톱니 홀"의 회전 다리가 남북/동서 두 방향으로 돈다. 다리 방향에 따라 닿는 방이 바뀌어, 같은 홀이 두 번 다른 길이 된다.',
  R={'in': (1, 5, 9.3, '사암 탑문', 'in'), 'sd': (1, 5, 7.2, '모래 들머리', 'room'), 'ws': (1, 2, 6, '서쪽 풍로실', 'room'), 'es': (1, 8, 6, '동쪽 저울방', 'puzzle'),
     'top': (1, 5, 3.5, '톱니 홀 윗난간', 'shaft'), 'vent': (1, 2, 2, '바람 구멍', 'loot'),
     'gh': (2, 5, 5, '톱니 홀 · 회전 다리', 'hub'), 'nw': (2, 2, 2, '부품 창고', 'loot'), 'ne': (2, 8, 2, '피스톤 복도', 'puzzle'), 'sw': (2, 2, 8, '모래시계 방', 'puzzle'), 'se': (2, 8, 8, '도르래 방', 'room'),
     'eng': (3, 5, 5, '큰 기관', 'room'), 'pit': (3, 2, 7.5, '모래 늪 바닥', 'room'), 'key': (3, 8, 7.5, '관리인 방', 'key'), 'fin': (3, 5, 1.5, '기계왕의 관 · 증표', 'final')},
  E=[('in', 'sd', 'w'), ('sd', 'ws', 'w'), ('sd', 'es', 'w'), ('sd', 'top', 'w'), ('ws', 'vent', 'w'), ('top', 'gh', 'up', '난간 사다리'),
     ('gh', 'nw', 'w', '다리 남북'), ('gh', 'sw', 'w', '다리 남북'), ('gh', 'ne', 'w', '다리 동서'), ('gh', 'se', 'w', '다리 동서'),
     ('es', 'se', 'drop', '저울을 맞추면 바닥이 내려감'), ('vent', 'nw', 'secret', '바람 구멍으로 미끄러짐'), ('sw', 'pit', 'drop', '모래가 흘러 떨어짐'),
     ('pit', 'eng', 'w'), ('eng', 'key', 'w'), ('key', 'se', 'sc', '도르래 승강기(밑에서 켬)'), ('ne', 'fin', 'lock', '관리인 열쇠 + 피스톤 복도'), ('fin', 'in', 'sc', '모래 승강기로 입구까지')],
  loops=['들머리 → 저울방(내려감) → 도르래 방 → 톱니 홀 → 윗난간 → 들머리', '톱니 홀 → 모래시계 방 → 모래 늪(떨어짐) → 큰 기관 → 관리인 방 → 도르래 승강기 → 톱니 홀', '다리를 동서로 돌려야 피스톤 복도·최종 방'])
D[3] = dict(name='3호 얼음 굴(자리 옮김)', place='툰드라 새 자리(후보 그림 참고)', depth='입구 → 1층 Y85 · 2층 Y72 · 3층 Y58(땅 높이에 맞춰 조정)',
  idea='얼어붙은 큰 폭포가 가운데 서 있다. 얼음 미끄럼은 한쪽으로만 내려가고, 올라오는 길은 고드름 사다리·승강 바구니뿐이라 내려갈수록 돌아갈 길을 찾아야 한다.',
  R={'in': (1, 1, 8.5, '얼음 틈 입구', 'in'), 'camp': (1, 3, 7, '모닥불 쉼터', 'hub'), 'cr': (1, 6.5, 8.5, '얼음 칼날 굴', 'room'), 'ov': (1, 5, 4, '폭포 위 전망대', 'shaft'),
     'n1': (1, 1.5, 2, '눈보라 복도', 'puzzle'), 'loot': (1, 8.5, 2.5, '얼어붙은 짐 썰매', 'loot'),
     'fall': (2, 5, 5, '얼어붙은 폭포 둘레', 'hub'), 'sl': (2, 2, 6.5, '미끄럼 갈림길', 'puzzle'), 'bow': (2, 8.5, 6.5, '과녁 굴', 'puzzle'), 'den': (2, 2, 2, '곰 굴', 'room'), 'boot': (2, 7.5, 2, '썰매꾼 방', 'key'),
     'lake': (3, 5, 6.5, '얼어붙은 호수', 'room'), 'pow': (3, 3, 3, '가루눈 다리', 'puzzle'), 'fin': (3, 7, 1.8, '얼음 왕관 방 · 증표', 'final'), 'un': (3, 1.5, 8.5, '호수 밑 굴', 'room')},
  E=[('in', 'camp', 'w'), ('camp', 'cr', 'w'), ('camp', 'ov', 'w'), ('camp', 'n1', 'w'), ('ov', 'loot', 'lock', '과녁 셋을 맞히면 얼음 벽이 깨짐'),
     ('cr', 'sl', 'drop', '얼음 미끄럼'), ('n1', 'den', 'drop', '눈 구덩이'), ('ov', 'fall', 'up', '고드름 사다리'), ('fall', 'sl', 'w'), ('fall', 'bow', 'w'), ('fall', 'den', 'w'), ('fall', 'boot', 'w'),
     ('bow', 'loot', 'up', '과녁 굴 위 틈'), ('sl', 'lake', 'drop', '긴 미끄럼(맞는 갈래)'), ('boot', 'lake', 'drop', '얇은 얼음이 깨짐'),
     ('lake', 'un', 'w'), ('un', 'camp', 'sc', '승강 바구니(밑에서 엶)'), ('lake', 'pow', 'w'), ('pow', 'fin', 'lock', '눈길 장화를 신어야'), ('fin', 'ov', 'sc', '폭포 뒤 계단(묘실 쪽에서 엶)')],
  loops=['쉼터 → 칼날 굴 → 미끄럼(내려감) → 폭포 둘레 → 고드름 사다리 → 전망대 → 쉼터', '호수 → 호수 밑 굴 → 승강 바구니 → 쉼터(한 번 열면 바로 호수까지)', '썰매꾼 방에서 장화를 얻고 얇은 얼음으로 떨어지는 두 번째 내려가는 길'])
D[4] = dict(name='4호 잠긴 기계 저장고', place='늪(지금 자리, 장대 입구는 이미 대칭 0.996)', depth='Y82 입구 → 1층 Y78 · 2층 Y68 · 3층 Y56',
  idea='조종실의 레버가 물 높이를 셋(높음·보통·빠짐)으로 바꾼다. 물이 높으면 헤엄쳐 높은 다락에, 빠지면 바닥 저장고에 닿는다. 같은 방이 물 높이마다 다른 길이 된다.',
  R={'in': (1, 5, 9.3, '장대 입구', 'in'), 'dock': (1, 5, 7, '떠 있는 부두', 'hub'), 'tower': (1, 8.5, 5, '수위 조종실', 'puzzle'), 'loft': (1, 1.5, 3.5, '다락 창고', 'loot'), 'weed': (1, 2, 8, '흘림잎 늪', 'puzzle'),
     'hall': (2, 5, 5, '잠긴 기계 홀', 'hub'), 'pipe': (2, 8.5, 7.5, '관 판 방', 'puzzle'), 'store': (2, 1.5, 6.5, '잠긴 저장칸', 'room'), 'frog': (2, 2.5, 2, '개구리불 방', 'puzzle'), 'vent': (2, 7.5, 2, '물기둥 방', 'room'),
     'deep': (3, 5, 5, '바닥 저장고', 'room'), 'vault': (3, 8, 2, '기계 심장 · 증표', 'final'), 'mud': (3, 1.5, 8, '진흙 굴', 'room'), 'key': (3, 2, 3, '수문지기 방', 'key')},
  E=[('in', 'dock', 'w'), ('dock', 'tower', 'w'), ('dock', 'weed', 'w'), ('weed', 'loft', 'lock', '물 높음: 헤엄쳐 오름'), ('dock', 'hall', 'up', '물 보통: 사다리'),
     ('hall', 'pipe', 'w'), ('hall', 'store', 'w'), ('hall', 'frog', 'w'), ('hall', 'vent', 'w'), ('pipe', 'deep', 'lock', '물 빠짐: 관 판을 이으면 내려감'),
     ('store', 'mud', 'up', '물 빠짐에만 드러나는 계단'), ('mud', 'key', 'w'), ('key', 'deep', 'w'), ('vent', 'vault', 'lock', '수문지기 열쇠'), ('vault', 'dock', 'sc', '물기둥 타고 부두로'),
     ('frog', 'tower', 'sc', '조종실 뒷문(개구리불 방에서 엶)'), ('deep', 'hall', 'up', '바닥 사다리')],
  loops=['부두 → 기계 홀 → 개구리불 방 → (뒷문) → 조종실 → 부두', '기계 홀 → 저장칸 → 진흙 굴 → 수문지기 → 바닥 저장고 → 기계 홀', '물 높이를 바꾸러 조종실로 몇 번 돌아오게 됨(뒷문을 열면 가까워짐)'])
D[5] = dict(name='5호 별똥 샘 밑 굴', place='황혼의 숲(지금 자리, 별똥 바위 입구는 일부러 울퉁불퉁)', depth='Y86 입구 → 1층 Y78 · 2층 Y66 · 3층 Y52',
  idea='별똥이 떨어져 생긴 큰 구덩이가 가운데 있고, 둘레 선반이 세 높이로 감긴다. 구덩이 건너편이 늘 보이지만 가는 길은 한 바퀴 돌아야 한다.',
  R={'in': (1, 5, 0.8, '별똥 바위 입구', 'in'), 'echo': (1, 5, 2.8, '메아리 홀', 'puzzle'), 'w1': (1, 1.5, 4, '수정 틈', 'room'), 'e1': (1, 8.5, 4, '전구 방', 'puzzle'), 'rim': (1, 5, 6.5, '구덩이 윗테', 'shaft'),
     'ledW': (2, 1.5, 5, '서쪽 선반', 'room'), 'ledE': (2, 8.5, 5, '동쪽 선반', 'room'), 'lib': (2, 8.5, 8.5, '별 서고', 'puzzle'), 'song': (2, 1.5, 8.5, '가락 방', 'puzzle'), 'bridge': (2, 5, 5, '자수정 다리', 'hub'),
     'core': (3, 5, 5, '별똥 심장', 'hub'), 'fin': (3, 5, 8.5, '별똥 묘실 · 증표', 'final'), 'geo': (3, 2, 2, '수정 정원', 'loot'), 'cave': (3, 8, 2, '메아리 밑굴', 'room')},
  E=[('in', 'echo', 'w'), ('echo', 'w1', 'w'), ('echo', 'e1', 'w'), ('echo', 'rim', 'lock', '소리 없이 건너야'), ('w1', 'ledW', 'drop', '수정 틈으로 미끄러짐'), ('e1', 'ledE', 'up', '사다리'),
     ('rim', 'bridge', 'up', '밧줄 사다리'), ('bridge', 'ledW', 'w'), ('bridge', 'ledE', 'w'), ('ledE', 'lib', 'w'), ('ledW', 'song', 'w'),
     ('bridge', 'core', 'drop', '다리 가운데 구멍'), ('core', 'geo', 'w'), ('core', 'cave', 'w'), ('cave', 'e1', 'sc', '굴뚝 사다리(밑에서 엶)'),
     ('core', 'fin', 'lock', '별자리(서고)와 가락 두 봉인'), ('fin', 'rim', 'sc', '별빛 승강(묘실에서 켬)'), ('geo', 'w1', 'secret', '수정 틈 숨은 길')],
  loops=['메아리 홀 → 수정 틈 → 서쪽 선반 → 자수정 다리 → 동쪽 선반 → 전구 방 → 메아리 홀', '별똥 심장 → 메아리 밑굴 → (굴뚝) → 전구 방 → 선반 → 다리 → 심장', '서고와 가락 방은 구덩이 반대편, 둘 다 풀어야 묘실'])
D[6] = dict(name='6호 뿌리 서고', place='엘프 마을 남쪽(지금 자리)', depth='Y74 입구 → 1층 Y70 · 2층 Y60 · 3층 Y50',
  idea='큰 나무뿌리 기둥이 가운데로 내려오고, 서가가 벽이 되어 미로를 만든다. 움직이는 책장이 숨은 문이라, 한 번 찾으면 먼 방이 이웃 방이 된다.',
  R={'in': (1, 5, 9.3, '뿌리 문', 'in'), 'lob': (1, 5, 7.2, '열람 마당', 'hub'), 'catW': (1, 2, 6, '서쪽 목록실', 'room'), 'catE': (1, 8, 6, '동쪽 목록실', 'puzzle'), 'bal': (1, 5, 3, '위층 발코니', 'shaft'),
     'atr': (2, 5, 5, '뿌리 기둥 둘레', 'hub'), 'sh1': (2, 2, 2.5, '서가 미로(서)', 'puzzle'), 'sh2': (2, 8, 2.5, '서가 미로(동)', 'puzzle'), 'ink': (2, 2, 8, '잉크 공방', 'key'), 'map': (2, 8, 8, '지도실', 'loot'),
     'root': (3, 5, 5.5, '뿌리 밑 물웅덩이', 'room'), 'seal': (3, 2.5, 2, '봉인 서고', 'puzzle'), 'fin': (3, 7.5, 2, '첫 책의 방 · 증표', 'final'), 'w3': (3, 2, 8, '뿌리 굴', 'room')},
  E=[('in', 'lob', 'w'), ('lob', 'catW', 'w'), ('lob', 'catE', 'w'), ('catE', 'bal', 'w'), ('lob', 'atr', 'up', '뿌리 계단'), ('catW', 'ink', 'drop', '책장 뒤 미끄럼'),
     ('ink', 'atr', 'w'), ('atr', 'sh1', 'w'), ('atr', 'sh2', 'w'), ('atr', 'map', 'lock', '잉크 열쇠'), ('sh1', 'seal', 'up', '책장 문 뒤 계단'), ('sh2', 'bal', 'sc', '움직이는 책장(안에서 엶)'),
     ('atr', 'root', 'drop', '뿌리 틈'), ('root', 'w3', 'w'), ('w3', 'ink', 'sc', '뿌리 사다리(밑에서 엶)'), ('seal', 'fin', 'lock', '서가 미로 둘에서 찾은 책 셋 꽂기'), ('root', 'fin', 'w', '물이 빠진 뒤'), ('fin', 'lob', 'sc', '뿌리 승강(묘실에서 켬)')],
  loops=['열람 마당 → 서쪽 목록실 → (미끄럼) → 잉크 공방 → 뿌리 기둥 → 뿌리 계단 → 열람 마당', '뿌리 기둥 → 서가 미로(동) → (움직이는 책장) → 발코니 → 동쪽 목록실 → 열람 마당', '뿌리 밑 → 뿌리 굴 → (사다리) → 잉크 공방 → 뿌리 기둥'])
D[7] = dict(name='7호 밀수굴', place='버려진 섬(지금 자리, 돌 테 입구 대칭 0.92 → 맞춤)', depth='Y82 입구 → 1층 Y64 · 2층 Y55 · 3층 Y43',
  idea='수레 선로가 굴 곳곳을 잇는다. 레버마다 수레가 다른 곳에 닿아 선로가 지름길 지도가 된다. 바다 동굴 부두로 물길도 이어진다.',
  R={'in': (1, 0.8, 5, '돌 테 입구', 'in'), 'ent': (1, 3, 5, '들머리', 'hub'), 'yard': (1, 3, 2, '선로 마당', 'puzzle'), 'bar': (1, 6, 6.5, '밀수꾼 주점', 'room'), 'look': (1, 8.5, 2, '바다 망루 굴', 'loot'), 'stash': (1, 8.5, 8.5, '숨은 창고', 'room'),
     'tun': (2, 4.5, 5, '갈래 굴', 'hub'), 'store': (2, 8, 4.5, '화물 창고', 'puzzle'), 'key': (2, 2, 8.5, '열쇠 방', 'key'), 'jump': (2, 1.5, 2, '낙하 방', 'puzzle'), 'dock': (2, 8, 8.5, '바다 동굴 부두', 'room'),
     'pool': (3, 2.5, 4, '물웅덩이', 'room'), 'ante': (3, 5, 6, '금고 앞방', 'puzzle'), 'fin': (3, 5, 9.2, '밀수꾼 금고 · 증표', 'final'), 'wreck': (3, 8.5, 4, '가라앉은 배', 'loot')},
  E=[('in', 'ent', 'w'), ('ent', 'yard', 'w'), ('ent', 'bar', 'w'), ('yard', 'store', 'cart', '레버 셋을 맞추면 창고 종점'), ('yard', 'look', 'cart', '다른 레버: 망루 종점'),
     ('bar', 'stash', 'lock', '장부 암호'), ('bar', 'tun', 'up', '지하실 계단'), ('tun', 'store', 'w'), ('tun', 'key', 'w'), ('tun', 'jump', 'w'), ('jump', 'pool', 'drop', '박자 맞춰 낙하'),
     ('pool', 'ante', 'w'), ('ante', 'fin', 'lock', '금고 열쇠 + 밀수꾼 인장'), ('store', 'dock', 'w'), ('dock', 'wreck', 'drop', '잠수'), ('wreck', 'ante', 'w'),
     ('stash', 'dock', 'sc', '밧줄 승강(밑에서 엶)'), ('fin', 'ent', 'sc', '돌음 계단 다락문'), ('key', 'bar', 'sc', '주점 술통 뒤 문(안에서 엶)')],
  loops=['들머리 → 선로(수레) → 화물 창고 → 갈래 굴 → 열쇠 방 → (술통 문) → 주점 → 들머리', '창고 → 부두 → 가라앉은 배(잠수) → 금고 앞방 → 물웅덩이 → 낙하 방 → 갈래 굴', '숨은 창고와 부두가 밧줄로 이어져 아래에서 위로 바로 나옴'])

LEV = {1: '1층', 2: '2층', 3: '3층'}
FN = lambda n, b=False: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf' if b else 'C:/Windows/Fonts/malgun.ttf', n)
U = 62; PW = int(12.2*U); TOP = 150; GAP = 24; LEFT = 20
def P(i, x, y): return (LEFT+i*(PW+GAP)+(x+1.1)*U, TOP+40+(y+0.4)*U)
def dash(dr, a, b, col, w, pat):
    if pat == '-': dr.line([a, b], fill=col, width=w); return
    L = math.dist(a, b); on, off = {'--': (18, 10), ':': (5, 8), '-.': (16, 6)}[pat]; t = 0
    while t < L:
        e = min(t+on, L); dr.line([(a[0]+(b[0]-a[0])*t/L, a[1]+(b[1]-a[1])*t/L), (a[0]+(b[0]-a[0])*e/L, a[1]+(b[1]-a[1])*e/L)], fill=col, width=w); t = e+off
        if pat == '-.' and t < L: q = t+2; dr.ellipse([a[0]+(b[0]-a[0])*q/L-3, a[1]+(b[1]-a[1])*q/L-3, a[0]+(b[0]-a[0])*q/L+3, a[1]+(b[1]-a[1])*q/L+3], fill=col); t += 8
def clip(c, o, w, h):  # 상자 c 의 테두리에서 o 쪽으로 나가는 점
    dx, dy = o[0]-c[0], o[1]-c[1]
    if dx == dy == 0: return c
    s = min(w/2/abs(dx) if dx else 9e9, h/2/abs(dy) if dy else 9e9); return (c[0]+dx*s*1.08, c[1]+dy*s*1.08)
def wrap(t, f, mw, dr):
    if dr.textlength(t, font=f) <= mw: return [t]
    ws = t.split(' '); 
    if len(ws) == 1: m = len(t)//2; return [t[:m], t[m:]]
    best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); v = max(dr.textlength(a, font=f), dr.textlength(b, font=f))
        if best is None or v < best[0]: best = (v, [a, b])
    return best[1]
def draw(no, d):
    W = LEFT*2+3*PW+2*GAP; H = 1500; im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    dr.text((LEFT, 12), d['name'], font=FN(38, True), fill='black'); dr.text((LEFT, 64), f"자리: {d['place']}    깊이: {d['depth']}", font=FN(20), fill='#222')
    dr.text((LEFT, 98), '생각: '+d['idea'], font=FN(19), fill='#333')
    bg = ['#f4f1ea', '#ebe6dc', '#e0d9cc']
    for i in range(3):
        x0 = LEFT+i*(PW+GAP); dr.rounded_rectangle([x0, TOP+36, x0+PW, TOP+36+int(10.6*U)], 12, fill=bg[i], outline='#bbb'); dr.text((x0+10, TOP+2), f'{LEV[i+1]}  (위 = 북쪽)', font=FN(24, True), fill='black')
    R = d['R']; badges = {}; letters = iter('가나다라마바사아자차카타파하'); notes = []; bw, bh = 2.0*U, 0.95*U; labels = []
    for e in d['E']:
        a, b, k = e[:3]; nt = e[3] if len(e) > 3 else ''; la, xa, ya = R[a][:3]; lb, xb, yb = R[b][:3]; col, pat, arr, _ = EC[k]
        if la == lb:
            ca, cb = P(la-1, xa, ya), P(lb-1, xb, yb); p, q = clip(ca, cb, bw, bh), clip(cb, ca, bw, bh); wd = 5 if k != 'w' else 4
            dash(dr, p, q, col, wd, pat)
            if arr:
                ang = math.atan2(q[1]-p[1], q[0]-p[0]); s = 20; dr.polygon([q, (q[0]-s*math.cos(ang-0.45), q[1]-s*math.sin(ang-0.45)), (q[0]-s*math.cos(ang+0.45), q[1]-s*math.sin(ang+0.45))], fill=col)
            if nt: labels.append(((p[0]+q[0])/2, (p[1]+q[1])/2, nt, col))
        else:
            L = next(letters)
            for lv, x, y in ((la, xa, ya), (lb, xb, yb)): badges.setdefault((lv, x, y), []).append((L, col))
            notes.append((L, col, f"{R[a][3]}({LEV[la]}) {'→' if arr or k == 'lock' else '↔'} {R[b][3]}({LEV[lb]}) : {EC[k][3].split('(')[0]}{(' — '+nt) if nt else ''}"))
    for key, (lv, x, y, lab, t) in R.items():
        c = P(lv-1, x, y); fc = RC[t][0]; strong = t in ('final', 'in')
        dr.rounded_rectangle([c[0]-bw/2, c[1]-bh/2, c[0]+bw/2, c[1]+bh/2], 14, fill=fc, outline='#111' if strong else '#666', width=5 if strong else 2)
        f = FN(17, t in ('final', 'hub', 'in')); ls = wrap(('★ ' if t == 'final' else '')+lab, f, bw-12, dr); hh = 22*len(ls)
        for j, s in enumerate(ls): dr.text((c[0], c[1]-hh/2+11+j*22), s, font=f, fill='black', anchor='mm')
        for j, (L, col) in enumerate(badges.get((lv, x, y), [])):
            bx, by = c[0]+bw/2-6+j*30, c[1]-bh/2-4; dr.ellipse([bx-14, by-14, bx+14, by+14], fill=col, outline='white', width=2); dr.text((bx, by), L, font=FN(16, True), fill='white', anchor='mm')
    for x, y, nt, col in labels:
        f = FN(15); tw = dr.textlength(nt, font=f); dr.rounded_rectangle([x-tw/2-5, y-12, x+tw/2+5, y+12], 6, fill='white', outline=col, width=1); dr.text((x, y), nt, font=f, fill=col, anchor='mm')
    y0 = TOP+36+int(10.6*U)+22; dr.text((LEFT, y0), '층 사이 길 (같은 글자 동그라미끼리 이어짐)', font=FN(21, True), fill='black')
    for j, (L, col, s) in enumerate(notes):
        cx, cy = LEFT+10, y0+40+j*30; dr.ellipse([cx, cy, cx+24, cy+24], fill=col); dr.text((cx+12, cy+12), L, font=FN(14, True), fill='white', anchor='mm'); dr.text((cx+34, cy+1), s, font=FN(17), fill='black')
    x1 = LEFT+int(1.55*PW); dr.text((x1, y0), '얽힌 고리 (되돌아오는 길)', font=FN(21, True), fill='black')
    for j, s in enumerate(d['loops']):
        f = FN(17); ls = wrap(f'{j+1}. {s}', f, W-x1-30, dr)
        for m, t in enumerate(ls): dr.text((x1, y0+40+j*56+m*24), t, font=f, fill='black')
    ly = y0+40+3*56+16; dr.text((x1, ly), '길', font=FN(18, True), fill='black')
    for j, (k, (c, pat, arr, t)) in enumerate(EC.items()):
        lx, yy = x1+(j % 2)*560, ly+34+(j//2)*30; dash(dr, (lx, yy+11), (lx+50, yy+11), c, 5, pat); dr.text((lx+60, yy), t, font=FN(16), fill='black')
    ly2 = ly+34+4*30+10; dr.text((x1, ly2), '방', font=FN(18, True), fill='black')
    for j, (k, (c, t)) in enumerate(RC.items()):
        lx, yy = x1+(j % 3)*380, ly2+34+(j//3)*30; dr.rounded_rectangle([lx, yy, lx+40, yy+22], 5, fill=c, outline='#555'); dr.text((lx+48, yy-1), t, font=FN(16), fill='black')
    p = OUT/f'던전새_{no}.png'; im.save(p); return p

if __name__ == '__main__':
    for no, d in D.items(): print(draw(no, d))
    json.dump(D, open(HERE/'설계도.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
