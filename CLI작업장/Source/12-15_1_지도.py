"""12-15 1단계: 열 지도 뜨기. 사용: 12-15_1_지도.py 전|후"""
import sys, importlib.util, pathlib
sp = importlib.util.spec_from_file_location('k15', str(pathlib.Path(__file__).with_name('12-15_공통.py'))); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
which = sys.argv[1]
K.scan(which)
M = K.mosaic(which, force=True)
K.P('전체 지도', which, '청크', int(M['chunks']), '읽기 오류', int(M['err']), '청크 있는 열', int(M['have'].sum()))
