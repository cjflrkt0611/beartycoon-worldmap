"""16-0 사막 마을 길 연하게(깎은 붉은 사암 → 별 안 재질). python -I -X utf8 apply_사막길연하게.py 보기|쓰기
바꿀 칸 = m7_사막연하게.py가 지금 정본에서 판독한 이 작업의 사막 길 칸(1차+보정) 중 지금도 붉은 사암·매끄러운 사암 계열인 칸.
칸마다 전 블록을 적어 두고, 쓰기 때 다르면 건너뜀. 설치 건물 상자 안 칸 0(오아시스 호수 48 상자 안은 이 작업이 모래 위에 낸 길 칸만)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_마을길_lib as A
STAR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '연하게.json'), encoding='utf8'))['별']
OK48 = ('minecraft:cut_red_sandstone', 'minecraft:red_sandstone', 'minecraft:smooth_sandstone', 'minecraft:cut_red_sandstone_slab', 'minecraft:red_sandstone_slab', 'minecraft:smooth_sandstone_slab')
A.main('사막연하게', npz=f'연하게칸_{STAR}.npz', tag='16-0_사막길연하게', lockcheck=True, ok48=OK48)
