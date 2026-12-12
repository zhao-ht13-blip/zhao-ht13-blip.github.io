(()=>{const el=id=>document.getElementById(id),switcher=el('lang'),form=el('filters'),rows=[...document.querySelectorAll('.record')],params=new URLSearchParams(location.search);
let zh=params.get('lang')==='zh';try{if(!params.has('lang')) zh=localStorage.getItem('hz-language')==='zh'}catch{}
const norm=s=>s.toLowerCase().replace(/[-‐‑–—]/g,' ').replace(/\s+/g,' ').trim();
function show(){if(!form)return;const input=el('query').value.trim().replace(/^doi:\s*/i,'').replace(/^https?:\/\/(?:dx\.)?doi\.org\//i,'');const words=norm(input).split(' ');let n=0;
for(const row of rows){if(!row.dataset.cache)row.dataset.cache=norm(row.textContent+' '+row.dataset.terms);const yes=(!el('kind').value||row.dataset.kind===el('kind').value)&&(!el('topic').value||row.dataset.topics.includes(el('topic').value))&&(!el('year').value||row.dataset.year===el('year').value)&&words.every(w=>row.dataset.cache.includes(w));row.hidden=!yes;if(yes)n++}
el('count').hidden=!(input||el('kind').value||el('year').value||el('topic').value);el('count').textContent=zh?'显示 '+n+' / '+rows.length+' 条记录':n+' of '+rows.length+' records';el('empty').hidden=!!n}
function set(){document.documentElement.lang=zh?'zh-CN':'en';switcher.textContent=zh?'English':'中文';switcher.setAttribute('aria-label',zh?'Switch to English':'切换为中文');for(const node of document.querySelectorAll('option[data-zh]'))node.textContent=zh?node.dataset.zh:node.dataset.en;
if(form)el('query').placeholder=zh?'检索题目、作者、关键词或 DOI':'Search titles, authors, keywords or DOI';show()}
switcher.onclick=()=>{zh=!zh;try{localStorage.setItem('hz-language',zh?'zh':'en')}catch{}set()};
if(form){for(const id of ['topic','kind','year'])if(params.has(id))el(id).value=params.get(id);el('query').value=params.get('q')||'';form.addEventListener('input',show);form.addEventListener('change',show);form.addEventListener('submit',e=>e.preventDefault());el('clear').onclick=()=>{form.reset();el('query').value='';for(const id of ['topic','kind','year']) el(id).value='';show();el('query').focus()}}
set()})();
