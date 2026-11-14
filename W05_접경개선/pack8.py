from revision import *
import zipfile,hashlib
def archive(source,output,files,prefix):
 temp=output.with_suffix('.part')
 with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as f:
  for p in sorted(set(files)):f.write(p,prefix+'/'+p.relative_to(source).as_posix())
 with zipfile.ZipFile(temp) as f:
  assert f.testzip() is None
  for p in files:assert hashlib.sha256(f.read(prefix+'/'+p.relative_to(source).as_posix())).digest()==hashlib.sha256(p.read_bytes()).digest()
 temp.replace(output);return dict(entries=len(set(files)),bytes=output.stat().st_size,sha256=hashlib.sha256(output.read_bytes()).hexdigest())
def main():
 if sys.argv[-1]=='world':
  files=[p for p in OUT.rglob('*') if p.is_file()];assert len(files)==157 and (OUT/'level.dat').exists()
  save(WORK/'worldzip.json',archive(OUT,HERE/'BearTycoon_W05_Borders.zip',files,OUT.name))
 else:
  files=list(HERE.glob('*.py'))+list(HERE.glob('*.java'))+list(HERE.glob('*.md'))+list(WORK.glob('*'))+list((HERE/'Preview').glob('*'))
  files+=[p for p in (HERE/'QA').rglob('*') if p.is_file() and p.name in ('timing.log','water_changes.txt','trees.json')]
  print(archive(HERE,HERE/'접경개선_편집자료.zip',[p for p in files if p.is_file()],HERE.name))
if __name__=='__main__':main()

