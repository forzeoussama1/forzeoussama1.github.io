(function(){
var d=document,H=d.documentElement.dataset,API=H.api||'',q=new URLSearchParams(location.search);
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return [].slice.call((c||d).querySelectorAll(s))}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function nf(n){return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0')}
function read(id){var x=d.getElementById(id);return x?JSON.parse(x.textContent):null}
function fill(s,o){return s.replace(/\{(\w)\}/g,function(m,k){return o[k]===undefined?m:o[k]})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return '&#'+c.charCodeAt(0)+';'})}

// count visits per Reel (?r=...) and clicks per shop
function send(path,o){if(!API)return;try{var b=JSON.stringify(o);if(navigator.sendBeacon)navigator.sendBeacon(API+path,new Blob([b],{type:'text/plain'}));else fetch(API+path,{method:'POST',body:b,keepalive:true})}catch(e){}}
var tag=q.get('r')||q.get('utm_campaign')||'';
if(tag){ls('sm_tag',tag);send('/visit',{r:tag})}else tag=ls('sm_tag')||'';
d.addEventListener('click',function(e){var a=e.target.closest('a[data-shop]');if(a)send('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag})});

// home: budget, answer, list
var D=read('data');
if(D){
 var bud=+$('.bud [aria-pressed=true]').dataset.b,f='',all=false,L=$$('.rows li'),ol=$('.rows'),more=$('.more'),stop=d.createElement('li');stop.className='stop';
 var list=function(){var n=0,cut=null;L.forEach(function(x){
   var on=f?(' '+x.dataset.f+' ').indexOf(' '+f+' ')>-1:all||x.hasAttribute('data-t');x.hidden=!on;
   var over=+x.dataset.p>bud;x.classList.toggle('over',over);if(on){n++;if(over&&!cut)cut=x}});
  if(cut){stop.innerHTML=D.t.stop+': <bdi>'+nf(bud)+' DH</bdi>';ol.insertBefore(stop,cut)}else if(stop.parentNode)stop.remove();
  $('#ls').innerHTML=all||f?'<bdi>'+n+' souris</bdi>':D.t.sub;more.hidden=!!f;more.innerHTML=all?D.t.less:D.t.all};
 var set=function(b,keep){if(!D.a[b])return;bud=+b;$$('.bud button').forEach(function(x){x.setAttribute('aria-pressed',+x.dataset.b===bud)});$('#ans .in').innerHTML=D.a[b];list();if(!keep){ls('sm_bud',b);if(q.get('b'))try{history.replaceState(null,'',location.pathname+location.hash)}catch(e){}}};
 $('.bud').addEventListener('click',function(e){var b=e.target.closest('button');if(b)set(b.dataset.b)});
 $('#ans').addEventListener('click',function(e){var b=e.target.closest('[data-up]');if(b)set(b.dataset.up)});
 $('.flt').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;f=b.dataset.f;$$('.flt button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});list()});
 more.addEventListener('click',function(){all=!all;list();if(!all)$('#list').scrollIntoView()});
 var s=q.get('b')||ls('sm_bud');if(s&&D.a[s])set(s,true);else list();
}

// shops: only those with a store in the chosen city
var city=$('#city');
if(city){var go=function(){var c=city.value,n=0;$$('.sl li').forEach(function(x){var on=!c||(' '+x.dataset.city+' ').indexOf(' '+c+' ')>-1;x.hidden=!on;if(on)n++});$('.none').hidden=n>0;ls('sm_city',c)};
 var c0=ls('sm_city');if(c0)city.value=c0;if(city.selectedIndex<0)city.value='';city.addEventListener('change',go);go()}

// is this price good?
var X=read('pdata');
if(X){var pm=$('#pm'),pp=$('#pp'),pr=$('#pr'),m0=q.get('m');if(m0&&X.m[m0])pm.value=m0;
 var chk=function(){var v=+pp.value,m=X.m[pm.value];pr.hidden=!(v>0);if(!(v>0))return;
  pr.innerHTML=fill(v<m[0]*.7?X.low:v<=m[0]*1.03?X.ok:X.high,{m:nf(m[0]),s:'<bdi>'+esc(m[1])+'</bdi>',x:nf(v-m[0])})};
 pm.addEventListener('change',chk);pp.addEventListener('input',chk);chk()}

// eDPI
var E=read('edata');
if(E){var eg=$('#eg'),ed=$('#ed'),es=$('#es'),R={v:[240,320],c:[704,960]};
 var dp=function(){var v=Math.round((+ed.value||0)*(+es.value.replace(',','.')||0)),r=R[eg.value];$('#er').hidden=!v;$('#er').innerHTML=fill(v<r[0]?E.lo:v>r[1]?E.hi:E.ok,{e:nf(v),a:r[0],b:r[1]})};
 eg.addEventListener('change',function(){es.value=eg.value==='c'?'1':'0,35';dp()});ed.addEventListener('input',dp);es.addEventListener('input',dp);dp()}

// stats
var sf=$('#sf');
if(sf){var k=$('#sk'),o=$('#so');k.value=ls('sm_key')||'';
 var tb=function(h,r,a){return '<h2>'+h+'</h2><dl>'+(r.length?r.map(function(x){return '<div><dt><bdi>'+esc(x[a]||'-')+'</bdi></dt><dd>'+x.n+'</dd></div>'}).join(''):'<div><dt>والو باقي</dt></div>')+'</dl>'};
 var st=function(e){if(e)e.preventDefault();ls('sm_key',k.value);fetch(API+'/stats?key='+encodeURIComponent(k.value)).then(function(r){return r.json()}).then(function(s){
  if(s.error){o.textContent='key ماشي هي هاديك';return}
  o.innerHTML=tb('les clics على كل souris',s.clicksByProduct,'p')+tb('les clics على كل محل',s.clicksByShop,'s')+tb('شكون دخل من كل Reel',s.visitsByTag,'r')+tb('les clics من كل Reel',s.clicksByTag,'r')+tb('les clics كل نهار',s.clicksByDay,'day')}).catch(function(){o.textContent='ما خدماتش، عاود من بعد'})};
 sf.addEventListener('submit',st);if(k.value)st()}

if('serviceWorker' in navigator)addEventListener('load',function(){navigator.serviceWorker.register((H.root||'')+'sw.js').catch(function(){})});
})();
