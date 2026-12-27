(()=>{const d=document,$=s=>d.querySelector(s),rm=matchMedia('(prefers-reduced-motion:reduce)');
// hero film
const v=$('.film video'),b=$('.pause'),tall=matchMedia('(max-aspect-ratio:1/1)');let want=true;
function src(){const k=tall.matches?'tall':'wide';if(v.dataset.k===k)return;v.dataset.k=k;v.classList.remove('on');v.poster='assets/poster-'+k+'.webp';v.src='assets/hero-'+k+'.mp4';v.load()}
function play(){if(rm.matches&&!v.dataset.ok){v.pause();v.removeAttribute('autoplay');b.hidden=false;b.classList.add('off');b.setAttribute('aria-label','Play background video');return}
src();v.muted=true;v.play().catch(()=>{});b.hidden=false}
v.addEventListener('playing',()=>v.classList.add('on'));
b.onclick=()=>{if(v.paused){want=true;v.dataset.ok=1;src();v.play()}else{want=false;v.pause()}b.classList.toggle('off',!want);b.setAttribute('aria-label',(want?'Pause':'Play')+' background video')};
if(d.readyState==='complete')play();else addEventListener('load',play);
tall.addEventListener('change',()=>{if(v.dataset.k){src();if(want)v.play().catch(()=>{})}});
new IntersectionObserver(([e])=>{if(!v.dataset.k)return;e.isIntersecting&&want?v.play().catch(()=>{}):v.pause()}).observe($('.hero'));
// parallax: eased, transform only, on-screen layers only
const L=[...d.querySelectorAll('[data-speed]')].map(el=>({el,s:+el.dataset.speed,r:+(el.dataset.spin||0),c:null,on:false,hero:!!el.closest('.hero')}));
let y=scrollY,raf=0,vh=innerHeight,k=1;
function measure(){vh=innerHeight;k=innerWidth<800?.7:1;L.forEach(o=>{const p=(o.el.closest('.hero')||o.el.parentElement).getBoundingClientRect();o.c=o.hero?0:p.top+scrollY+p.height/2-vh/2});kick()}
function frame(){raf=0;const t=scrollY;y+=(t-y)*.14;if(Math.abs(t-y)<.3)y=t;
for(const o of L){if(!o.on)continue;const q=y-o.c;o.el.style.transform=`translate3d(0,${(-q*o.s*k).toFixed(1)}px,0)`+(o.r?` rotate(${(q/vh*o.r).toFixed(2)}deg)`:'')}
if(y!==t)kick()}
function kick(){if(!raf&&!rm.matches)raf=requestAnimationFrame(frame)}
const io=new IntersectionObserver(es=>{es.forEach(e=>L.forEach(o=>{if((o.el.closest('section')||o.el)===e.target){o.on=e.isIntersecting;o.el.style.willChange=o.on&&!rm.matches?'transform':'auto'}}));kick()},{rootMargin:'20%'});
new Set(L.map(o=>o.el.closest('section'))).forEach(s=>io.observe(s));
rm.addEventListener('change',()=>{if(rm.matches){L.forEach(o=>o.el.style.transform='');v.pause();b.classList.add('off')}else kick()});
const top=$('.top'),dock=$('.dock');function bar(){top.classList.toggle('solid',scrollY>vh*.75);dock.classList.toggle('up',scrollY>vh*.75)}
addEventListener('scroll',()=>{bar();kick()},{passive:true});addEventListener('resize',measure);addEventListener('load',measure);measure();bar();
// swatches
d.documentElement.classList.add('js');const sw=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');sw.unobserve(e.target)}}),{threshold:.15});d.querySelectorAll('.swatches li').forEach(e=>sw.observe(e));
// open now, in salon time
const f=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',weekday:'short',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).map(p=>[p.type,p.value]));
const wd=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'].indexOf(f.weekday),day=f.year+'-'+f.month+'-'+f.day,m=f.hour*60+ +f.minute;
const H={{HOURS_DATA}},h=H.special[day]||H.week[wd];
const c=n=>(n/60|0)%12+(n%60?':'+String(n%60).padStart(2,'0'):'')+(n<720?' AM':' PM');
$('#now').textContent=m<h[0]?'Opens at '+c(h[0]):m<h[1]?'Open until '+c(h[1]):'Closed now';
const r=$('tr[data-d="'+wd+'"]');r&&r.classList.add('today');const hol=$('#holiday');if(hol&&day>H.lastHoliday)hol.remove();
})();
