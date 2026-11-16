"""06-9 설계 ② 실행 감싸개: 윈도우 병렬(spawn) 일꾼이 설계 본문을 다시 실행하지 않도록 주 모듈 보호.
실행: python -I Source/06-9_설계_쌍둥이_실행.py"""
if __name__ == '__main__':
    import runpy
    from pathlib import Path
    runpy.run_path(str(Path(__file__).with_name('06-9_설계_쌍둥이.py')), run_name='twin_body')
