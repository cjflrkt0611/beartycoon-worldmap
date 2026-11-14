from common import *
def main():
 records=[]
 for code,(rel,_,_) in SOURCES.items():
  audit=json.loads((D/f'Editing/Sources/{code}/audit.json').read_text(encoding='utf8'))
  for name,expected in audit['source_region_sha256'].items():
   p=PROJECT_ROOT/rel/'dimensions/minecraft/overworld/region'/name;actual=hashlib.sha256(p.read_bytes()).hexdigest();records.append({'source':code,'file':str(p.relative_to(PROJECT_ROOT)),'unchanged':actual==expected,'sha256':actual})
 out={'checked_source_region_files':len(records),'changed_source_region_files':sum(not r['unchanged'] for r in records),'files':records};savejson(D/'QA/source_preservation.json',out);print('ORIGINALS',len(records),'CHANGED',out['changed_source_region_files']);assert out['changed_source_region_files']==0
if __name__=='__main__':main()
