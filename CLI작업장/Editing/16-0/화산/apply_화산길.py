"""16-0 화산 길 쓰기 (사용자 12·13번). 설계: 길설계_<안>.npz/json (c1_길설계.py 노선 → c2_길칸.py 칸).
노선: 마을 → (남쪽 비탈 굽이) → 중턱 성문 앞(신전) 큰길 4칸, 가지 3칸: 정상, 온천3, 온천2, 동쪽 순환 턱길·둑길 → 북동 미니화산 둘, 온천1, 북쪽 미니화산.
재질 안: A 반들 흑암 + 흑암 벽돌 / ★B 반들 현무암 + 매끈한 현무암(오름 칸 = 반들 흑암 반블록, 가파른 곳 = 반들 흑암 계단) / C 반들 안산암 + 돌 벽돌.
화산 안 흙길(마을 안 + 화산 지면 위 R4 구간) → 같은 재질. 잔디 위 R4 흙길은 그대로(사용자 13번: 흙길은 잔디 위 동선 표시).
순서: apply_화산물.py 다음에 돌린다(겹치는 칸 0이라 앞뒤가 바뀌어도 건너뜀은 생기지 않지만, 물 걷은 뒤 확인이 쉬움).
사용: python -I -X utf8 apply_화산길.py 보기|쓰기 [A|B|C]   (안을 안 주면 ★B)"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import ap
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
opt = sys.argv[2] if len(sys.argv) > 2 else 'B'
assert mode in ('보기', '쓰기') and opt in ('A', 'B', 'C')
ap.run('16-0_화산길' + ('' if opt == 'B' else f'_{opt}'), [f'길설계_{opt}'], mode)
