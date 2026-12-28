(function(){
const d=document.documentElement,b=document.body,root=b.dataset.root||'',W=window.WORK||{parts:[],units:{},grouping:{singular:'Part'},unit:{singular:'Question',slug:'q'}};
const get=(k,x)=>{try{return localStorage.getItem(k)||x}catch(e){return x}},set=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
d.dataset.theme=get('catechism-theme',matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
let size=parseFloat(get('catechism-size','1.16'));
const apply=()=>d.style.setProperty('--size',size+'rem');apply();
document.addEventListener('click',e=>{const a=e.target.closest('[data-act]');if(!a)return;const x=a.dataset.act;
 if(x==='theme'){d.dataset.theme=d.dataset.theme==='dark'?'light':'dark';set('catechism-theme',d.dataset.theme)}
 if(x==='smaller'||x==='larger'){size=Math.min(1.6,Math.max(.95,size+(x==='larger'?.07:-.07)));set('catechism-size',size);apply()}});
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim();
const esc=s=>s.replace(/[<>&]/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;'}[c]));
function goUnit(n){const slug=W.units[String(n)];if(!slug)return false;location.href=root+slug+'.html#'+W.unit.slug+n;return true}
function goRef(q){q=q.trim();
 let m=q.match(new RegExp('^'+W.grouping.singular+'\\s+(\\d+)\\s*(?:[,.:]?\\s*(?:'+W.unit.slug+'(?:uestion)?\\.?\\s*)?(\\d+))?$','i'))
      ||q.match(/^(?:lesson|part|chapter|section)\s+(\d+)\s*(?:[,.:]?\s*(?:q(?:uestion)?\.?\s*)?(\d+))?$/i);
 if(m){const p=W.parts[+m[1]-1];if(!p)return false;
   if(m[2]){const n=+m[2];if(W.units[String(n)]===p.slug)return goUnit(n)}
   location.href=root+p.slug+'.html';return true}
 m=q.match(/^(?:q(?:uestion)?\.?\s*)?(\d+)$/i);
 if(m)return goUnit(+m[1]);
 return false}
document.querySelectorAll('form.ref').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const i=f.querySelector('input');if(!goRef(i.value)){i.setAttribute('aria-invalid','true');i.title='Try '+W.unit.slug.toUpperCase()+' 123, or '+W.grouping.singular+' 5';i.reportValidity&&i.focus()}}));
const ps=document.querySelector('#part-picker');
if(ps)ps.addEventListener('change',()=>location.href=root+ps.value);
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,textarea'))return;
 if(e.key==='ArrowLeft'){const a=document.querySelector('[rel=prev]');if(a)location.href=a.href}
 if(e.key==='ArrowRight'){const a=document.querySelector('[rel=next]');if(a)location.href=a.href}});
// Search page
const sf=document.querySelector('#search-form');
if(sf){const params=new URLSearchParams(location.search),q=params.get('q')||'';
 sf.q.value=q;const out=document.querySelector('#results');
 if(q){out.textContent='Searching…';fetch(root+'assets/search.json').then(r=>r.json()).then(rows=>{
  const terms=norm(q).split(' ').filter(Boolean),hits=[];
  for(const r of rows){const t=norm(r[4]+' '+r[5]);if(terms.every(x=>t.includes(x))){hits.push(r);if(hits.length>=200)break}}
  out.innerHTML='<p class="note">'+(hits.length===200?'First 200 results':hits.length+' result'+(hits.length===1?'':'s'))+' for “'+esc(q)+'”</p>'+hits.map(r=>{
   const snip=r[5].length>220?r[5].slice(0,220).trimEnd()+'…':r[5];
   return '<div class="result"><a href="'+root+r[0]+'.html#'+W.unit.slug+r[3]+'">'+esc(W.grouping.singular+' '+r[1]+' · '+W.unit.singular+' '+r[3])+'</a><div><b>'+esc(r[4])+'</b></div><div class="snip">'+esc(snip)+'</div></div>'}).join('');
 }).catch(()=>out.textContent='Search index could not be loaded. Serve the folder over HTTP rather than opening it as a file.');}}
})();

/* The house ribbon, from the estate kit (2026-12-28): estate.js injects the
   band into the placeholder below; estate.css carries its styling. The
   <noscript> fallback on the index/about pages is styled by the same sheet. */
(function(){
  if(!document.querySelector('link[href*="assets/estate/estate.css"]')){
    var l=document.createElement('link');l.rel='stylesheet';l.href='https://robertmcatee.net/assets/estate/estate.css';document.head.appendChild(l);
  }
  function add(){
    if(document.querySelector('.estate-ribbon,[data-estate-ribbon]'))return;
    var d=document.createElement('div');d.setAttribute('data-estate-ribbon','');d.setAttribute('data-font','georgia');
    document.body.insertBefore(d,document.body.firstChild);
    var s=document.createElement('script');s.src='https://robertmcatee.net/assets/estate/estate.js';document.head.appendChild(s);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();
})();
