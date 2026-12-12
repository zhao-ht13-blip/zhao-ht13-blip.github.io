"""Local read-only lookup for researchers, Codex and Claude Code. No network."""
from pathlib import Path
import unicodedata,json,argparse,re,sys
def norm(x):return re.sub('[-‐‑–—]',' ',unicodedata.normalize('NFKC',str(x)).casefold())
def search(query):
 d=json.loads((Path(__file__).resolve().parents[1]/'data/papers.json').read_text('utf8'))
 q=norm(query.strip()).removeprefix('https://doi.org/').removeprefix('doi:')
 names={'A':'HSS high strength steel 高强钢','B':'seismic 抗震','C':'connections joints 节点','D':'3D printing WAAM wire arc additive manufacturing 电弧增材制造','E':'materials 构件 材料'}
 for p in d:
  s=norm(' '.join([p['title'],p['zh'],*p['authors'],p['venue'],str(p['year']),p['note'],p['note_zh'],p['doi']]+[w for lang in ('en','zh') for w in p.get('keywords',{}).get(lang,[])]+[names[k] for k in p['topics']]))
  if (q==norm(p['doi']) if q.startswith('10.') else all(w in s for w in q.split())):
   yield {k:p[k] for k in ['id','title','zh','kind','authors','year','venue','doi','resource','note','note_zh','keywords'] if k in p}
if __name__=='__main__':
 args=argparse.ArgumentParser()
 args.add_argument('terms',nargs='+')
 sys.stdout.buffer.write((json.dumps(list(search(' '.join(args.parse_args().terms))),ensure_ascii=False,indent=2)+'\n').encode('utf8'))
