"""월드 리전 해시 목록을 만든다(깃에는 월드 대신 이 목록을 올린다).

python -I Source\리전해시기록.py
결과: QA\리전해시_작업장월드.txt, QA\리전해시_원본W07.txt, QA\리전해시_건축배치.txt  (파일명 · 크기 · sha256)
"""
import hashlib, os, pathlib

WS = pathlib.Path(__file__).resolve().parents[1]
TARGETS = {
    '작업장월드': WS / '월드' / 'BearTycoon_W07_6000',
    '원본W07': WS.parent / '통합월드_W07' / 'Minecraft' / 'BearTycoon_W07_6000',
    '건축배치': pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')),   # 09-2 추가
}

for name, world in TARGETS.items():
    lines = []
    for sub in ('region', 'entities', 'poi'):
        d = world / 'dimensions' / 'minecraft' / 'overworld' / sub
        if not d.is_dir():
            continue
        for p in sorted(d.glob('*.mca')):
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f'{sub}/{p.name}\t{p.stat().st_size}\t{h}')
    lv = world / 'level.dat'
    if lv.is_file():
        lines.append(f'level.dat\t{lv.stat().st_size}\t{hashlib.sha256(lv.read_bytes()).hexdigest()}')
    out = WS / 'QA' / f'리전해시_{name}.txt'
    out.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(name, len(lines), '→', out)
