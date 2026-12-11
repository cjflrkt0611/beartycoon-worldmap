"""16-0 마을길 정본 검토 뒤 보정 쓰기(사막 잇기 셋·1칸 폭 넓힘·곧은 구간 굽이 6곳). python -I -X utf8 apply_마을길보정.py 보기|쓰기
칸 목록 = 보정칸.npz(m6_보정설계.py, 정본을 다시 읽어 만듦). 쓰기는 주 세션. 설치 기록 상자 안 칸이 있으면 멈춤."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_마을길_lib as A
A.main('보정', npz='보정칸.npz', tag='16-0_마을길보정', lockcheck=True)
