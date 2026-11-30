"""12-21 1단계: 열 지도 뜨기(읽기만). 사용: 12-21_1_지도.py 전|후"""
import sys, importlib.util, pathlib
sp = importlib.util.spec_from_file_location('k21', str(pathlib.Path(__file__).with_name('12-21_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
which = sys.argv[1]
K.scan(which)
M = K.mosaic(which, force=True)
K.P('모자이크', which, '청크', int(M['chunks']), '오류', int(M['err']))
K.P('건물 상자', len(K.C.boxes()))
