"""16-0 마을길 로비 쓰기. python -I -X utf8 apply_마을길_로비.py 보기|쓰기  (쓰기는 주 세션이 돌림)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_마을길_lib as A
A.main("로비")
