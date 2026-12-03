const {JSDOM}=require('jsdom'); const fs=require('fs');
const html=fs.readFileSync('index.html','utf8');
const dom=new JSDOM(html,{url:'https://x.test/',runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){
  w.fetch=async u=>({json:async()=>JSON.parse(fs.readFileSync('catalog.json','utf8'))});
  w.ResizeObserver=class{observe(){}};
}});
const w=dom.window;
setTimeout(()=>{
  const d=w.document;
  console.log('KPI:',d.querySelector('#kpi').textContent.replace(/\s+/g,' '));
  console.log('META:',d.querySelector('#meta').textContent);
  console.log(d.querySelector('#bom').textContent.replace(/\s+/g,' ').slice(0,3000));
  fs.writeFileSync('svg.html','<html><body style="background:#fff">'+d.querySelector('#fig').outerHTML+'</body></html>');
},3000);
