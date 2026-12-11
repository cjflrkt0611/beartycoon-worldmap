"""16-0 화산 길 보정 쓰기 (정본 뒤 걷기 재검사). 설계: 길보정.npz/json (w2_보정설계.py, 근거 걷기_정본.json = w1_걷기.py).
걷기 재검사에서 끊긴 곳은 없었고, 길 위에서 온칸을 뛰어야 하는 자리만 반들 흑암 계단(아래 반)으로 바꿔 반칸씩 오르게 함.
전 블록 비교 후 쓰기(ap.py): 지금 블록이 '전'과 다르면 건너뜀. 블록 엔티티 없음.
사용: python -I -X utf8 apply_화산길보정.py 보기|쓰기"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import ap
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
assert mode in ('보기', '쓰기')
ap.run('16-0_화산길보정', ['길보정'], mode)
