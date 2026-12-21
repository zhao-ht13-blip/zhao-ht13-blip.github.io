"""Verify the built archive without Javascript or network access."""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json,re,sys,xml.etree.ElementTree as ET
out=Path(sys.argv[1] if len(sys.argv)>1 else 'dist').resolve()
data=json.loads((out/'publications.json').read_text('utf8'))
# Accept the previous export while the new site is rolling out, never a mixture.
legacy=all('zh' in item['keywords'] for item in data)
han=re.compile(r'[\u3400-\u9fff\uf900-\ufaff]')
if not legacy:
 assert not han.search(json.dumps(data,ensure_ascii=False)), 'Non-English publication metadata'
 for item in data:
  assert not {'zh','zh_original','note_zh'}.intersection(item),item['id']
  assert item['keywords']['en'] and 'zh' not in item['keywords'],item['id']
class Parser(HTMLParser):
 def __init__(self):
  super().__init__();self.href=[];self.ids=[];self.meta=[];self.lang=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if 'id' in a:self.ids.append(a['id'])
  if tag in ['a','img','script','link'] and ('href' in a or 'src' in a):self.href.append(a.get('href',a.get('src')))
  if tag=='meta':self.meta.append((a.get('name'),a.get('content')))
files={};count=0
for f in out.rglob('*.html'):
 text=f.read_text('utf8')
 p=Parser();p.feed(text);files[f]=p
 assert len(set(p.ids))==len(p.ids),f
 if not legacy:
  assert p.lang=='en' and 'lang' not in p.ids,f
  assert not han.search(unescape(text)),f
  assert not any(token in text for token in ('zh-only','data-zh=', 'lang="zh')),f
 ld=json.loads(re.search('<script type="application/ld\\+json">(.*?)</script>',text,re.S)[1])
 assert ld['url'].startswith('https://')
 if f.parent.name=='papers':
  d=next(p for p in data if p['id']==f.stem)
  assert ld['headline']==d['title']
  if d['year'] and d['kind'] in ('conference','journal'):
   assert [v for k,v in p.meta if k=='citation_author']==d['authors']
   assert dict(p.meta)['citation_title']==d['title']
   if d['doi']:assert dict(p.meta)['citation_doi']==d['doi']
  assert len(ld['author'])==len(d['authors'])
  assert f.with_suffix('.bib').is_file()
  count+=1
links=0
for f,p in files.items():
 for u in p.href:
  v=urlsplit(u)
  if v.scheme:
   assert v.scheme=='https',u
   continue
  target=(f.parent/v.path).resolve() if v.path else f
  assert target.is_relative_to(out) and target.is_file(),(f,u)
  if v.fragment:assert v.fragment in files[target].ids,(f,u)
  links+=1
assert count==len(data)==len(json.loads((out/'publications.csl.json').read_text('utf8')))
assert len(ET.parse(out/'sitemap.xml').getroot())==len(files)
assert (out/'publications.bib').read_text('utf8').count('\n@')==len(data)-1
home=(out/'index.html').read_text('utf8')
if not legacy:assert 'Huatian Zhao' in home
if 'group.jpg' in home:
 assert (out/'group.jpg').read_bytes().startswith(bytes.fromhex('FFD8FF'))
 assert home.count('class="keywords"')==len(data)
 assert not any(x in home for x in ('frame.svg','Selected studies','I study how steel grades','class="topiclist"'))
 for item in data:
  t=(out/'papers'/(item['id']+'.html')).read_text('utf8')
  tags=item['keywords']
  assert 'class="keywords"' in t
  assert json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',t,re.S)[1])['keywords']==tags['en']+tags.get('zh',[])
print(f'PASS | {len(files)} pages | {links} internal links | {count} citations | {sum(bool(x["doi"]) for x in data)} DOI | JSON-LD, CSL, BibTeX, sitemap')
