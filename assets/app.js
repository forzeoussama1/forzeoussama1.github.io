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

// home: search, filters, and the pick for the chosen budget
var D=read('data');
if(D){
 var K=['max','h','w','u','b'],S={max:'',h:'',w:'',u:'',b:'',q:''},L=$$('#list li'),ol=$('#list'),big=d.createElement('li'),inp=$('#q');big.className='feat';
 try{var o0=JSON.parse(sessionStorage.getItem('sm_f')||'{}');K.concat('q').forEach(function(k){if(typeof o0[k]==='string')S[k]=o0[k]})}catch(e){}
 if(q.has('b')||q.has('q')){S={max:q.get('b')||'',h:'',w:'',u:'',b:'',q:q.get('q')||''}}
 if(S.max&&!D.p[S.max])S.max='';
 var ok=function(x,noBud){var a=x.dataset,w=S.q.trim().toLowerCase().split(/\s+/);
  return (noBud||!S.max||+a.p<=+S.max)&&(!S.w||a.w===S.w)&&(!S.b||a.b===S.b)&&(!S.u||(' '+a.u+' ').indexOf(' '+S.u+' ')>-1)&&(!S.h||(' '+a.h+' ').indexOf(' '+S.h+' ')>-1)&&w.every(function(t){return a.n.indexOf(t)>-1})};
 var row=function(){var v=L.filter(function(x){x.classList.remove('solo');return !x.hidden}),c=getComputedStyle(ol).gridTemplateColumns.split(' ').length;if(v.length%c===1)v[v.length-1].classList.add('solo')};
 addEventListener('resize',row);
 var run=function(){var n=0,pick=S.max&&!S.q?D.p[S.max]:'',on=false;
  L.forEach(function(x){var y=ok(x),me=y&&x.dataset.k===pick;if(me)on=true;x.hidden=!y||me;if(y)n++});
  if(on){if(big.dataset.m!==S.max){big.innerHTML=D.f[S.max];big.dataset.m=S.max}ol.insertBefore(big,ol.firstChild)}else if(big.parentNode)big.remove();
  $('#n').innerHTML=n===1?D.n1:fill(D.n,{n:n});$('#n').hidden=!n;ol.hidden=!n;$('.none').hidden=n>0;
  K.forEach(function(k){$$('button[data-'+k+']').forEach(function(x){x.setAttribute('aria-pressed',x.dataset[k]===S[k])});$$('select[data-s='+k+']').forEach(function(x){x.value=S[k];x.classList.toggle('on',!!S[k])})});$('#hw').hidden=!S.h;
  row();if(inp.value!==S.q)inp.value=S.q;try{sessionStorage.setItem('sm_f',JSON.stringify(S))}catch(e){}};
 var set=function(k,v){S[k]=v;run();if(q.has('b')||q.has('q'))try{history.replaceState(null,'',location.pathname);q=new URLSearchParams()}catch(e){}};
 d.addEventListener('click',function(e){var x=e.target.closest('.g button,.chips button');if(x)K.forEach(function(k){if(k in x.dataset)set(k,x.dataset[k])});
  if(x&&x.closest('.chips')){var c=x.closest('.chips'),r=x.getBoundingClientRect(),R=c.getBoundingClientRect();c.scrollBy({left:r.left+r.width/2-R.left-R.width/2,behavior:'smooth'});var y=$('.hd').getBoundingClientRect().top;if(y<0)scrollTo(0,scrollY+$('.cols').getBoundingClientRect().top)}
  if(e.target.closest('.reset')){S={max:'',h:'',w:'',u:'',b:'',q:''};run();scrollTo(0,0)}});
 $$('select[data-s]').forEach(function(x){x.addEventListener('change',function(){set(x.dataset.s,x.value)})});
 inp.addEventListener('input',function(){set('q',inp.value)});
 $('.se').addEventListener('submit',function(e){e.preventDefault();inp.blur()});
 run();var c1=$('.chips [aria-pressed=true]');if(S.max&&c1){var cc=$('.chips'),r1=c1.getBoundingClientRect(),r2=cc.getBoundingClientRect();cc.scrollLeft+=r1.left+r1.width/2-r2.left-r2.width/2}
}

// two mice side by side
var C=read('cdata');
if(C){var ca=$('#ca'),cb=$('#cb'),M=C.m,T=C.t,ok2=function(k){return M[k]?k:''};
 ca.value=ok2(q.get('a'))||C.d[0];cb.value=ok2(q.get('b'))||C.d.filter(function(k){return k!==ca.value})[0];if(cb.value===ca.value)cb.value=C.d.filter(function(k){return k!==ca.value})[0];
 var bd=function(x){return '<bdi>'+esc(x)+'</bdi>'},win=function(x,y,low){return !x||!y||x===y?0:(low?x<y:x>y)?1:2};
 var draw=function(){var a=M[ca.value],b=M[cb.value],K2=[ca.value,cb.value],say=[],lo,hi;
  if(a.p!==b.p){lo=a.p<b.p?a:b;hi=lo===a?b:a;say.push(fill(T.c_cheap,{n:bd(lo.n),x:nf(hi.p-lo.p)}))}else say.push(T.c_same);
  if(a.g&&b.g&&a.g!==b.g){var l2=a.g<b.g?a:b,h2=l2===a?b:a;if(l2===lo)say=[fill(T.c_both,{n:bd(l2.n),x:nf(hi.p-lo.p),g:h2.g-l2.g})];else say.push(fill(T.c_light,{n:bd(l2.n),x:h2.g-l2.g}))}
  var row=function(t,x,y,w){return '<tr><th scope="row">'+t+'</th><td'+(w===1?' class="w1"':'')+'>'+(x||T.c_none)+'</td><td'+(w===2?' class="w1"':'')+'>'+(y||T.c_none)+'</td></tr>'};
  $('#vs').innerHTML='<p class="res">'+say.join('. ')+'.</p><table><thead><tr><td></td>'+[a,b].map(function(m,i){return '<th scope="col"><a href="souris/'+K2[i]+'.html"><img src="assets/img/'+K2[i]+'.webp" alt="" width="640" height="640"><b dir="ltr">'+esc(m.n)+'</b></a></th>'}).join('')+'</tr></thead><tbody>'
   +row(T.c_price,'<strong dir="ltr">'+nf(a.p)+' DH</strong>','<strong dir="ltr">'+nf(b.p)+' DH</strong>',win(a.p,b.p,1))+row(T.c_shops,a.c,b.c,0)
   +C.o.map(function(o){var k=o[0],w=k==='الوزن'?win(a.g,b.g,1):k==='Polling rate'?win(a.h,b.h):k==='Batterie'?win(a.b,b.b):0;return row(o[1],a.r[k],b.r[k],w)}).join('')
   +row(T.verdict_h,a.v,b.v,0)+'</tbody><tfoot><tr><td></td>'+[a,b].map(function(m,i){return '<td><a class="go" href="'+esc(m.u)+'" target="_blank" rel="nofollow noopener" data-shop="'+esc(m.s)+'" data-p="'+K2[i]+'"><span>'+fill(T.cta,{s:bd(m.s)})+'</span></a><a class="all" href="souris/'+K2[i]+'.html">'+T.c_page+'</a></td>'}).join('')+'</tr></tfoot></table>'};
 var ch=function(e){if(ca.value===cb.value){var o=e.target===ca?cb:ca;o.value=e.target.dataset.old}ca.dataset.old=ca.value;cb.dataset.old=cb.value;draw();try{history.replaceState(null,'',location.pathname+'?a='+ca.value+'&b='+cb.value)}catch(x){}};
 ca.dataset.old=ca.value;cb.dataset.old=cb.value;ca.addEventListener('change',ch);cb.addEventListener('change',ch);draw()}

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
