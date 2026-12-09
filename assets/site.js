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
// banner: tap a budget, the card shows the best mouse for it
var hbs=$$('.hb'),pks=$$('.pick');
function pickB(a){hbs.forEach(function(x){var on=x===a;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on?'true':'false')});pks.forEach(function(c){c.hidden=c.dataset.k!==a.dataset.k});if(window.blSet)blSet(a.dataset.b)}
hbs.forEach(function(a){a.addEventListener('click',function(ev){ev.preventDefault();pickB(a)})});
var qb0=q.get('b'),hb0=qb0&&$('.hb[data-b="'+qb0+'"]');if(hb0)pickB(hb0);
// rails: arrow buttons
$$('.rail-w').forEach(function(w){var r=$('.rail',w);$$('.arr',w).forEach(function(b){b.addEventListener('click',function(){r.scrollBy({left:(b.classList.contains('prev')?-1:1)*r.clientWidth*.8,behavior:'smooth'})})})});
// light / dark switch
function tglTxt(){var dk=d.documentElement.dataset.theme==='dark';$$('.tgl-t').forEach(function(t){t.textContent=dk?'Clair':'Sombre'})}
$$('.tgl').forEach(function(tg){tg.addEventListener('click',function(){var r=d.documentElement,cur=r.dataset.theme||'light',nx=cur==='dark'?'light':'dark';r.dataset.theme=nx;ls('sm_theme',nx);tglTxt()})});tglTxt();
// "checked X days ago"
var days=Math.max(0,Math.floor((Date.now()-new Date(CHECKED+'T12:00:00').getTime())/864e5));
var ago=days===0?'lyoum':(days===1?'lbare7':'9bel '+days+' iyam');
$$('.ago').forEach(function(el){el.textContent=ago});
// shop clicks: count them, and offer a follow when the visitor comes back
var away=false,fbar=$('.fbar');
$$('a[data-shop]').forEach(function(a){a.addEventListener('click',function(){beacon('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag});away=true})});
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='visible'&&away&&fbar&&!ls('sm_fbar')){ls('sm_fbar','1');fbar.hidden=false;requestAnimationFrame(function(){fbar.classList.add('on')})}});
if(fbar){$('.x',fbar).addEventListener('click',function(){fbar.classList.remove('on')})}

// ---- budget list: every mouse within the chosen budget ----
var bl=$('.blist');
if(bl){var bg=$('.bgrid',bl),bcs=$$('.card',bg),bF={},hbon=$('.hb.on'),bB=hbon?+hbon.dataset.b:1e9,bsel=$('.blsort',bl);
 function blU(){var n=0;bcs.forEach(function(c){var D=c.dataset,ok=+D.price<=bB,f=(!bF.wl||D.wire==='wl')&&(!bF.fps||D.uses.indexOf('fps')>-1)&&(!bF.light||(+D.w>0&&+D.w<70))&&(!bF.mmo||D.uses.indexOf('mmo')>-1);c.classList.toggle('bo',!ok);c.classList.toggle('fo',!f);if(ok&&f)n++});
  $('.blc',bl).textContent='('+n+' souris)';$('.blnone',bl).hidden=n>0;var s=bsel.value;
  bcs.slice().sort(function(a,b){var A=a.dataset,B=b.dataset;return s==='pa'?A.price-B.price:s==='pd'?B.price-A.price:(B.lv-A.lv)||(B.price-A.price)}).forEach(function(c){bg.appendChild(c)})}
 window.blSet=function(b){bB=+b;$('.blb',bl).textContent=(+b).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g,' ')+' DH';blU()};
 $$('.chip',bl).forEach(function(c){c.addEventListener('click',function(){var on=c.getAttribute('aria-pressed')!=='true';c.setAttribute('aria-pressed',on?'true':'false');bF[c.dataset.f]=on;blU()})});
 bsel.addEventListener('change',blU);
 $$('.blreset',bl).forEach(function(b){b.addEventListener('click',function(){bF={};$$('.chip',bl).forEach(function(c){c.setAttribute('aria-pressed','false')});blU()})});
 blU()}

// ---- search: filter the rows of cards ----
var rows=$$('[data-row]'),nores=$('.nores');
if(rows.length){
 var search=$('.search input');
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 function apply(){var term=norm(search.value.trim()),any=false;document.body.classList.toggle('srch',!!term);
  rows.forEach(function(r){var n=0;$$('.card',r).forEach(function(c){var D=c.dataset,ok=!term||norm(D.name+' '+D.brand+' '+(D.wire==='wl'?'bla khit sans fil wireless':'b lkhit filaire')+' '+D.uses).indexOf(term)>-1;c.hidden=!ok;if(ok)n++});r.hidden=n===0;if(n)any=true});
  if(nores)nores.hidden=any}
 search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();var f=rows.filter(function(r){return !r.hidden})[0]||nores;f.scrollIntoView()});
 $$('.freset').forEach(function(b){b.addEventListener('click',function(){search.value='';apply()})});
 if(q.get('q')){search.value=q.get('q');apply();var f0=rows.filter(function(r){return !r.hidden})[0];if(f0)f0.scrollIntoView()}
 var qb=q.get('b'),bt=qb&&$('.bt[data-b="'+qb+'"]');if(bt){bt.classList.add('on')}
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog');
function stars(v){return '<span class="note">Niveau '+String(v).replace('.',',')+'/5</span>'}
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
 function mark(k,on){$$('.cmp input[value="'+k+'"]').forEach(function(x){x.checked=on})}
 $$('.cmp input').forEach(function(c){c.addEventListener('change',function(){var k=c.value;
  if(c.checked){if(sel.indexOf(k)<0){if(sel.length===2){mark(sel.shift(),false)}sel.push(k)}mark(k,true)}else{sel=sel.filter(function(x){return x!==k});mark(k,false)}updBar()})});
 $('.x',bar).addEventListener('click',function(){sel=[];$$('.cmp input').forEach(function(c){c.checked=false});updBar()});
 $('.go',bar).addEventListener('click',openCmp);
 $('.close',dlg).addEventListener('click',function(){dlg.close()});
 dlg.addEventListener('click',function(ev){if(ev.target===dlg)dlg.close()});
 var m=location.hash.match(/^#cmp=([\w]+),([\w]+)$/);
 if(m&&data[m[1]]&&data[m[2]]){sel=[m[1],m[2]];sel.forEach(function(k){mark(k,true)});updBar();openCmp()}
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
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hadi li tnasbek</small><b>'+p.name+'</b>men '+p.price+', '+p.tier+'<br><a class="btn sm" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9inach souris b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}

// ---- vote ----
var vb=$('.vote');
if(vb&&API){var opts=$('.opts',vb),out=$('.vres',vb);
 var dev=ls('sm_dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());ls('sm_dev',dev)}
 var mine=ls('sm_vote');
 function draw(r){var t=0,c=r.counts||{};Object.keys(c).forEach(function(k){t+=c[k]});
  out.innerHTML='<div class="bars">'+$$('button',opts).map(function(b){var k=b.dataset.v,n=c[k]||0,pc=t?Math.round(n*100/t):0;return '<div class="barrow'+(k===mine?' mine':'')+'"><div class="lab"><span>'+b.dataset.l+'</span><span>'+pc+'% ('+n+')</span></div><div class="track"><div class="fill" data-w="'+pc+'"></div></div></div>'}).join('')+'</div><p class="vnote">'+t+' vote f total.</p><div class="vfollow"><span>Li rb7at ghadi tji f Reel. Follow bach matfoutekch.</span><a class="btn sm" href="'+H.ig+'" target="_blank" rel="noopener">Follow @forze.oussama</a></div>';
  opts.hidden=true;out.hidden=false;requestAnimationFrame(function(){$$('.fill',out).forEach(function(f){f.style.width=f.dataset.w+'%'})})}
 function err(){out.innerHTML='<p class="vnote">Ma9dernach nsajlo l vote daba. 3awed men b3d.</p>';out.hidden=false;$$('button',opts).forEach(function(b){b.disabled=false})}
 if(mine){fetch(API+'/results').then(function(r){return r.json()}).then(draw).catch(function(){})}
 $$('button',opts).forEach(function(b){b.addEventListener('click',function(){$$('button',opts).forEach(function(x){x.disabled=true});
  fetch(API+'/vote',{method:'POST',headers:{'content-type':'text/plain'},body:JSON.stringify({c:b.dataset.v,d:dev})}).then(function(r){return r.json()}).then(function(r){if(r.error&&!r.counts){err();return}mine=r.mine||b.dataset.v;ls('sm_vote',mine);draw(r)}).catch(err)})})}
})();
