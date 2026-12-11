"""16-0 화산 물 22번 걷기 쓰기 (사용자 답 12/11: 경계 띠 물 22번(1848,1428, 78칸)도 걷음). 설계: 물설계22.npz/json (b1_물설계.py 22).
둘레 높이로 메우고 둘레 바닥(자갈·거친 흙)을 이어 씀. 전 블록 비교 후 쓰기(ap.py).
사용: python -I -X utf8 apply_화산물22.py 보기|쓰기"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import ap
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
assert mode in ('보기', '쓰기')
ap.run('16-0_화산물22', ['물설계22'], mode)
