"""Build the bilingual static archive with Python 3.11+. No network or dependencies."""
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
def tr(en,zh):return f'<span class="en-only" lang="en">{en}</span><span class="zh-only" lang="zh-CN">{zh}</span>'
def anchor(url,tx):return f'<a href="{e(url)}">{tx}</a>'
papers=json.loads((root/'data/papers.json').read_text(encoding='utf-8'))
profiles={'Imperial':'https://profiles.imperial.ac.uk/huatian.zhao/about','ORCID':'https://orcid.org/0000-0002-4915-9165','Google Scholar':'https://scholar.google.com/citations?hl=en&user=SC1jLlEAAAAJ','OpenAlex':'https://openalex.org/A5064523954','Scopus':'https://www.scopus.com/authid/detail.uri?authorId=57216956014','Web of Science':'https://www.webofscience.com/wos/author/record/KOZ-8444-2024','ResearchGate':'https://www.researchgate.net/profile/Huatian-Zhao-2','LinkedIn':'https://www.linkedin.com/in/huatian-zhao-a81788110/','GitHub':'https://github.com/zhao-ht13-blip'}
person={'@type':'Person','@id':base+'/#author','name':'Huatian Zhao','alternateName':['赵华田','Hua-Tian Zhao'],'url':base+'/','sameAs':list(profiles.values()),'alumniOf':{'@type':'CollegeOrUniversity','name':'Tsinghua University'},'affiliation':{'@type':'CollegeOrUniversity','name':'Imperial College London'},'jobTitle':'Honorary Research Fellow'}
topics={
'A':('high-strength-steel','High-strength steel','高强钢结构','How do steel grades influence where a frame yields?','钢材强度搭配如何影响框架屈服顺序？','Start with the eight-frame comparison, then examine the member and joint tests and the design analyses. The distinction between column strength and brace yield strength matters in interpreting the results.','先看 8 榀框架的对比试验，再对照构件与节点试验及设计分析。阅读时应区分柱材强度和支撑芯材的屈服强度。',[34,33,26],'HSS high strength steel TGHSS 三种强度钢材混用'),
'B':('seismic-design','Seismic design','抗震性能与设计','What connects cyclic tests and frame analysis?','如何从循环试验走向整体框架分析？','Compare brace hardening in full-scale tests with the yielding sequence of hybrid frames. The beam–shell modelling study addresses computational efficiency and validation at frame level.','对照足尺支撑的循环强化和混用框架的屈服顺序，再查看梁壳多尺度模型在框架层面的验证与计算效率。',[3,34,23],'seismic cyclic behaviour behavior earthquake 抗震'),
'C':('steel-connections','Steel connections','钢与组合结构节点','How do reinforcement details affect beam-to-column joints?','梁柱节点加强构造如何影响受力？','Compare cover plates at steel box columns, diaphragms in concrete-filled steel tubular columns and welded haunches for retrofits. Check the column type and loading protocol before comparing drift capacity.','分别查看箱形钢柱的盖板加强节点、钢管混凝土柱的内隔板节点及焊接加腋加固节点。比较变形能力前，先核对柱截面类型与加载制度。',[31,27,4],'joints connections 钢结构节点 连接'),
'D':('waam','Metal 3D printing','金属结构 3D 打印','How does interlayer cooling affect WAAM carbon steel?','层间冷却如何影响电弧增材碳钢？','The tensile study compares production rate, yield strength and fracture strain. The review places these material data in the wider context of wire arc additively manufactured components and connections.','拉伸试验比较了生产效率、屈服强度及断裂应变。综述进一步讨论从材料数据到电弧增材制造构件与连接设计的研究进展。',[6,53,38],'WAAM 3D printing wire arc additive manufacturing 电弧增材制造 金属结构3D打印'),
'E':('members-and-materials','Members and materials','构件与材料等','How are material properties linked to member behaviour?','材料性能如何影响构件受力？','Explore residual stress, stability, strengthening and studies of structural materials, building envelopes and modular construction.','涵盖残余应力、稳定、加固、结构材料、围护结构和模块化建造研究。',[55,8,13],'materials stability 构件 材料')}
kinds={'journal':('Journal article','期刊论文'),'conference':('Conference paper','会议论文'),'abstract':('Conference abstract','会议摘要'),'preprint':('Preprint','预印本')}
ids={p['id']:p for p in papers}
assert len(ids)==len(papers)
doi=[p['doi'].lower() for p in papers if p['doi']]
assert len(set(doi))==len(doi)
for p in papers:
 assert re.fullmatch(r'hz\d{3,}',p['id']) and p['kind'] in kinds
 kw=p['keywords']
 assert all(kw.get(l) and all(isinstance(s,str) and s.strip() for s in kw[l]) for l in ('en','zh'))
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
 if p['resource']:out.append(anchor(p['resource'],tr(*{'aam':('Accepted manuscript · Imperial','作者接收稿 · Imperial'),'pdf':('Full text · Publisher','出版社全文'),'source':('Source record','来源记录')}[p['resource_type']])))
 return ' '.join(out)
def year(p):return str(p['year']) if p['year'] else tr('Year unverified','年份待核')
def ref(p):return e(p['venue'])+(' · '+e(p['volume']) if p['volume'] else '')+('('+e(p['issue'])+')' if p['issue'] else '')+(' · '+e(p['pages']) if p['pages'] else '')
def bib(p):
 ty=dict(journal='article',conference='inproceedings',abstract='misc',preprint='misc')[p['kind']]
 names=['{}, {}'.format(*reversed(a.rsplit(' ',1))) for a in p['authors']]
 d={'keywords':', '.join(p['keywords']['en']),'title':'{'+p['title']+'}','author':' and '.join(names),'year':p['year'],{'article':'journal','inproceedings':'booktitle','misc':'howpublished'}[ty]:p['venue'],'volume':p['volume'],'number':p['issue'],'pages':p['pages'].replace('-','--'),'doi':p['doi'],'note':kinds[p['kind']][0] if ty=='misc' else ''}
 return '@'+ty+'{Zhao'+str(p['year'] or 'nd')+p['id']+',\n'+',\n'.join('  '+k+' = {'+str(v).replace('&',r'\&').replace('%',r'\%')+'}' for k,v in d.items() if v)+'\n}\n'
def csl(p):
 a={'keyword':', '.join(p['keywords']['en']),'id':p['id'],'type':dict(journal='article-journal',conference='paper-conference',abstract='speech',preprint='article')[p['kind']],'author':[{'given':x.rsplit(' ',1)[0],'family':x.rsplit(' ',1)[1]} for x in p['authors']],'title':p['title'],'container-title':p['venue'],'volume':p['volume'],'issue':p['issue'],'page':p['pages'],'DOI':p['doi'],'genre':kinds[p['kind']][0],'URL':'https://doi.org/'+p['doi'] if p['doi'] else base+'/'+pn(p)}
 if p['year']:a['issued']={'date-parts':[[p['year']]]}
 return {k:v for k,v in a.items() if v}
def layout(file,title,description,body,schema,extra=''):
 prefix='../' if '/' in file else ''
 h=prefix+'index.html'
 if file=='index.html':
  brand='<div class="identity"><h1>Huatian Zhao <span lang="zh-CN">赵华田</span></h1><p>'+tr('Honorary Research Fellow · Imperial College London','帝国理工学院荣誉研究员')+'</p></div>'
 else:
  brand=f'<a href="{h}" class="brand">Huatian Zhao</a>'
 canonical=base+'/'+('' if file=='index.html' else file)
 schema={'@context':'https://schema.org','url':canonical,**schema}
 save(file,f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{e(canonical)}">
<link rel="stylesheet" href="{prefix}site.css?v=2"><script src="{prefix}site.js?v=2" defer></script>{extra}
<script type="application/ld+json">{encode(schema)}</script></head><body>
<header>{brand}<nav>{anchor(h+'#research',tr('Research','研究方向'))}{anchor(h+'#papers',tr('Publications','论文目录'))}{anchor(h+'#profiles',tr('Profiles','学术主页'))}<button type="button" id="lang">中文</button></nav></header>
<main>{body}</main><footer><b>Huatian Zhao · 赵华田</b> &nbsp; {anchor(profiles['ORCID'],'ORCID 0000-0002-4915-9165')}<br>
{tr('Use the original publication for citation. Chinese topic labels and research notes are reading aids.','引用请以原始出版记录为准。中文译题和研究导读仅供检索与阅读。')} &nbsp; {anchor('#',tr('Back to top','返回顶部'))}</footer></body></html>''')
def keyword_line(p,detail=False):
 kw=p['keywords']
 def render(lang):
  original=kw.get('original',[])
  title=('Paper keywords' if lang=='en' else '论文关键词') if lang in original else (('Keywords · translated' if lang=='en' else '关键词译文') if original else ('Search keywords' if lang=='en' else '检索关键词'))
  if original and detail:title=anchor(kw['source'],title)
  words=' <span class="sep">·</span> '.join(e(x) for x in kw[lang])
  return '<b>'+title+'</b> '+words
 return '<div class="keywords">'+tr(render('en'),render('zh'))+'</div>'
def article(p,prefix):
 terms=' '.join(topics[c][-1] for c in p['topics'])
 return f'''<article class="record" data-kind="{p['kind']}" data-year="{p['year'] or ''}" data-topics="{''.join(p['topics'])}" data-terms="{e(terms+' '+p['note']+' '+p['note_zh'])}"><time>{year(p)}</time><div>
<div class="type">{tr(*kinds[p['kind']])}</div><h3>{anchor(prefix+pn(p),tr(e(p['title']),e(p['zh'])))}</h3>
<div class="authors">{', '.join(map(author,p['authors']))}</div><div class="meta">{ref(p)}</div>{keyword_line(p)}
<div class="sides">{anchor(prefix+pn(p),tr('Record &amp; citation','题录与引用'))} {sources(p)}</div></div></article>'''
def opt(v,en,cn):return f'<option value="{e(v)}" data-en="{e(en)}" data-zh="{e(cn)}">{e(en)}</option>'
def filters():
 return f'''<form id="filters" class="filters"><input type="search" aria-label="Search / 检索" id="query" placeholder="Search titles, authors, keywords or DOI">
<select id="topic" aria-label="Research area / 方向">{opt('','All topics','全部方向')+''.join(opt(c,v[1],v[2]) for c,v in topics.items())}</select>
<select id="kind" aria-label="Type / 类型">{opt('','All types','全部类型')+''.join(opt(c,*v) for c,v in kinds.items())}</select>
<select id="year" aria-label="Year / 年份">{opt('','All years','全部年份')+''.join(opt(y,y,y) for y in sorted(set(p['year'] for p in papers if p['year']),reverse=True))}</select>
<button id="clear" type="button">{tr('Reset','重置')}</button></form><p id="count" class="meta" aria-live="polite"></p><p id="empty" hidden>{tr('No matching records. Try fewer terms or reset the filters.','没有匹配的记录，请减少关键词或重置筛选条件。')}</p>'''
def links(names):return '<div class="links">'+''.join(anchor(profiles[n],n) for n in names)+'</div>'
def build_home():
 fields=tr('Steel Structures, Metal Additive Manufacturing (3D Printing), Structural Retrofitting, High Performance Steel Structures, Construction Industrialisation.','钢结构、金属增材制造（3D 打印）、结构加固改造、高性能钢结构、建筑工业化。')
 body=f'''<img class="group-photo" width="1400" height="349" src="group.jpg" alt="Graduation group photograph at Tsinghua University / 清华大学毕业合影" fetchpriority="high">
 <section class="interests" id="research"><h2>{tr('Research interests','研究方向')}</h2><div><p>{fields}</p>{links(['Google Scholar','ORCID','Imperial','GitHub'])}</div></section>
 <section id="papers"><div class="bar"><h2>{tr('Publications','论文目录')}</h2><div class="formats">'''+''.join(anchor(path,tx) for path,tx in [('publications.bib','BibTeX'),('publications.csl.json','CSL JSON'),('publications.json','JSON')])+'</div></div>'
 body+=filters()+''.join(article(p,'') for p in papers)+'</section>'
 body+='<section id="profiles"><h2>'+tr('Academic profiles','学术主页')+'</h2><p>'+tr('Huatian Zhao holds a BEng and a PhD in Civil Engineering from Tsinghua University.','赵华田于清华大学土木工程系获得学士和博士学位。')+'</p>'+links(profiles)+'</section>'
 layout('index.html','Huatian Zhao 赵华田 | Steel structures and metal additive manufacturing','Huatian Zhao, Imperial College London. Research on high-strength steel structures, seismic design, connections and WAAM. 赵华田钢结构研究与论文目录。',body,{'@type':'ProfilePage','mainEntity':person},'<meta name="google-site-verification" content="001-65_gwkbc1zOJwB3nBKTkBel3q3uew-XTBFLQovw" /><meta name="msvalidate.01" content="58B0D0E6C860A51AA73F3A7D45C1324E" />')
def build_topic(c,v):
 sel=[by(n) for n in v[7]];seq=sel+[p for p in papers if c in p['topics'] and p not in sel]
 body=f'''<div class="subhero"><div class="kicker">{tr(v[1],v[2])}</div><h1>{tr(v[3],v[4])}</h1><p class="intro">{tr(v[5],v[6])}</p>{anchor('../index.html#papers',tr('All publications','全部论文'))}</div>'''
 body+='<h2>'+tr('Reading order','建议阅读顺序')+'</h2><p class="note">'+tr('Start with the first three studies, then explore related work.','建议先读前三项研究，再按需查阅相关成果。')+'</p>'+''.join(article(p,'../') for p in seq)
 layout(tn(c),v[1]+' | Huatian Zhao',v[3]+' '+v[4],body,{'@type':'CollectionPage','mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':j,'url':base+'/'+pn(q),'name':q['title']} for j,q in enumerate(seq,1)]}})
def detail(p):
 name=p['title'];zh=p['zh'];same=[q for q in papers if q!=p and set(q['topics'])&set(p['topics'])]
 same.sort(key=lambda q:(-len(set(q['topics'])&set(p['topics'])),not q['note'],q['kind']!='journal'))
 authors=[{'@type':'Person','name':x,**({'sameAs':profiles['ORCID']} if x in ('Huatian Zhao','Hua-Tian Zhao') else {})} for x in p['authors']]
 data={'@type':'ScholarlyArticle' if p['kind']!='abstract' else 'CreativeWork','headline':name,'alternateName':zh,'author':authors,'genre':kinds[p['kind']][0],'keywords':p['keywords']['en']+p['keywords']['zh']}
 if p['year']:data['datePublished']=str(p['year'])
 if p['kind']=='journal':data['isPartOf']={'@type':'Periodical','name':p['venue']}
 if p['doi']:data.update(identifier='doi:'+p['doi'],sameAs='https://doi.org/'+p['doi'])
 if p['note']:data['description']=p['note']
 extra=''
 if p['year'] and p['kind'] in ('journal','conference'):
  m=[('title',name)]+[('author',x) for x in p['authors']]+[('publication_date',p['year']),('journal_title' if p['kind']=='journal' else 'conference_title',p['venue']),('doi',p['doi']),('volume',p['volume']),('issue',p['issue']),('firstpage',p['pages'].split('-')[0]),('lastpage',p['pages'].split('-')[-1] if '-' in p['pages'] else '')]
  extra=''.join(f'<meta name="citation_{k}" content="{e(v)}">' for k,v in m if v)
 extra+='<meta name="keywords" content="'+e(', '.join(data['keywords']))+'">'
 body=f'''<div class="back">{anchor('../index.html#papers',tr('All publications','全部论文'))}</div><article class="detail">
 <div class="type">{tr(*kinds[p['kind']])} · {year(p)}</div><h1>{e(name)}</h1>
 <div class="zh" lang="zh-CN">{e(zh)}{'' if p['zh_original'] else ' <small class="meta">（中文译题）</small>'}</div>
 <p class="authors">{', '.join(map(author,p['authors']))}</p><div>{ref(p)}</div>{keyword_line(p,True)}<div class="sides">{sources(p)}</div>'''
 if p['resource_type']=='aam':body+='<p class="meta">'+tr('Accepted version in Imperial’s Spiral repository. Cite the journal DOI.','Imperial Spiral 存档版本为作者接收稿，引用请使用期刊 DOI。')+'</p>'
 if not p['year']:body+='<p class="meta">'+tr('Publication details await verification.','出版年份和 DOI 尚待核实。')+'</p>'
 if p['kind']=='preprint':body+='<p class="meta">'+tr('This record refers to the SSRN preprint. Check for a journal version before citing.','本条为 SSRN 预印本。引用前请核查是否已有正式发表版本。')+'</p>'
 if p['note']:body+='<div class="summary"><div class="tag">'+tr('Research note','研究导读')+'</div><p>'+tr(e(p['note']),e(p['note_zh']))+'</p></div>'
 body+='<div class="links">'+''.join(anchor('../'+tn(c),tr(topics[c][1],topics[c][2])) for c in p['topics'])+'</div><h3 style="margin-top:2em">BibTeX</h3><pre>'+e(bib(p))+'</pre>'+anchor(p['id']+'.bib',tr('Download BibTeX','下载 BibTeX'))+'</article>'
 body+='<div class="related"><h3>'+tr('Related work','相关论文')+'</h3>'+''.join('<p>'+anchor(q['id']+'.html',tr(e(q['title']),e(q['zh'])))+'</p>' for q in same[:3])+'</div>'
 layout(pn(p),name+' | Huatian Zhao',p['note'] or (zh+' · '+p['venue']+' · '+p['doi']),body,data,extra)
 save('papers/'+p['id']+'.bib',bib(p))
# Keep the original photograph as a text-safe asset and publish it as a standalone JPEG.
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
