"""2-나. 발전소를 새 자리(표시 3087,?,5050 · 정면 서쪽 r1)에 설치 도구로 설치, 옛 기록(27번, 3093,98,5035) 지움"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
x, z = 3087, 5050
L = ['forceload remove all', 'gamerule random_tick_speed'] + inst_lines('b110', 1, x, None, z, None, 3, 'T2C') + after_lines(x, z, 'T2C')
out = do(L, 'T2C_SAVED', 500); brief(out)
