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
var tag=(q.get('r')||q.get('utm_campaign')||'').replace(/^@+/,''),mine=!!ls('sm_key');
if(tag){ls('sm_tag',tag);if(!mine)send('/visit',{r:tag})}else tag=ls('sm_tag')||'';
d.addEventListener('click',function(e){var a=e.target.closest('a[data-shop]');if(a&&!mine)send('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag})});
// count one visit when somebody arrives from outside: day, source, phone or computer. Nothing about the person,
// nothing stored on their device. The owner's own device (the one with the stats key) is never counted.
(function(){var n=(performance.getEntriesByType&&performance.getEntriesByType('navigation')[0]||{}).type,f=d.referrer,u=navigator.userAgent,s;
 if(mine||navigator.webdriver||d.getElementById('sf')||f.indexOf(location.origin)===0||(n&&n!=='navigate'))return;
 var h=(f.split('/')[2]||'').toLowerCase(),t=[['instagram',/Instagram/,/instagram/],['tiktok',/musical_ly|Bytedance/i,/tiktok/],['facebook',/FBAN|FBAV/,/facebook|fb\./],['youtube',0,/youtu/],['google',0,/google/],['discord',0,/discord/],['x',0,/^t\.co$|twitter|x\.com$/]];
 t.some(function(x){if((x[1]&&x[1].test(u))||x[2].test(h)){s=x[0];return true}});
 send('/visit',{r:'@'+new Date().toISOString().slice(0,10)+'.'+(s||(h?'other':'direct'))+'.'+(/Mobi|Android|iPhone|iPad/i.test(u)?'phone':'pc')})})();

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

// the owner's page
var sf=$('#sf');
if(sf){var k=$('#sk'),o=$('#so'),NM=read('names'),SR={instagram:'Instagram',youtube:'YouTube',google:'Google',facebook:'Facebook',tiktok:'TikTok',discord:'Discord',x:'X',direct:'مباشرة، ولا من WhatsApp',other:'مواقع أخرى'},DV={phone:'التيليفون',pc:'le PC'},per=ls('sm_per')||'7',X=null;
 var day=function(n){return new Date(Date.now()-n*864e5).toISOString().slice(0,10)},dl=function(x){return +x.slice(8)+'/'+ +x.slice(5,7)};
 var bi=function(x){return '<bdi>'+x+'</bdi>'},sum=function(L){return L.reduce(function(a,x){return a+x.n},0)};
 var grp=function(L,f){var m={};L.forEach(function(x){m[x[f]]=(m[x[f]]||0)+x.n});return Object.keys(m).map(function(y){return {k:y,n:m[y]}}).sort(function(a,b){return b.n-a.n})};
 var bars=function(L,name,pic){if(!L.length)return '<p class="ck">مازال والو.</p>';var mx=L[0].n;return '<ul class="br">'+L.map(function(x){return '<li>'+(pic&&NM[x.k]?'<img src="assets/img/'+x.k+'-s.webp" alt="" width="48" height="48">':'')+'<span>'+bi(esc(name(x.k)))+'<i style="width:'+Math.max(2,100*x.n/mx)+'%"></i></span><b>'+nf(x.n)+'</b></li>'}).join('')+'</ul>'};
 var box=function(h,c,p){return '<section class="box"><h2>'+h+'</h2>'+(p?'<p class="ck">'+p+'</p>':'')+c+'</section>'};
 var draw=function(){var from=per==='all'?'':day(+per-1),V=[],R={};
  X.visitsByTag.forEach(function(x){var m=/^@(\d{4}-\d\d-\d\d)\.(\w+)\.(\w+)$/.exec(x.r);if(m)V.push({d:m[1],s:m[2],t:m[3],n:x.n});else if(x.r[0]!=='@')R[x.r]={v:x.n,c:0}});
  X.clicksByTag.forEach(function(x){(R[x.r]=R[x.r]||{v:0,c:0}).c=x.n});
  var W=V.filter(function(x){return x.d>=from}),v=sum(W),c=per==='all'?sum(X.clicksByProduct):sum(X.clicksByDay.filter(function(x){return x.day>=from})),D=[],i;
  for(i=13;i>=0;i--)D.push({d:day(i),n:sum(V.filter(function(x){return x.d===day(i)}))});
  var mx=Math.max.apply(0,D.map(function(x){return x.n}))||1,pk=D.map(function(x){return x.n}).lastIndexOf(mx);
  var L=function(a,f,m){return a.map(function(x){return {k:x[f],n:x.n}}).slice(0,m)},RK=Object.keys(R).sort(function(a,b){return R[b].v-R[a].v}).slice(0,20);
  o.innerHTML='<div class="per" role="group" aria-label="المدة">'+[['1','اليوم'],['7','7 أيام'],['30','30 يوم'],['all','كلشي']].map(function(x){return '<button type="button" data-per="'+x[0]+'" aria-pressed="'+(per===x[0])+'">'+x[1]+'</button>'}).join('')+'</div>'
   +'<div class="two e big2"><section class="box"><h2>الزيارات</h2><p class="big">'+nf(v)+'</p><p>شحال من مرة تحل '+bi('le site')+'.</p></section><section class="box"><h2>'+bi('les clics')+' على المحلات</h2><p class="big">'+nf(c)+'</p><p>شحال من مرة مشا شي واحد من عندك ل محل.</p></section></div>'
   +box('الزيارات كل نهار','<div class="col" role="img" aria-label="'+D.map(function(x){return dl(x.d)+': '+x.n}).join('، ')+'">'+D.map(function(x,i){return '<button type="button" tabindex="-1" data-v="'+dl(x.d)+': '+nf(x.n)+'"><b>'+(i===13||(i===pk&&x.n)?nf(x.n):'')+'</b><i style="height:'+(x.n?Math.max(3,120*x.n/mx):1)+'px"></i><small>'+(i===13?'اليوم':i%2?dl(x.d):'')+'</small></button>'}).join('')+'</div><p class="ck" id="dv" aria-live="polite">برك على شي نهار باش تشوف الرقم.</p>','آخر 14 يوم. بدينا نحسبو نهار 29 دجنبر 2026.')
   +'<div class="two e">'+box('منين جاو',bars(grp(W,'s'),function(x){return SR[x]||x}))+box('باش دخلو',bars(grp(W,'t'),function(x){return DV[x]||x}))
   +box(bi('les souris')+' اللي كليكاو عليها',bars(L(X.clicksByProduct,'p',6),function(x){return NM[x]||x},1),'من النهار الأول.')+box('المحلات اللي مشاو ليها',bars(L(X.clicksByShop,'s',6),function(x){return x}),'من النهار الأول.')+'</div>'
   +box(bi('les Reels ديالك'),(RK.length?'<div class="scroll"><table class="rt"><thead><tr><th>'+bi('le Reel')+'</th><th>الزيارات</th><th>'+bi('les clics')+'</th></tr></thead><tbody>'+RK.map(function(x){return '<tr><td><bdi>'+esc(x)+'</bdi></td><td>'+nf(R[x].v)+'</td><td>'+nf(R[x].c)+'</td></tr>'}).join('')+'</tbody></table></div>':'<p>مازال حتى Reel ما تحسب.</p>')
    +'<form id="rf"><p class="fld"><label for="rn">سمي '+bi('le Reel')+'، وخود '+bi('le lien')+' ديالو</label><input id="rn" dir="ltr" maxlength="30" placeholder="g305"></p><p class="rl" dir="ltr" id="ru"></p><button class="go"><span>كوبي '+bi('le lien')+'</span></button></form>','كل Reel وعندو '+bi('le lien')+' ديالو، باش تعرف شكون فيهم جاب الناس.')
   +'<p class="ck end">الزيارات و '+bi('les clics')+' ديالك نتا من هاد '+bi("l'appareil")+' ما كيتحسبوش. <button type="button" class="tx" data-re>جدد الأرقام</button> <button type="button" class="tx" data-out>خرج</button></p>';
  var rn=$('#rn'),ln=function(){$('#ru').textContent=location.origin+'/?r='+(rn.value.trim().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'g305')};ln();rn.addEventListener('input',ln);
  $('#rf').addEventListener('submit',function(e){e.preventDefault();var s=$('#rf .go span'),ok=function(){s.textContent='تكوبا'};if(navigator.clipboard)navigator.clipboard.writeText($('#ru').textContent).then(ok,function(){})})};
 var get=function(key,back){fetch(API+'/stats?key='+encodeURIComponent(key)).then(function(r){return r.json()}).then(function(s){
   if(s.error){$('#se').textContent=s.error==='no'?'هاد la clé ماشي هي هاديك. كوبيها مزيان وعاود.':'le compteur ما جاوبش. عاود من بعد شوية.';return}
   ls('sm_key',key);k.value='';X=s;$('.lock').hidden=true;o.hidden=false;draw()}).catch(function(){$('#se').textContent='ما كاينش la connexion. عاود من بعد شوية.'})};
 sf.addEventListener('submit',function(e){e.preventDefault();$('#se').textContent='';get(k.value.trim())});
 o.addEventListener('click',function(e){var x=e.target.closest('button');if(!x)return;if(x.dataset.per){per=x.dataset.per;ls('sm_per',per);draw()}else if(x.dataset.v)$('#dv').textContent=x.dataset.v+' زيارة';else if('re' in x.dataset)get(ls('sm_key'));else if('out' in x.dataset){try{localStorage.removeItem('sm_key')}catch(z){}location.reload()}});
 if(ls('sm_key'))get(ls('sm_key'))}

if('serviceWorker' in navigator)addEventListener('load',function(){navigator.serviceWorker.register((H.root||'')+'sw.js').catch(function(){})});
})();
