(function(){
var d=document,H=d.documentElement.dataset,API=H.api||'',ROOT=H.root||'',CHECKED=H.checked;
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return [].slice.call((c||d).querySelectorAll(s))}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function beacon(path,obj){if(!API)return;try{var b=JSON.stringify(obj);if(navigator.sendBeacon){navigator.sendBeacon(API+path,new Blob([b],{type:'text/plain'}))}else{fetch(API+path,{method:'POST',body:b,keepalive:true})}}catch(e){}}
var q=new URLSearchParams(location.search),tag=q.get('r')||q.get('utm_campaign')||'';
if(tag){ls('sm_tag',tag);beacon('/visit',{r:tag})}else{tag=ls('sm_tag')||''}
// header height for sticky parts; product bar shows once the top of a mouse page is scrolled away
var hd=$('.hdr'),pb=$('.pbar'),pg=$('.pgrid');
function hh(){if(hd)d.documentElement.style.setProperty('--hh',hd.offsetHeight+'px')}
hh();addEventListener('resize',hh);
if(pb&&pg&&'IntersectionObserver' in window){new IntersectionObserver(function(es){var en=es[0];pb.classList.toggle('on',!en.isIntersecting&&en.boundingClientRect.top<0)}).observe(pg)}
// home banner: tap a budget, the card shows the mouse for it
var hb=$$('.hb'),hr=$('.hres'),hdEl=d.getElementById('cmpdata');
if(hb.length&&hr&&hdEl){var hdat=JSON.parse(hdEl.textContent);
 hb.forEach(function(a){a.addEventListener('click',function(ev){var p=hdat[a.dataset.k];if(!p)return;ev.preventDefault();
  hb.forEach(function(x){x.classList.toggle('on',x===a);x.setAttribute('aria-pressed',x===a?'true':'false')});
  hr.href=p.url;$('.hlab b',hr).textContent=p.tier;var im=$('img',hr);im.src=p.img;im.alt=p.name;$('.nm',hr).textContent=p.name;
  $('.st',hr).innerHTML='<span class="stars" style="--v:'+p.lv+'">★★★★★</span><span class="lv">'+String(p.lv).replace('.',',')+'/5</span>';
  $('.why',hr).textContent=p.why;$('.prv',hr).textContent=p.price;$('.nsh',hr).textContent='F stock f '+p.n+' boutique'+(p.n>1?'s':'')})})}
// light / dark switch
var tg=$('.tgl');if(tg){tg.addEventListener('click',function(){var r=d.documentElement,cur=r.dataset.theme||'light',nx=cur==='dark'?'light':'dark';r.dataset.theme=nx;ls('sm_theme',nx)})}
// "checked X days ago"
var days=Math.max(0,Math.floor((Date.now()-new Date(CHECKED+'T12:00:00').getTime())/864e5));
var ago=days===0?'lyoum':(days===1?'lbare7':'9bel '+days+' iyam');
$$('.ago').forEach(function(el){el.textContent=ago});
// shop clicks: count them, and offer a follow when the visitor comes back
var away=false,fbar=$('.fbar');
$$('a[data-shop]').forEach(function(a){a.addEventListener('click',function(){beacon('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag});away=true})});
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='visible'&&away&&fbar&&!ls('sm_fbar')){ls('sm_fbar','1');fbar.hidden=false;requestAnimationFrame(function(){fbar.classList.add('on')})}});
if(fbar){$('.x',fbar).addEventListener('click',function(){fbar.classList.remove('on')})}

// ---- listing: search, filters, budget, sort ----
var tiles=$$('.tile'),list=$('.tiles');
if(list){
 var fbox=$('.filters'),search=$('.search input'),sortSel=$('#sort'),budSel=$('#budget'),count=$('.count'),empty=$('.empty');
 if(matchMedia('(min-width:1000px)').matches)fbox.open=true;
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'')}
 function apply(){
  var groups={};$$('input[type=checkbox]:checked',fbox).forEach(function(c){(groups[c.name]=groups[c.name]||[]).push(c.value)});
  var b=+budSel.value||0,term=norm(search.value.trim()),shown=[],pick=null;
  tiles.forEach(function(t){var D=t.dataset,ok=true;
   if(groups.wire&&groups.wire.indexOf(D.wire)<0)ok=false;
   if(groups.use&&!groups.use.some(function(u){return D.uses.split(' ').indexOf(u)>-1}))ok=false;
   if(groups.brand&&groups.brand.indexOf(D.brand)<0)ok=false;
   if(b&&+D.price>b)ok=false;
   if(term&&norm(D.name+' '+D.brand+' '+(D.wire==='wl'?'bla khit sans fil wireless':'b lkhit filaire')+' '+D.uses).indexOf(term)<0)ok=false;
   t.hidden=!ok;t.classList.remove('pick');var pl=$('.pickline',t);if(pl)pl.remove();
   if(ok){shown.push(t);if(b&&(!pick||+D.price>+pick.dataset.price))pick=t}});
  var s=sortSel.value;
  shown.sort(function(x,y){var X=x.dataset,Y=y.dataset;return s==='desc'?Y.price-X.price:(s==='level'?(Y.level-X.level)||(X.price-Y.price):X.price-Y.price)});
  shown.forEach(function(t,i){t.style.order=i+1});
  if(pick){pick.style.order=0;pick.classList.add('pick');var p=d.createElement('div');p.className='pickline';p.textContent='Ahsan khtiyar l budget dyalek ('+b+' DH)';pick.insertBefore(p,pick.firstChild)}
  count.textContent=shown.length+' souris';empty.hidden=shown.length>0;
 }
 $$('input,select',fbox).forEach(function(el){el.addEventListener('change',apply)});
 sortSel.addEventListener('change',apply);search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();$('#top').scrollIntoView()});
 $$('.freset').forEach(function(r){r.addEventListener('click',function(){$$('input[type=checkbox]',fbox).forEach(function(c){c.checked=false});budSel.value='';search.value='';apply()})});
 var chips=$$('.chips button');
 function cin(c){var p=c.dataset.f.split('=');return $('input[name="'+p[0]+'"][value="'+p[1]+'"]',fbox)}
 function sync(){chips.forEach(function(c){var i=cin(c),on=!!(i&&i.checked);c.classList.toggle('on',on);c.setAttribute('aria-pressed',on?'true':'false')})}
 chips.forEach(function(c){c.addEventListener('click',function(){var i=cin(c);if(i){i.checked=!i.checked;apply();sync()}})});
 fbox.addEventListener('change',sync);$$('.freset').forEach(function(r){r.addEventListener('click',sync)});
 if(q.get('q')){search.value=q.get('q')}
 if(q.get('b')&&$('option[value="'+q.get('b')+'"]',budSel)){budSel.value=q.get('b')}
 apply();
 if(q.get('q')||q.get('b'))$('#top').scrollIntoView();
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog');
function stars(v){return '<span class="stars" style="--v:'+v+'">★★★★★</span><span class="lv">'+String(v).replace('.',',')+'/5</span>'}
function openCmp(){var A=data[sel[0]],B=data[sel[1]],L=[A,B];if(!A||!B)return;
 function cell(win,txt){return '<td class="'+(win?'win':'')+'">'+(win?'<span class="okdot">✓</span>':'')+txt+'</td>'}
 function r(label,hint,fa,fb,wa,wb){return '<tr><th>'+label+(hint?'<small>'+hint+'</small>':'')+'</th>'+cell(wa,fa)+cell(wb,fb)+'</tr>'}
 var cheap=A.pnum<B.pnum?A:(B.pnum<A.pnum?B:null),diff=Math.abs(A.pnum-B.pnum);
 var light=(A.wnum&&B.wnum&&Math.abs(A.wnum-B.wnum)>=10)?(A.wnum<B.wnum?A:B):null;
 var batw=(A.bh&&B.bh&&Math.max(A.bh,B.bh)>=1.3*Math.min(A.bh,B.bh))?(A.bh>B.bh?A:B):null;
 var better=A.lv>B.lv?A:(B.lv>A.lv?B:null),dpiOk=A.dnum>=8000&&B.dnum>=8000,verdict;
 if(better&&cheap&&better!==cheap){verdict='<b>'+better.name+'</b> a7san (niveau '+String(better.lv).replace('.',',')+'/5). <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.<br>3andek l budget: khoud <b>'+better.name+'</b>. Bghiti tw9er flous: khoud <b>'+cheap.name+'</b>.'}
 else if(better){verdict='<b>'+better.name+'</b> a7san'+(cheap===better?' w ar5es b <b>'+diff+' DH</b>. Khoudha bla tfkir.':', w b nafs taman.')}
 else if(cheap){verdict='Jouj f nafs niveau. <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>, khtar 3la 7sab chno katl3ab.'}
 else{verdict='Jouj f nafs niveau w nafs taman: khtar 3la 7sab chno katl3ab.'}
 $('.dlg-b',dlg).innerHTML='<div class="cvh">'+L.map(function(p){return '<div><img src="'+p.img+'" alt=""><b>'+p.name+'</b><span class="pr">'+p.price+'</span><small>'+p.shop+', '+p.tier+'</small><a class="btn" href="'+p.url+'">Chouf les prix</a></div>'}).join('')+'</div>'
 +'<p class="cvv">'+verdict+'</p>'
 +'<h4 class="cvt">Chkoun nchri?</h4><div class="cvp">'+L.map(function(p){return '<div><p>Khoud <b>'+p.name+'</b> ila:</p><ul>'+p.pick.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>'
 +'<h4 class="cvt">L far9 b sor3a</h4><table class="tbl"><tbody>'
 +r('Niveau','Ch7al mzyana f kolchi',stars(A.lv),stars(B.lv),better===A,better===B)
 +r('Prix','',A.price,B.price,cheap===A,cheap===B)
 +r('Wazn',light?'Khfif = ahsan f FPS':'Far9 sghir, ma kaybanch',A.weight||'—',B.weight||'—',light===A,light===B)
 +r('Khit','',A.wireless?'Bla khit':'B lkhit',B.wireless?'Bla khit':'B lkhit',false,false)
 +r('Batterie','',A.bat||'—',B.bat||'—',batw===A,batw===B)
 +r('Marque','',A.brand||'—',B.brand||'—',false,false)
 +r('Capteur',dpiOk?'Jouj mzyanin, l far9 ma kaybanch f l3ab':'',A.dpi+' DPI',B.dpi+' DPI',!dpiOk&&A.dnum>B.dnum,!dpiOk&&B.dnum>A.dnum)
 +r('Machi mzyan','',A.cons.join('<br>'),B.cons.join('<br>'),false,false)
 +'</tbody></table>';
 dlg.showModal()}
function updBar(){if(!bar)return;bar.classList.toggle('on',sel.length>0);$('.cnt',bar).textContent=sel.length===1?'Khtar souris akhra':'2 souris m5tarin';$('.go',bar).disabled=sel.length<2}
if(bar&&dlg){
 $$('.cmp input').forEach(function(c){c.addEventListener('change',function(){var k=c.value;
  if(c.checked){if(sel.length===2){var old=sel.shift(),oc=$('.cmp input[value="'+old+'"]');if(oc)oc.checked=false}sel.push(k)}else{sel=sel.filter(function(x){return x!==k})}updBar()})});
 $('.x',bar).addEventListener('click',function(){sel=[];$$('.cmp input').forEach(function(c){c.checked=false});updBar()});
 $('.go',bar).addEventListener('click',openCmp);
 $('.close',dlg).addEventListener('click',function(){dlg.close()});
 dlg.addEventListener('click',function(ev){if(ev.target===dlg)dlg.close()});
 var m=location.hash.match(/^#cmp=([\w]+),([\w]+)$/);
 if(m&&data[m[1]]&&data[m[2]]){sel=[m[1],m[2]];sel.forEach(function(k){var c=$('.cmp input[value="'+k+'"]');if(c)c.checked=true});updBar();openCmp()}
}

// ---- quiz ----
var qz=$('.quiz');
if(qz){var ans={},steps=$$('.qstep',qz),res=$('.qout',qz),again=$('.qagain',qz);qz.hidden=false;
 $$('.qopts button',qz).forEach(function(b){b.addEventListener('click',function(){var st=b.closest('.qstep');ans[st.dataset.q]=b.dataset.v;st.hidden=true;var nx=st.nextElementSibling;
  if(nx&&nx.classList.contains('qstep')){nx.hidden=false}else{show()}})});
 function show(){var L=Object.keys(data).map(function(k){return data[k]}).filter(function(x){return x.pnum<=+ans.b});
  var w=L.filter(function(x){return ans.w==='any'||(ans.w==='wl'?x.wireless:!x.wireless)});if(!w.length)w=L;
  var g=w.filter(function(x){return ans.g==='all'||x.uses.indexOf(ans.g)>-1});if(!g.length)g=w;
  g.sort(function(a,b){return b.pnum-a.pnum});var p=g[0];
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hadi li tnasbek:</small><b>'+p.name+'</b>'+p.price+', '+p.tier+'<br><a class="btn" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9inach souris b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}

// ---- vote ----
var vb=$('.vote');
if(vb&&API){vb.hidden=false;var opts=$('.opts',vb),out=$('.vres',vb);
 var dev=ls('sm_dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());ls('sm_dev',dev)}
 var mine=ls('sm_vote');
 function draw(r){var t=0,c=r.counts||{};Object.keys(c).forEach(function(k){t+=c[k]});
  out.innerHTML='<div class="bars">'+$$('button',opts).map(function(b){var k=b.dataset.v,n=c[k]||0,pc=t?Math.round(n*100/t):0;return '<div class="barrow'+(k===mine?' mine':'')+'"><div class="lab"><span>'+b.dataset.l+'</span><span>'+pc+'% ('+n+')</span></div><div class="track"><div class="fill" data-w="'+pc+'"></div></div></div>'}).join('')+'</div><p class="vnote">'+t+' vote f total.</p><div class="vfollow"><span>Li rb7at ghadi tji f Reel. Follow bach matfoutekch.</span><a class="btn" href="'+H.ig+'" target="_blank" rel="noopener">Follow @forze.oussama</a></div>';
  opts.hidden=true;out.hidden=false;requestAnimationFrame(function(){$$('.fill',out).forEach(function(f){f.style.width=f.dataset.w+'%'})})}
 function err(){out.innerHTML='<p class="vnote">Ma9dernach nsajlo l vote daba. 3awed men b3d.</p>';out.hidden=false;$$('button',opts).forEach(function(b){b.disabled=false})}
 if(mine){fetch(API+'/results').then(function(r){return r.json()}).then(draw).catch(function(){})}
 $$('button',opts).forEach(function(b){b.addEventListener('click',function(){$$('button',opts).forEach(function(x){x.disabled=true});
  fetch(API+'/vote',{method:'POST',headers:{'content-type':'text/plain'},body:JSON.stringify({c:b.dataset.v,d:dev})}).then(function(r){return r.json()}).then(function(r){if(r.error&&!r.counts){err();return}mine=r.mine||b.dataset.v;ls('sm_vote',mine);draw(r)}).catch(err)})})}
})();
