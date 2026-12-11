"""16-0 화산 지형 고침 쓰기 (사용자 10번 뒷부분 '지형 재검토 후 조정'). 설계: 지형설계.npz/json (d1_지형설계.py).
물 걷은 초지 자리 4·5·9번 둘레의 덩어리 자갈·돌 바닥 가장자리(둥근 네모·곧은 윤곽)를 들쭉날쭉하게 풀로 덮음. 높이 변화 0, 윗면 재질과 풀 덮개만.
흩어진 재 퇴적 고리(약화된 외곽 미니화산 설계)는 건드리지 않음. 물·길 설계 칸과 겹치는 열 0.
순서: apply_화산물.py 다음(겹치는 칸이 없어 순서 상관은 없음).
사용: python -I -X utf8 apply_화산지형.py 보기|쓰기"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import ap
mode = sys.argv[1] if len(sys.argv) > 1 else '보기'
assert mode in ('보기', '쓰기')
ap.run('16-0_화산지형', ['지형설계'], mode)
