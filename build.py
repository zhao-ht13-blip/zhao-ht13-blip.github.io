"""Build the English-language static archive with Python 3.11+. No network or dependencies."""
from pathlib import Path
import argparse,json,html,re,shutil,base64
from urllib.parse import urlparse
root=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--out',default=str(root/'dist'))
ap.add_argument('--base',default='https://zhao-ht13-blip.github.io')
args=ap.parse_args()
base=args.base.rstrip('/')
assert base.startswith('https://') and not urlparse(base).query
dest=Path(args.out);dest.mkdir(parents=True,exist_ok=True)
def save(fn,s):
 p=dest/fn;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def encode(x):return json.dumps(x,ensure_ascii=False,indent=2).replace('</','<\\/')
def e(x):return html.escape(str(x),quote=True)
def anchor(url,tx):return f'<a href="{e(url)}">{tx}</a>'
papers=json.loads((root/'data/papers.json').read_text(encoding='utf-8'))
profiles={'Imperial':'https://profiles.imperial.ac.uk/huatian.zhao/about','ORCID':'https://orcid.org/0000-0002-4915-9165','Google Scholar':'https://scholar.google.com/citations?hl=en&user=SC1jLlEAAAAJ','OpenAlex':'https://openalex.org/A5064523954','Scopus':'https://www.scopus.com/authid/detail.uri?authorId=57216956014','Web of Science':'https://www.webofscience.com/wos/author/record/KOZ-8444-2024','ResearchGate':'https://www.researchgate.net/profile/Huatian-Zhao-2','LinkedIn':'https://www.linkedin.com/in/huatian-zhao-a81788110/','GitHub':'https://github.com/zhao-ht13-blip'}
person={'@type':'Person','@id':base+'/#author','name':'Huatian Zhao','alternateName':'Hua-Tian Zhao','url':base+'/','sameAs':list(profiles.values()),'alumniOf':{'@type':'CollegeOrUniversity','name':'Tsinghua University'},'affiliation':{'@type':'CollegeOrUniversity','name':'Imperial College London'},'jobTitle':'Honorary Research Fellow'}
topics={
'A':('high-strength-steel', 'High-strength steel', 'How do steel grades influence where a frame yields?', 'Start with the eight-frame comparison, then examine the member and joint tests and the design analyses. The distinction between column strength and brace yield strength matters in interpreting the results.', [34, 33, 26], 'HSS high strength steel TGHSS'),
'B':('seismic-design', 'Seismic design', 'What connects cyclic tests and frame analysis?', 'Compare brace hardening in full-scale tests with the yielding sequence of hybrid frames. The beam–shell modelling study addresses computational efficiency and validation at frame level.', [3, 34, 23], 'seismic cyclic behaviour behavior earthquake'),
'C':('steel-connections', 'Steel connections', 'How do reinforcement details affect beam-to-column joints?', 'Compare cover plates at steel box columns, diaphragms in concrete-filled steel tubular columns and welded haunches for retrofits. Check the column type and loading protocol before comparing drift capacity.', [31, 27, 4], 'joints connections'),
'D':('waam', 'Metal 3D printing', 'How does interlayer cooling affect WAAM carbon steel?', 'The tensile study compares production rate, yield strength and fracture strain for natural cooling, compressed air and water spray.', [6], 'WAAM 3D printing wire arc additive manufacturing'),
'E':('members-and-materials', 'Members and materials', 'How are material properties linked to member behaviour?', 'Explore the mechanical properties of steel plates and welds, member stability, strengthening, building envelopes and modular construction.', [7, 8, 13], 'materials stability')}
kinds={'journal':'Journal article','preprint':'Preprint'}
# The archive covers English-language journal articles and preprints. Preserve permanent IDs.
def public_record(p):
 # Retain the source translations in the repository, outside the published archive.
 record={k:v for k,v in p.items() if k not in ('zh','zh_original','note_zh')}
 record['keywords']={k:v for k,v in p['keywords'].items() if k!='zh'}
 return record
papers=[public_record(p) for p in papers if p['kind'] in kinds]
ids={p['id']:p for p in papers}
assert len(ids)==len(papers)
doi=[p['doi'].lower() for p in papers if p['doi']]
assert len(set(doi))==len(doi)
for p in papers:
 assert re.fullmatch(r'hz\d{3,}',p['id']) and p['kind'] in kinds
 kw=p['keywords']
 assert kw.get('en') and all(isinstance(s,str) and s.strip() for s in kw['en'])
 assert not kw.get('original') or kw['source'].startswith('https://')
 assert p['topics'] and all(x in topics for x in p['topics'])
 assert not p['resource'] or p['resource'].startswith('https://')
 assert not p['doi'] or re.fullmatch(r'10\.\d{4,9}/[^\s<>"]+',p['doi'])
 assert any(x in ('Huatian Zhao','Hua-Tian Zhao') for x in p['authors'])
papers.sort(key=lambda p:(-(p['year'] or 0),list(kinds).index(p['kind']),p['id']))
def by(n):return ids['hz%03d'%n]
def pn(p):return 'papers/'+p['id']+'.html'
def tn(c):return 'topics/'+topics[c][0]+'.html'
def author(a):return '<strong>'+e(a)+'</strong>' if a in ['Huatian Zhao','Hua-Tian Zhao'] else e(a)
def sources(p):
 out=[]
 if p['doi']:out.append(anchor('https://doi.org/'+p['doi'],'DOI · '+e(p['doi'])))
 if p['resource']:out.append(anchor(p['resource'],{'aam':'Accepted manuscript · Imperial','pdf':'Full text · Publisher','source':'Source record'}[p['resource_type']]))
 return ' '.join(out)
def year(p):return str(p['year']) if p['year'] else 'Year unverified'
def ref(p):return e(p['venue'])+(' · '+e(p['volume']) if p['volume'] else '')+('('+e(p['issue'])+')' if p['issue'] else '')+(' · '+e(p['pages']) if p['pages'] else '')
def bib(p):
 ty=dict(journal='article',preprint='misc')[p['kind']]
 names=['{}, {}'.format(*reversed(a.rsplit(' ',1))) for a in p['authors']]
 d={'keywords':', '.join(p['keywords']['en']),'title':'{'+p['title']+'}','author':' and '.join(names),'year':p['year'],{'article':'journal','misc':'howpublished'}[ty]:p['venue'],'volume':p['volume'],'number':p['issue'],'pages':p['pages'].replace('-','--'),'doi':p['doi'],'note':kinds[p['kind']] if ty=='misc' else ''}
 return '@'+ty+'{Zhao'+str(p['year'] or 'nd')+p['id']+',\n'+',\n'.join('  '+k+' = {'+str(v).replace('&',r'\&').replace('%',r'\%')+'}' for k,v in d.items() if v)+'\n}\n'
def csl(p):
 a={'keyword':', '.join(p['keywords']['en']),'id':p['id'],'type':dict(journal='article-journal',preprint='article')[p['kind']],'author':[{'given':x.rsplit(' ',1)[0],'family':x.rsplit(' ',1)[1]} for x in p['authors']],'title':p['title'],'container-title':p['venue'],'volume':p['volume'],'issue':p['issue'],'page':p['pages'],'DOI':p['doi'],'genre':kinds[p['kind']],'URL':'https://doi.org/'+p['doi'] if p['doi'] else base+'/'+pn(p)}
 if p['year']:a['issued']={'date-parts':[[p['year']]]}
 return {k:v for k,v in a.items() if v}
def layout(file,title,description,body,schema,extra=''):
 prefix='../' if '/' in file else ''
 h=prefix+'index.html'
 if file=='index.html':
  brand='<div class="identity"><h1>Huatian Zhao</h1><p>Honorary Research Fellow · Imperial College London</p></div>'
 else:
  brand=f'<a href="{h}" class="brand">Huatian Zhao</a>'
 canonical=base+'/'+('' if file=='index.html' else file)
 schema={'@context':'https://schema.org','url':canonical,'inLanguage':'en',**schema}
 save(file,f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{e(canonical)}">
<link rel="stylesheet" href="{prefix}site.css?v=5"><script src="{prefix}site.js?v=3" defer></script>{extra}
<script type="application/ld+json">{encode(schema)}</script></head><body>
<header>{brand}<nav>{anchor(h+'#research','Research')}{anchor(h+'#papers','Publications')}{anchor(h+'#profiles','Profiles')}</nav></header>
<main>{body}</main><footer><b>Huatian Zhao</b> &nbsp; {anchor(profiles['ORCID'],'ORCID 0000-0002-4915-9165')}<br>
Cite the original publication. &nbsp; {anchor('#','Back to top')}</footer></body></html>''')
def keyword_line(p,detail=False):
 kw=p['keywords']
 original='en' in kw.get('original',[])
 label='Paper keywords' if original else 'Search keywords'
 if original and detail:label=anchor(kw['source'],label)
 words=' <span class="sep">·</span> '.join(e(x) for x in kw['en'])
 return f'<div class="keywords"><b>{label}</b> {words}</div>'
def article(p,prefix):
 terms=' '.join(topics[c][-1] for c in p['topics'])
 return f'''<article class="record" data-kind="{p['kind']}" data-year="{p['year'] or ''}" data-topics="{''.join(p['topics'])}" data-terms="{e(terms+' '+p['note'])}"><time>{year(p)}</time><div>
<div class="type">{kinds[p['kind']]}</div><h3>{anchor(prefix+pn(p),e(p['title']))}</h3>
<div class="authors">{', '.join(map(author,p['authors']))}</div><div class="meta">{ref(p)}</div>{keyword_line(p)}
<div class="sides">{anchor(prefix+pn(p),'Record &amp; citation')} {sources(p)}</div></div></article>'''
def opt(v,label):return f'<option value="{e(v)}">{e(label)}</option>'
def filters():
 return f'''<form id="filters" class="filters"><input type="search" aria-label="Search" id="query" placeholder="Search titles, authors, keywords or DOI">
<select id="topic" aria-label="Research area">{opt('','All topics')+''.join(opt(c,v[1]) for c,v in topics.items())}</select>
<select id="kind" aria-label="Type">{opt('','All types')+''.join(opt(c,v) for c,v in kinds.items())}</select>
<select id="year" aria-label="Year">{opt('','All years')+''.join(opt(y,y) for y in sorted(set(p['year'] for p in papers if p['year']),reverse=True))}</select>
<button id="clear" type="button">Reset</button></form><p id="count" class="meta" aria-live="polite"></p><p id="empty" hidden>No matching records. Try fewer terms or reset the filters.</p>'''
def links(names):return '<div class="links">'+''.join(anchor(profiles[n],n) for n in names)+'</div>'
def build_home():
 fields='Steel Structures, Metal Additive Manufacturing (3D Printing), Structural Retrofitting, High Performance Steel Structures, Construction Industrialisation.'
 body=f'''<img class="group-photo" width="2300" height="1840" src="group.jpg?v=wide-2300" alt="2023 graduation photograph of Gang Shi’s research group, Tsinghua University" fetchpriority="high">
 <section class="interests" id="research"><h2>Research interests</h2><div><p>{fields}</p></div></section>
 <section id="papers"><div class="bar"><h2>Publications</h2><div class="formats">'''+''.join(anchor(path,tx) for path,tx in [('publications.bib','BibTeX'),('publications.csl.json','CSL JSON'),('publications.json','JSON')])+'</div></div>'
 body+=filters()+''.join(article(p,'') for p in papers)+'</section>'
 body+='<section id="profiles"><h2>Academic profiles</h2>'+links(profiles)+'</section>'
 layout('index.html','Huatian Zhao | Steel structures and metal additive manufacturing','Huatian Zhao, Imperial College London. Research on high-strength steel structures, seismic design, connections and WAAM.',body,{'@type':'ProfilePage','mainEntity':person},'<meta name="google-site-verification" content="001-65_gwkbc1zOJwB3nBKTkBel3q3uew-XTBFLQovw" /><meta name="msvalidate.01" content="58B0D0E6C860A51AA73F3A7D45C1324E" />')
def build_topic(c,v):
 sel=[by(n) for n in v[4]];seq=sel+[p for p in papers if c in p['topics'] and p not in sel]
 body=f'''<div class="subhero"><div class="kicker">{e(v[1])}</div><h1>{e(v[2])}</h1><p class="intro">{e(v[3])}</p>{anchor('../index.html#papers','All publications')}</div>'''
 body+='<h2>Publications</h2>'+''.join(article(p,'../') for p in seq)
 layout(tn(c),v[1]+' | Huatian Zhao',v[2]+' '+v[3],body,{'@type':'CollectionPage','mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':j,'url':base+'/'+pn(q),'name':q['title']} for j,q in enumerate(seq,1)]}})
def detail(p):
 name=p['title'];same=[q for q in papers if q!=p and set(q['topics'])&set(p['topics'])]
 same.sort(key=lambda q:(-len(set(q['topics'])&set(p['topics'])),not q['note'],q['kind']!='journal'))
 authors=[{'@type':'Person','name':x,**({'sameAs':profiles['ORCID']} if x in ('Huatian Zhao','Hua-Tian Zhao') else {})} for x in p['authors']]
 data={'@type':'ScholarlyArticle','headline':name,'author':authors,'genre':kinds[p['kind']],'keywords':p['keywords']['en']}
 if p['year']:data['datePublished']=str(p['year'])
 if p['kind']=='journal':data['isPartOf']={'@type':'Periodical','name':p['venue']}
 if p['doi']:data.update(identifier='doi:'+p['doi'],sameAs='https://doi.org/'+p['doi'])
 if p['note']:data['description']=p['note']
 extra=''
 if p['year'] and p['kind']=='journal':
  m=[('title',name)]+[('author',x) for x in p['authors']]+[('publication_date',p['year']),('journal_title',p['venue']),('doi',p['doi']),('volume',p['volume']),('issue',p['issue']),('firstpage',p['pages'].split('-')[0]),('lastpage',p['pages'].split('-')[-1] if '-' in p['pages'] else '')]
  extra=''.join(f'<meta name="citation_{k}" content="{e(v)}">' for k,v in m if v)
 extra+='<meta name="keywords" content="'+e(', '.join(data['keywords']))+'">'
 body=f'''<div class="back">{anchor('../index.html#papers','All publications')}</div><article class="detail">
 <div class="type">{kinds[p['kind']]} · {year(p)}</div><h1>{e(name)}</h1>
 <p class="authors">{', '.join(map(author,p['authors']))}</p><div>{ref(p)}</div>{keyword_line(p,True)}<div class="sides">{sources(p)}</div>'''
 if p['resource_type']=='aam':body+='<p class="meta">Accepted version in Imperial’s Spiral repository. Cite the journal DOI.</p>'
 if not p['year']:body+='<p class="meta">Publication details await verification.</p>'
 if p['kind']=='preprint':body+='<p class="meta">This record refers to the SSRN preprint. Check for a journal version before citing.</p>'
 if p['note']:body+='<div class="summary"><div class="tag">Research note</div><p>'+e(p['note'])+'</p></div>'
 body+='<div class="links">'+''.join(anchor('../'+tn(c),e(topics[c][1])) for c in p['topics'])+'</div><h3 style="margin-top:2em">BibTeX</h3><pre>'+e(bib(p))+'</pre>'+anchor(p['id']+'.bib','Download BibTeX')+'</article>'
 body+='<div class="related"><h3>Related work</h3>'+''.join('<p>'+anchor(q['id']+'.html',e(q['title']))+'</p>' for q in same[:3])+'</div>'
 layout(pn(p),name+' | Huatian Zhao',p['note'] or (' · '.join(str(x) for x in [name,p['venue'],p['year'],p['doi']] if x)),body,data,extra)
 save('papers/'+p['id']+'.bib',bib(p))
# Decode the web-sized photograph and serve it as a standalone JPEG.
photo=base64.b64decode((root/'group.jpg.b64').read_bytes())
assert photo.startswith(bytes.fromhex('FFD8FF')) and photo.endswith(bytes.fromhex('FFD9'))
(dest/'group.jpg').write_bytes(photo)
for fn in ['site.js','site.css']:shutil.copyfile(root/fn,dest/fn)
build_home()
for c,v in topics.items():build_topic(c,v)
for p in papers:detail(p)
save('publications.json',encode([{**p,'url':base+'/'+pn(p),'research_areas':[topics[c][1] for c in p['topics']]} for p in papers]))
save('publications.csl.json',encode([csl(p) for p in papers]))
save('publications.bib','\n'.join(map(bib,papers)))
save('robots.txt','User-agent: *\nAllow: /\n\nSitemap: '+base+'/sitemap.xml\n')
save('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+e(base+'/'+p)+'</loc></url>\n' for p in ['']+list(map(tn,topics))+list(map(pn,papers)))+'</urlset>')
save('.nojekyll','')
# Public ownership proof for IndexNow
indexnow_key='031620b5b491abb81fd1a23efc9b2075'
save(indexnow_key+'.txt',indexnow_key)
print('Generated',len(papers),'records including',len(doi),'DOIs.')
