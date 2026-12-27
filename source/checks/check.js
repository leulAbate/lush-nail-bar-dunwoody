const p=require('puppeteer-core');const URL=process.argv[2];
(async()=>{
const run=async(name,w,h,rm)=>{const b=await p.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:'new'});const g=await b.newPage();await g.setViewport({width:w,height:h,deviceScaleFactor:name=='mobile'?2:1,isMobile:name=='mobile',hasTouch:name=='mobile'});
const bad=[];g.on('response',r=>{if(r.status()>=400)bad.push(r.status()+' '+r.url())});g.on('pageerror',e=>bad.push('JS '+e.message));g.on('console',m=>m.type()=='error'&&bad.push('console '+m.text()));
if(rm)await g.emulateMediaFeatures([{name:'prefers-reduced-motion',value:'reduce'}]);
await g.goto(URL,{waitUntil:'load'});await new Promise(r=>setTimeout(r,3000));
const vid=()=>g.evaluate(()=>{const v=document.querySelector('video');return{src:v.currentSrc.split('/').pop(),t:+v.currentTime.toFixed(2),w:v.videoWidth,h:v.videoHeight,dur:v.duration,muted:v.muted,loop:v.loop,paused:v.paused,poster:v.poster.split('/').pop(),shown:v.classList.contains('on')}});
const v1=await vid();
await g.evaluate(()=>{document.documentElement.style.scrollBehavior='auto';scrollTo(0,300)});await new Promise(r=>setTimeout(r,1500));
const par=await g.evaluate(()=>[...document.querySelectorAll('.hero [data-speed]')].map(e=>(e.className||'img')+': '+(e.style.transform||'none')));
await g.evaluate(()=>scrollTo(0,0));await new Promise(r=>setTimeout(r,4500));const v2=await vid();
const ov=await g.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);
const over=[];for(let y=0;y<await g.evaluate(()=>document.body.scrollHeight);y+=Math.round(h*.45)){await g.evaluate(y=>scrollTo(0,y),y);await new Promise(r=>setTimeout(r,350));
 over.push(...await g.evaluate(()=>{const o=[];const R=e=>e.getBoundingClientRect();document.querySelectorAll('.fl').forEach(f=>{const a=R(f);if(a.bottom<0||a.top>innerHeight)return;document.querySelectorAll('h1,h2,h3,p,blockquote,figcaption,.btn').forEach(t=>{const n=document.createRange();n.selectNodeContents(t);for(const c of n.getClientRects()){if(c.width&&a.left+a.width*.15<c.right&&a.right-a.width*.15>c.left&&a.top+a.height*.12<c.bottom&&a.bottom-a.height*.12>c.top){o.push(f.className+' over "'+t.textContent.slice(0,24)+'"');break}}})});return o}))}
console.log('\n=='+name+(rm?' reduced-motion':''),JSON.stringify({v1,t2:v2.t,par,ov,bad,over:[...new Set(over)]},null,1));
if(name=='desktop'&&!rm){const L=await g.evaluate(()=>[...new Set([...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')))]);console.log(L.join('\n'));const miss=await g.evaluate(()=>[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.querySelector(a.getAttribute('href'))).length);console.log('broken anchors',miss)}
await b.close()};
await Promise.all([run('desktop',1440,900),run('mobile',390,844),run('desktop',1440,900,true)]);})()
