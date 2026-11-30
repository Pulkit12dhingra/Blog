/* Public issue manifest renderer. Only local date-bound issue paths are accepted. */
(function(){
 'use strict';
 const pathPattern=/^issues\/(\d{4}-\d{2}-\d{2})\.html$/;
 const el={hero:document.getElementById('hero-latest-link'),date:document.getElementById('latest-date'),title:document.getElementById('latest-heading'),summary:document.getElementById('latest-summary'),read:document.getElementById('latest-reading-time'),words:document.getElementById('latest-word-count'),topics:document.getElementById('latest-topics'),latest:document.getElementById('latest-edition-link'),search:document.getElementById('archive-search'),year:document.getElementById('archive-year'),list:document.getElementById('archive-list'),status:document.getElementById('archive-status'),count:document.getElementById('archive-count')};
 function validate(item){
  if(!item||typeof item!=='object')return null;
  const date=typeof item.date==='string'?item.date:'',href=typeof item.href==='string'?item.href:'',match=href.match(pathPattern);
  if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||!match||match[1]!==date||Number.isNaN(Date.parse(date+'T12:00:00Z')))return null;
  if(typeof item.title!=='string'||!item.title.trim()||typeof item.summary!=='string'||!item.summary.trim())return null;
  const minutes=item.readingMinutes,words=item.wordCount;
  if(typeof minutes!=='number'||!Number.isInteger(minutes)||minutes<1||minutes>60||typeof words!=='number'||!Number.isInteger(words)||words<0)return null;
  const topics=Array.isArray(item.topics)?item.topics.filter(x=>typeof x==='string').slice(0,8):[];
  return {date,href,title:item.title,summary:item.summary,minutes,words,topics};
 }
 const dateLabel=date=>new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(date+'T12:00:00Z'));
 function iconLabel(node,cls,label){if(!node)return;node.replaceChildren();const icon=document.createElement('i');icon.className=cls;icon.setAttribute('aria-hidden','true');node.append(icon,document.createTextNode(' '+label));}
 function renderLatest(issue){
  el.hero.href=issue.href;el.latest.href=issue.href;el.date.textContent=dateLabel(issue.date);el.title.textContent=issue.title;el.summary.textContent=issue.summary;
  iconLabel(el.read,'bi bi-book',issue.minutes+' min read');iconLabel(el.words,'bi bi-file-text',issue.words.toLocaleString('en-IN')+' words');
  el.topics.replaceChildren();issue.topics.forEach(topic=>{const tag=document.createElement('span');tag.textContent=topic;el.topics.appendChild(tag);});
 }
 function card(issue){
  const article=document.createElement('article');article.className='newsletter-issue-card';
  const meta=document.createElement('div');meta.className='newsletter-issue-card-meta';const date=document.createElement('span');date.textContent=dateLabel(issue.date);const label=document.createElement('span');label.textContent='Daily edition';meta.append(date,label);
  const heading=document.createElement('h3'),title=document.createElement('a');title.href=issue.href;title.textContent=issue.title;heading.appendChild(title);
  const summary=document.createElement('p');summary.textContent=issue.summary;
  const footer=document.createElement('div');footer.className='newsletter-issue-card-footer';const read=document.createElement('span');read.textContent=issue.minutes+' min read';const link=document.createElement('a');link.href=issue.href;link.append(document.createTextNode('Read edition '));const icon=document.createElement('i');icon.className='bi bi-arrow-up-right';icon.setAttribute('aria-hidden','true');link.appendChild(icon);footer.append(read,link);
  article.append(meta,heading,summary,footer);return article;
 }
 let issues=[];
 function render(){
  const q=(el.search?.value||'').trim().toLocaleLowerCase(),year=el.year?.value||'all';
  const filtered=issues.filter(x=>(year==='all'||x.date.slice(0,4)===year)&&[x.title,x.summary,x.date,...x.topics].join(' ').toLocaleLowerCase().includes(q));
  el.list.replaceChildren();
  if(filtered.length)filtered.forEach(x=>el.list.appendChild(card(x)));
  else{const empty=document.createElement('div');empty.className='newsletter-empty-state';empty.textContent='No editions match those filters. Try another topic or year.';el.list.appendChild(empty);}
  el.count.textContent=String(issues.length);el.status.textContent='Showing '+filtered.length+' of '+issues.length+' published '+(issues.length===1?'edition.':'editions.');
 }
 function years(){
  const values=[...new Set(issues.map(x=>x.date.slice(0,4)))].sort().reverse();el.year.replaceChildren();
  const all=document.createElement('option');all.value='all';all.textContent='All years';el.year.appendChild(all);
  values.forEach(y=>{const opt=document.createElement('option');opt.value=y;opt.textContent=y;el.year.appendChild(opt);});
 }
 function load(){
  fetch('issues.json',{cache:'no-cache',credentials:'same-origin'}).then(r=>{if(!r.ok)throw new Error('Archive unavailable');return r.json();})
  .then(data=>{
   if(!data||data.schemaVersion!==1||!Array.isArray(data.issues))throw new Error('Invalid archive data');
   const seen=new Set();issues=data.issues.map(validate).filter(Boolean).filter(x=>{if(seen.has(x.date))return false;seen.add(x.date);return true;}).sort((a,b)=>b.date.localeCompare(a.date));
   if(issues.length)renderLatest(issues[0]);years();render();
  }).catch(()=>{el.status.textContent='The archive index is temporarily unavailable. The latest issue link remains available above.';});
 }
 function theme(){
  const root=document.documentElement,button=document.getElementById('dark-mode-toggle'),icon=document.getElementById('dark-icon');if(!button||!icon)return;
  function apply(value){const current=value==='dark'?'dark':'light';root.setAttribute('data-theme',current);icon.className=current==='dark'?'bi bi-sun-fill':'bi bi-moon-stars-fill';try{localStorage.setItem('theme',current);}catch(_){}}
  let saved='light';try{saved=localStorage.getItem('theme')||'light';}catch(_){}apply(saved);button.addEventListener('click',()=>apply(root.getAttribute('data-theme')==='dark'?'light':'dark'));
 }
 function analytics(){
  window.addEventListener('load',()=>window.setTimeout(()=>{
   if(document.querySelector('script[data-bsba-analytics]'))return;
   const s=document.createElement('script');s.async=true;s.dataset.bsbaAnalytics='true';s.src='https://www.googletagmanager.com/gtag/js?id=G-8JMS98M7C7';
   s.onload=()=>{window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments);};window.gtag('js',new Date());window.gtag('config','G-8JMS98M7C7');window.gtag('event','newsletter_archive_view',{page_path:location.pathname});};
   document.head.appendChild(s);
  },1500));
 }
 el.search?.addEventListener('input',render);el.year?.addEventListener('change',render);theme();analytics();load();
})();