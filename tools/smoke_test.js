// Headless check: seeds the sample N2O line, prints the fitting count and the pressure profile, runs the tour.
// npm i jsdom, then from app/:  node ../tools/smoke_test.js [regulator set bar(g)] [conditions JSON]
const {JSDOM}=require('jsdom'); const fs=require('fs');
const html=fs.readFileSync('index.html','utf8');
const P14={f:'NPT',s:'1/4',g:'F'};
const L=[{t:'fixed',sym:'cyl',branch:false,type:'tank',n:'N₂O cylinder',in:null,out:{f:'DIN',s:'No. 11',g:'M'},id:1},
{t:'fixed',sym:'reg',branch:false,type:'reg',n:'GCE DruvaPUR two-stage regulator',tube:true,in:{f:'DIN',s:'No. 11',g:'F'},out:{f:'TF',s:'6 mm',g:'F'},id:2,setP:+process.argv[2]||3},
{id:3,type:'relief',t:'pick',kind:'relief',sym:'relief',n:'Relief valve (Swagelok)',branch:true,flt:{win:'RL'},part:null},
{id:4,type:'filter',t:'pick',kind:'filter',sym:'filter',n:'Filter (Swagelok)',branch:false,flt:{micron:2},part:null},
{t:'fixed',sym:'mfc',branch:false,type:'mfc',n:'Alicat MC-20SCCM',in:{f:'NPT',s:'1/8',g:'F'},out:{f:'NPT',s:'1/8',g:'F'},id:5,dpMin:0.5},
{id:6,type:'ball',t:'pick',kind:'ball',sym:'valve',n:'Shut-off valve (Swagelok)',branch:false,flt:{},part:null,tube:true},
{t:'fixed',sym:'wall',branch:false,type:'ft',n:'Chamber feedthrough (6 mm)',in:{f:'TF',s:'6 mm',g:'F'},out:null,id:7}];
const dom=new JSDOM(html,{url:'https://x.test/',runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){
  w.fetch=async u=>({json:async()=>JSON.parse(fs.readFileSync('catalog.json','utf8'))});
  w.ResizeObserver=class{observe(){}}; w.matchMedia=()=>({matches:false}); w.HTMLElement.prototype.scrollIntoView=function(){};
  w.localStorage.setItem('glf-line2',JSON.stringify(L)); w.localStorage.setItem('glf-tab','builder');
  if(process.argv[3])w.localStorage.setItem('glf-cond',process.argv[3]);
  w.addEventListener('error',e=>console.log('ERR',e.message));
}});
const w=dom.window;
setTimeout(()=>{
  const d=w.document;
  console.log('KPI:',d.querySelector('#kpi').textContent.replace(/\s+/g,' '));
  console.log('PRES:',d.querySelector('#pres').innerText||d.querySelector('#pres').textContent.replace(/\s+/g,' '));
  console.log('chart',d.querySelector('#pchart').innerHTML.length);
  // tour
  d.querySelector('[data-tour="0"]').click();
  setTimeout(()=>{ console.log('tour', !!d.querySelector('#tour'), d.querySelector('#tour .bub h3').textContent);
    for(let i=0;i<12;i++) d.querySelector('#tour [data-t=next]').click();
    console.log('after tour', !!d.querySelector('#tour'), d.querySelectorAll('#list .comp').length, w.localStorage.getItem('glf-line2').length);
  },300);
},2500);
