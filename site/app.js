"use strict";
const $ = id => document.getElementById(id);
const topics = ["Energy", "Statistics", "Embedded Systems", "Nuclear Physics", "Information Theory",
  "Game Theory", "Economics", "Mathematics", "Electrical Engineering", "Mathematical Analysis",
  "Linear Algebra", "Mechanics", "Thermodynamics", "Control Systems", "Signal Processing"];
const difficulties = ["Easy", "Medium", "Hard", "Very difficult"];
const colors = ["#12a276", "#f1a31c", "#f36839", "#cc3e84"];
const symbols = ["energy","stats","chip","atom","signal","game","economy","math","circuit","analysis","matrix","gear","heat","control","wave"];
const paths = {
  library:"M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  source:"M2 8l10-5 10 5-10 5zM6 11v6q6 5 12 0v-6M22 8v8",
  bookmark:"M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1Z",
  progress:"M4 3v17h17M7 14l4-5 4 3 6-8M16 4h5v5",
  fire:"M12 2c1 5-5 7-4 11-2-1-2-3-2-4-6 7 0 13 6 13 8 0 11-9 6-15 0 3-1 4-2 4 1-4-1-7-4-9ZM12 14c-1 2-3 3-3 5a3 3 0 0 0 6 0c0-2-1-3-3-5Z",
  moon:"M20.8 14a9 9 0 0 1-11-11 9.1 9.1 0 1 0 11 11Z",
  sun:"M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
  calendar:"M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2M7 3v4m10-4v4M3 10h18",
  arrow:"M4 12h16m-6-6 6 6-6 6",back:"M20 12H4m6-6-6 6 6 6",
  shuffle:"M3 6h2c7 0 7 12 14 12h2m-4-4 4 4-4 4M3 18h2c2 0 3-1 5-3m4-6c2-2 3-3 5-3h2m-4-4 4 4-4 4",
  search:"M17 10.5a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 16l6 6",
  layers:"M2 7l10-5 10 5-10 5-10-5ZM2 12l10 5 10-5M2 17l10 5 10-5",
  bars:"M5 20v-5m7 5V9m7 11V4",
  status:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M8 12l3 3 5-6",
  game:"M12 7v4H5v4m7-4h7v4M2 15h6v6H2zM16 15h6v6h-6zM9 2h6v5H9z",
  economy:"M3 4v16h18M6 15l5-6 3 3 7-8M16 4h5v5",
  math:"M18 7V4H5l7 8-7 8h13v-3",
  circuit:"M2 12h4l2-5 3 10 3-10 3 10 2-5h3",
  analysis:"M3 18h18M6 21V3M2 15C15 15 14 4 21 4M12 20l7-15",
  matrix:"M6 3H3v18h3M18 3h3v18h-3M9 8h1m4 0h1M9 12h1m4 0h1M9 16h1m4 0h1",
  gear:"M3 17h18M12 17l-3 5h6zM5 3v9m-3-3 3 3 3-3M19 3v9m-3-3 3 3 3-3",
  heat:"M9 14V5a3 3 0 0 1 6 0v9a5 5 0 1 1-6 0ZM12 9v9m6-12h3m-3 4h2",
  control:"M8 5h8v8H8zM2 9h6m8 0h6M19 9v10H5V9m-2 5 2-3 2 3",
  wave:"M2 12q5-17 10 0t10 0M2 12h20",
  clock:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2",
  energy:"M14 2L4 14h7l-1 8 10-12h-7z",
  stats:"M3 21h18M4 17h3V9H4zM10.5 17h3V3h-3zM17 17h3v-5h-3z",
  chip:"M5 5h14v14H5ZM9 9h6v6H9ZM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3",
  atom:"M15 9C25 19 19 25 9 15S5-1 15 9ZM9 9C-1 19 5 25 15 15S19-1 9 9ZM12 12h.1",
  signal:"M2 12h4l3-9 5 18 3-9h5",
  external:"M6 18L18 6M8 6h10v10"
};
function icon(name) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns,'svg'), path = document.createElementNS(ns,'path');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.setAttribute('class','ico');
  svg.setAttribute('aria-hidden','true');
  path.setAttribute('d',paths[name]);
  svg.append(path);
  return svg;
}
function el(tag,cls,...children) {
  const node = document.createElement(tag);
  node.className = cls;
  node.append(...children);
  return node;
}
function action(cls,label,fn) {
  const node = el('button',cls,label);
  node.type='button';
  node.onclick=fn;
  return node;
}
function link(cls,text,href) {
  const a=el('a',cls,text);
  a.href=href;
  return a;
}
function resource(title,url) {
  const a=link('link',title,url.startsWith('https://') ? url : 'https://en.wikipedia.org/wiki/'+url);
  a.rel='noopener noreferrer';
  a.target='_blank';
  a.append(icon('external'));
  return a;
}
function read(key,backup) {
  try { return JSON.parse(localStorage.getItem('gym:'+key)) ?? backup; }
  catch { return backup; }
}
function write(key,value) {
  try { localStorage.setItem('gym:'+key,JSON.stringify(value)); }
  catch { $('message').textContent='Storage unavailable. Progress will last for this tab only.'; }
}
let dark=read('dark',false);
const saved=new Set(read('saved',[])), solved=new Map(read('solved',[])), days=new Set(read('days',[]));
let puzzles=[], weekly=[], page='library', visible=[];
function applyTheme() {
  document.documentElement.classList.toggle('dark',dark);
  $('theme').replaceChildren(icon(dark?'sun':'moon'));
  $('theme').setAttribute('aria-pressed',dark);
}
applyTheme();
$('theme').onclick=()=>{dark=!dark;applyTheme();write('dark',dark)};
document.querySelectorAll('[data-icon]').forEach(n=>n.prepend(icon(n.dataset.icon)));
for(const [id,values] of [['topic',topics],['level',difficulties]]) {
  const options=values.map((label,index)=>({label,index}));
  if(id==='topic') options.sort((a,b)=>a.label.localeCompare(b.label));
  options.forEach(({label,index})=>$(id).add(new Option(label,index)));
}
function dateKey(d) {return [d.getFullYear(),d.getMonth()+1,d.getDate()].join('-')}
function streak() {
  const d=new Date();
  let n=0;
  if(!days.has(dateKey(d))) d.setDate(d.getDate()-1);
  while(days.has(dateKey(d))) { n++;d.setDate(d.getDate()-1); }
  return n;
}
function updateTotals() {
  $('streak').querySelector('span').textContent=streak()+' day streak';
  const completed=weekly.filter(p=>solved.has(p.id)).length;
  $('total').textContent=completed+' of 7 solved';
  $('segments').replaceChildren(...weekly.map(p=>el('i',solved.has(p.id)?'done':'')));
  $('start').replaceChildren(completed===7?'Review challenge':completed?'Continue challenge':'Start challenge',icon('arrow'));
  $('start').onclick=()=>openPuzzle(weekly.find(p=>!solved.has(p.id)) || weekly[0],'weekly');
}
function circuit(p) {
  const img=el('img','');
  img.src=p.id+'.svg';
  img.alt='';
  return el('div','diagram',img);
}
function topic(p) {return el('span','topic',icon(symbols[p.topic]),topics[p.topic])}
function rating(p) {
  const bars=el('span','difficulty');
  bars.style.setProperty('--rating',colors[p.level]);
  for(let i=0;i<4;i++) bars.append(el('i',i<=p.level?'on':''));
  return el('span','rating',bars,difficulties[p.level]);
}
function duration(p) { return el('span','duration',icon('clock'),[5,10,15,25][p.level]+' min'); }
function meta(p) {
  const row=el('div','meta',rating(p),el('b',''),duration(p));
  if(solved.has(p.id)) row.append(el('span','solved',icon('status'),'Solved'));
  return row;
}
function bookmark(p) {
  const b=action('bookmark',icon('bookmark'),()=>{
    if(saved.has(p.id))saved.delete(p.id);else saved.add(p.id);
    write('saved',[...saved]);
    if(page==='saved') renderCards(); else update();
  });
  function update() {
    b.title=saved.has(p.id)?'Remove bookmark':'Save puzzle';
    b.setAttribute('aria-label',b.title+' · '+p.title);
    b.setAttribute('aria-pressed',saved.has(p.id));
  }
  update();
  return b;
}
const filters=['topic','level','status','source','query'];
const provider=p=>p.source?.name || (p.source?'Live data':'Originals');
function credit(p) {
  const s=p.source;
  if(Array.isArray(s)) return resource('Source data · '+s[0],s[1]);
  const isModel=s.name==='ModEL', worksheet=p.unit==='worksheet';
  const by=isModel?'CC BY 4.0':'CC BY-NC-SA 4.0';
  const license='https://creativecommons.org/licenses/'+(isModel?'by':'by-nc-sa')+'/4.0/';
  const fullName=s.name==='MIT OCW'?'MIT OpenCourseWare':isModel?'Modular Electronics Learning Project':s.name;
  const box=el('div','attribution',el('strong','',worksheet?'Course material':'Adapted exercise'),
    resource(fullName,s.link),el('p','small',s.where),el('p','small',s.credit));
  if(!worksheet)box.append(resource(by,license));
  return box;
}
function clearFilters() { filters.forEach(k=>$(k).value='');renderCards(); }
function renderCards() {
  const q=$('query').value.trim().toLowerCase();
  const status=$('status').value;
  for(const k of filters) $(k).classList.toggle('selected',!!$(k).value);
  visible=puzzles.filter(p=>
    (page!=='saved'||saved.has(p.id)) &&
    ['topic','level'].every(k=>$(k).value==='' || p[k]===Number($(k).value)) &&
    (!$('source').value || provider(p)===$('source').value) &&
    (!status||solved.has(p.id)===(status==='Solved')) &&
    [p.title,p.concept,topics[p.topic],p.question,provider(p),p.source?.credit||p.source?.[0]||"",p.unit==='proof'?'proof':'',p.topic===8?'circuit analysis circuits':''].join(' ').toLowerCase().includes(q));
  $('count').textContent=visible.length;
  $('random').disabled=!visible.length;
  $('cards').replaceChildren(...visible.map(p=>{
    const title=link('',p.title.split(' · ').filter(v=>!/^\d+ [A-Z][a-z]+ \d{4}$/.test(v)).join(' · '),'#'+page+'/'+p.id);
    const label=el('h3','',title);
    if(p.unit==='proof'||p.unit==='worksheet')label.append(el('span','proofBadge',p.unit==='proof'?'Proof':'PDF'));
    if(solved.has(p.id)){
      const done=el('span','solved',icon('status'));
      done.title='Solved';
      done.setAttribute('aria-label','Solved');
      label.append(done);
    }
    const id=weekly.indexOf(p);
    const name=el('div','name',label);
    if(p.source){
      const publisher=p.source.name || p.source[0];
      name.append(el('span','byline',id>=0?'This week · '+publisher:publisher+' · '+p.id.slice(0,10)));
    }
    return el('article','card t'+p.topic,el('span','subjectIcon',icon(symbols[p.topic])),
      name,el('span','subjectName',topics[p.topic]),rating(p),duration(p),bookmark(p));
  }));
  $('empty').hidden=visible.length>0;
  const blank=page==='saved' && !saved.size;
  $('empty').replaceChildren(el('p','',blank?'Use the bookmark on a puzzle to save it here.':'No puzzles match these filters.'),
    blank?link('secondary','Browse library','#library'):action('secondary','Clear filters',clearFilters));
}
function openPuzzle(p,from) {location.hash=from+'/'+p.id}
function random(pool,from) {
  if(!pool.length) return;
  openPuzzle(pool[Math.floor(Math.random()*pool.length)],from);
}
$('random').onclick=()=>random(visible,page);
filters.forEach(k=>$(k).oninput=renderCards);
document.addEventListener('keydown',e=>{
  if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!$('catalog').hidden&&!['INPUT','TEXTAREA'].includes(e.target.tagName)){
    e.preventDefault();$('query').focus();
  }
});
function progress() {
  const stat=(value,label)=>el('div','stat',el('strong','',String(value)),label);
  const panel=el('div','panel',el('h2','','Solved by subject'));
  topics.forEach((label,i)=>{
    const set=puzzles.filter(p=>p.topic===i);
    panel.append(el('div','row t'+i,topic(set[0]),set.filter(p=>solved.has(p.id)).length+' / '+set.length));
  });
  $('progress').replaceChildren(el('h1','','Your progress'),el('p','','Saved in this browser. Solve a puzzle each day to keep your streak.'),
    el('div','stats',stat(solved.size,'Puzzles solved'),stat(streak(),'Day streak'),stat(saved.size,'Saved puzzles')),panel,
    el('div','actions',link('primary','Back to library','#library'),action('secondary','Review solved',()=>{
      clearFilters();$('status').value='Solved';location.hash='library';
    })));
}
function disclosure(label,child) {return el('details','',el('summary','',label),child)}
function exercise(p,from) {
  const weeklyMode=from==='weekly';
  const index=weekly.indexOf(p);
  const back=link('back',icon('back'),from==='saved'?'#saved':'#library');
  back.append(from==='saved'?'Saved puzzles':'Puzzle library');
  const head=el('div','row',topic(p),bookmark(p));
  const panel=el('div','panel',el('h2','',weeklyMode?'Weekly challenge · '+(index+1)+' of 7':p.unit==='proof'?'Proof exercise':'Problem'),el('p','',p.question));
  const info=meta(p);
  function markSolved() {
    if(solved.has(p.id))return;
    solved.set(p.id,dateKey(new Date()));days.add(dateKey(new Date()));
    write('solved',[...solved]);write('days',[...days]);
    updateTotals();info.replaceChildren(...meta(p).childNodes);
  }
  if(['p32','p33','p34','p35'].includes(p.id))panel.append(circuit(p));
  const worksheet=p.unit==='worksheet';
  if(worksheet)panel.append(resource('Open original problem (PDF)',p.source.link));
  if(p.unit==='proof'||worksheet){
    const draft=el('textarea','');
    draft.placeholder=worksheet?'Write your solution here…':'Write your proof here…';
    draft.setAttribute('aria-label',worksheet?'Your solution':'Your proof');
    draft.maxLength=6000;
    draft.value=read('draft:'+p.id,'');
    draft.oninput=()=>write('draft:'+p.id,draft.value);
    const compare=el('div','',el('ol','',...p.steps.split('|').map(s=>el('li','',s))));
    if(worksheet)compare.append(resource('Open official solution (PDF)',p.source.solution));
    const confirm=action('primary','Mark as solved',()=>{
      if(!draft.value.trim()){draft.focus();return;}
      markSolved();confirm.textContent='Solved';confirm.disabled=true;
    });
    confirm.disabled=solved.has(p.id);
    if(confirm.disabled)confirm.textContent='Solved';
    compare.append(el('p','small','Check each step of your reasoning before marking this exercise as solved.'),confirm);
    panel.append(draft,el('p','small','Self-graded. Your draft stays in this browser.'),disclosure('Hint',el('p','',p.hint)),disclosure(worksheet?'Compare with the official solution':'Compare with a proof',compare));
  }else{
    const form=el('form',''), input=el('input','');
    input.type='text';input.placeholder='Your answer';input.maxLength=40;input.required=true;
    input.setAttribute('aria-label','Answer in '+p.unit);
    const check=el('button','primary','Check answer'),feedback=el('div','');
    feedback.id='feedback';feedback.setAttribute('role','status');
    const exact=['weeks','pairs','dimensions','boards','routes','modules','packets','bits required','bytes','records','entries','counts'].includes(p.unit);
    form.append(el('div','checkForm',el('label','',input,p.unit),check),
      el('div','small',exact?'Enter a whole number.':'Enter a number within 1% of the answer.'),feedback);
    const value=exact ? String(p.answer) : String(Number(p.answer.toPrecision(7)));
    if(solved.has(p.id)) feedback.textContent='Previously solved. Try it again any time.';
    form.onsubmit=e=>{
      e.preventDefault();
      const raw=input.value.trim().replace(',','.');
      if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(raw) || !Number.isFinite(Number(raw))) {
        feedback.textContent='Enter a number without units.';return;
      }
      if(Math.abs(Number(raw)-p.answer)>(exact?0:Math.abs(p.answer)*.01)){
        feedback.textContent='Try again. Check your units or open the hint below.';return;
      }
      feedback.textContent='Correct! '+value+' '+p.unit+'.';
      if(!solved.has(p.id)){
        markSolved();
        if(weeklyMode&&weekly.every(x=>solved.has(x.id))) feedback.append(' Weekly challenge complete!');
      }
    };
    const steps=el('ol','',...p.steps.split('|').map(step=>el('li','',step)));
    panel.append(form,disclosure('Hint',el('p','',p.hint)),disclosure('Worked solution',el('div','',steps,el('strong','',value+' '+p.unit))));
  }
  const tools=el('div','tools',el('h2','',p.unit==='proof'?'Concept & notation':'Concept & formula'),resource(p.concept,p.url),disclosure(p.unit==='proof'?'Show notation':'Show formula',el('div','formula',p.formula)));
  if(p.source)tools.append(credit(p));
  const side=el('aside','panel',tools);
  const pool=from==='saved'?puzzles.filter(x=>saved.has(x.id)):visible.includes(p)?visible:puzzles;
  const next=weeklyMode? action('primary',index===6?'Finish set':'Next puzzle',()=>{
    if(index<6) openPuzzle(weekly[index+1],'weekly');
    else if(weekly.some(x=>!solved.has(x.id)))openPuzzle(weekly.find(x=>!solved.has(x.id)),'weekly');
    else location.hash='progress';
  }):action('primary','Random puzzle',()=>random(pool.filter(x=>x!==p),from));
  if(!weeklyMode&&pool.length<2)next.hidden=true;
  next.append(icon(weeklyMode?'arrow':'shuffle'));
  const previous=weeklyMode&&index>0?action('secondary','Previous',()=>openPuzzle(weekly[index-1],'weekly')):el('span','');
  $('exercise').className='exercise t'+p.topic;
  $('exercise').replaceChildren(back,head,el('h1','',p.title),info,el('div','layout',panel,side),el('div','actions',previous,next));
}
function render() {
  const [route,id]=location.hash.slice(1).split('/');
  const p=puzzles.find(x=>x.id===id);
  const from=['saved','progress','library','weekly'].includes(route)?route:'library';
  const section=from==='weekly'?'library':from;
  if((page==='saved'&&section==='library'&&!p)||(section==='saved'&&page!=='saved'&&!p))clearFilters();
  page=p?'exercise':section;
  document.title=(p?p.title:page==='library'?'Puzzle library':page==='saved'?'Saved puzzles':'Progress')+' · Engineering Gym';
  document.querySelectorAll('nav a').forEach(a=>{
    if(a.hash==='#'+section)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
  });
  $('catalog').hidden=!['library','saved'].includes(page);
  $('hero').hidden=page!=='library';
  $('exercise').hidden=!p;
  $('progress').hidden=page!=='progress';
  updateTotals();
  if(p) exercise(p,from==='weekly'&&!weekly.includes(p)?'library':from);
  else if(page==='progress')progress();
  else {
    $('heading').textContent=page==='saved'?'Saved puzzles':'Puzzle library';
    renderCards();
  }
  window.scrollTo(0,0);
}
async function init(){
  const [seed,sets]=await Promise.all(['seed','weeks'].map(async name=>{
    const response=await fetch(name+'.json',{cache:'no-cache'});
    if(!response.ok)throw Error(name);
    return response.json();
  }));
  function parse(id,[title,topic,level,question,answer,unit,hint,formula,steps,concept,url,source]) {
    return {id,title,topic,level,question,answer,unit,hint,formula,steps,concept,url,source};
  }
  const dates=Object.keys(sets).sort().reverse();
  // Preserve IDs when a source exercise replaces an original data problem.
  const archive=dates.map(date=>sets[date].map((row,i)=>parse(date+(row[11]?.key?'-s':'-')+i,row)));
  weekly=archive[0];
  const base=seed.map((row,i)=>parse(row[12] || 'p'+i,row));
  // Interleave subjects while retaining stable IDs from the original library.
  puzzles=[...archive.flat(),...base.slice(0,5)];
  for(let level=0;level<4;level++){
    puzzles.push(...base.slice(20).filter(p=>p.level===level));
    if(level<3)puzzles.push(...base.slice((level+1)*5,(level+2)*5));
  }

  const weekDate=new Date(dates[0]+'T00:00:00Z');
  const fmt=d=>d.toLocaleDateString('en-US',{month:'short',day:'numeric',timeZone:'UTC'});
  $('dates').textContent=fmt(weekDate)+' – '+fmt(new Date(+weekDate+6*86400000));
  $('message').textContent='';
  window.addEventListener('hashchange',render);
  render();
}
init().catch(()=>{ $('message').replaceChildren('Puzzles couldn’t load. ',action('secondary','Retry',()=>location.reload())); });
