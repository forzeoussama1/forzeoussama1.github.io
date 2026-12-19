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

// ---- budget list: everything within the chosen budget; a short last row is filled with the next ones up ----
var bl=$('.blist');
function cols(g){var t=getComputedStyle(g).gridTemplateColumns;return t&&t!=='none'?t.split(' ').length:1}
function dhs(n){return (+n).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g,' ')+' DH'}
if(bl){var bg=$('.bgrid',bl),bcs=$$('.card',bg),bF={},hbon=$('.hb.on'),bB=hbon?+hbon.dataset.b:1e9,bsel=$('.blsort',bl),noun=bl.dataset.noun||'';
 function fok(D){var tg=' '+D.tags+' ';return Object.keys(bF).every(function(k){return !bF[k]||tg.indexOf(' '+k+' ')>-1})}
 function blU(){var n=0,s=bsel.value,ok=[],up=[];
  bcs.forEach(function(c){var D=c.dataset,f=fok(D),inb=+D.price<=bB;c.classList.remove('up');$('.cup',c).hidden=true;if(f&&inb){ok.push(c)}else if(f){up.push(c)}c.classList.add('bo')});
  ok.sort(function(a,b){var A=a.dataset,B=b.dataset;return s==='pa'?A.price-B.price:s==='pd'?B.price-A.price:(B.lv-A.lv)||(B.price-A.price)});
  up.sort(function(a,b){return a.dataset.price-b.dataset.price});
  n=ok.length;var k=cols(bg),fill=n===0?0:(k-n%k)%k;if(n>0&&n<k)fill=k-n;
  var add=up.slice(0,fill);add.forEach(function(c){c.classList.add('up');var x=$('.cup',c);x.textContent='Zid '+dhs(c.dataset.price-bB);x.hidden=false});
  ok.concat(add).forEach(function(c){c.classList.remove('bo');bg.appendChild(c)});
  up.slice(fill).concat(bcs.filter(function(c){return ok.indexOf(c)<0&&up.indexOf(c)<0})).forEach(function(c){bg.appendChild(c)});
  $('.blc',bl).textContent='('+n+' '+noun+')';$('.blnone',bl).hidden=n>0}
 window.blSet=function(b){bB=+b;$('.blb',bl).textContent=dhs(b);blU()};
 $$('.chip',bl).forEach(function(c){c.addEventListener('click',function(){var on=c.getAttribute('aria-pressed')!=='true';c.setAttribute('aria-pressed',on?'true':'false');bF[c.dataset.f]=on;blU()})});
 bsel.addEventListener('change',blU);
 $$('.blreset',bl).forEach(function(b){b.addEventListener('click',function(){bF={};$$('.chip',bl).forEach(function(c){c.setAttribute('aria-pressed','false')});blU()})});
 var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(blU,150)});
 blU()}

// ---- search: filter the rows of cards ----
var rows=$$('[data-row]'),nores=$('.nores');
if(rows.length){
 var search=$('.search input');
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 var WORDS={wl:'bla khit sans fil wireless',wired:'b lkhit filaire',fps:'fps',mmo:'mmo',light:'khfif leger',meca:'mecanique',compact:'tkl 60% 75% compact sghir',rt:'rapid trigger magnetique',s71:'7.1 surround',console:'ps5 console telephone',xl:'xl xxl kbir',hard:'rigide',cloth:'tissu',rgb:'rgb',hz240:'240hz 240 hz',qhd:'2k 1440p qhd',big:'27',curve:'incurve curved'};
 function txt(D){return D.name+' '+D.brand+' '+(D.tags||'').split(' ').map(function(t){return WORDS[t]||t}).join(' ')}
 function apply(){var term=norm(search.value.trim()),any=false;document.body.classList.toggle('srch',!!term);
  rows.forEach(function(r){var n=0;$$('.card',r).forEach(function(c){var ok=!term||norm(txt(c.dataset)).indexOf(term)>-1;c.hidden=!ok;if(ok)n++});r.hidden=n===0;if(n)any=true});
  if(nores)nores.hidden=any}
 search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();var f=rows.filter(function(r){return !r.hidden})[0]||nores;f.scrollIntoView()});
 $$('.freset').forEach(function(b){b.addEventListener('click',function(){search.value='';apply()})});
 if(q.get('q')){search.value=q.get('q');apply();var f0=rows.filter(function(r){return !r.hidden})[0];if(f0)f0.scrollIntoView()}
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog'),N1=bar?bar.dataset.n1:'';
function stars(v){return '<span class="note">Niveau '+String(v).replace('.',',')+'/5</span>'}
var SP={s:'M50,0C78,0 90,14 92,34C95,56 100,74 96,88C92,97 75,100 50,100C25,100 8,97 4,88C0,74 5,56 8,34C10,14 22,0 50,0Z',e:'M46,0C74,0 88,10 92,30C97,52 100,72 96,88C92,98 74,100 52,100C30,100 14,96 10,84C6,72 14,62 10,50C6,40 0,30 6,16C12,4 28,0 46,0Z',d:'M0,100L0,62C10,50 30,30 55,8C68,0 80,0 90,14C97,26 100,50 100,100Z'};
function mm(n){return String(Math.round(n*10)/10).replace('.',',')}
function sizeV(A,B){if(!A.dims||!B.dims)return '';var a=A.dims,b=B.dims,P=6;
 function sh(p,w,h,x,y,cl){return '<g class="'+cl+'" transform="translate('+x+' '+y+') scale('+(w/100)+' '+(h/100)+')"><path d="'+p+'" vector-effect="non-scaling-stroke"/></g>'}
 var TW=Math.max(a[1],b[1])+P*2,TH=Math.max(a[0],b[0])+P*2,SW=Math.max(a[0],b[0])+P*2,SH=Math.max(a[2],b[2])+P*2;
 var top='<svg viewBox="0 0 '+TW+' '+TH+'" style="width:'+(TW*2.2)+'px">'+[[B,b,'sb'],[A,a,'sa']].map(function(z){return sh(z[0].ergo?SP.e:SP.s,z[1][1],z[1][0],(TW-z[1][1])/2,TH-P-z[1][0],z[2])}).join('')+'</svg>';
 var side='<svg viewBox="0 0 '+SW+' '+SH+'" style="width:'+(SW*2.2)+'px">'+[[b,'sb'],[a,'sa']].map(function(z){return sh(SP.d,z[0][0],z[0][2],P,SH-P-z[0][2],z[1])}).join('')+'<line x1="0" x2="'+SW+'" y1="'+(SH-P)+'" y2="'+(SH-P)+'" class="sg"/></svg>';
 function df(x,y,more,less){var v=x-y;return Math.abs(v)<1?'':(v>0?more:less).replace('#',mm(Math.abs(v))+' mm')}
 var t=[df(a[0],b[0],'atwal b #','9sar b #'),df(a[1],b[1],'a3rad b #','dye9 b #'),df(a[2],b[2],'a3la b #','a9al f l3olw b #')].filter(Boolean);
 return '<h4 class="cvt">L 7jem: jouj b nafs l echelle</h4><div class="szv"><figure>'+top+'<figcaption>Mn l foug</figcaption></figure><figure>'+side+'<figcaption>Mn l jnb</figcaption></figure></div>'
 +'<p class="szl"><span class="ka"></span>'+A.name+' <small>'+mm(a[0])+' × '+mm(a[1])+' × '+mm(a[2])+' mm</small><span class="kb"></span>'+B.name+' <small>'+mm(b[0])+' × '+mm(b[1])+' × '+mm(b[2])+' mm</small></p>'
 +(t.length?'<p class="szd"><b>'+A.name+'</b> '+t.join(', ')+' men <b>'+B.name+'</b>.</p>':'<p class="szd">Jouj 9rib b nafs l 7jem.</p>')}
function openCmp(){var A=data[sel[0]],B=data[sel[1]],L=[A,B];if(!A||!B)return;
 function cell(win,txt){return '<td class="'+(win?'win':'')+'">'+(win?'<span class="okdot">✓</span>':'')+txt+'</td>'}
 function r(label,hint,fa,fb,wa,wb){return '<tr><th>'+label+(hint?'<small>'+hint+'</small>':'')+'</th>'+cell(wa,fa)+cell(wb,fb)+'</tr>'}
 var cheap=A.pnum<B.pnum?A:(B.pnum<A.pnum?B:null),diff=Math.abs(A.pnum-B.pnum);
 var better=A.lv>B.lv?A:(B.lv>A.lv?B:null),verdict;
 if(better&&cheap&&better!==cheap){verdict='<b>'+better.name+'</b> a7san (niveau '+String(better.lv).replace('.',',')+'/5). <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.<br>3andek l budget: khoud <b>'+better.name+'</b>. Bghiti t9tased: khoud <b>'+cheap.name+'</b>.'}
 else if(better){verdict='<b>'+better.name+'</b> a7san'+(cheap===better?' w ar5es b <b>'+diff+' DH</b>. Khoudo bla tfkir.':', w b nafs taman.')}
 else if(cheap){verdict='Jouj f nafs niveau. <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.'}
 else{verdict='Jouj f nafs niveau w nafs taman: khtar 3la 7sab chno bghiti.'}
 var spec='';(A.rows||[]).forEach(function(ra,i){var rb=(B.rows||[])[i]||['','—',0,''],wa=false,wb=false;
  if(ra[3]&&ra[2]&&rb[2]&&ra[2]!==rb[2]){var hiA=ra[2]>rb[2];wa=ra[3]==='hi'?hiA:!hiA;wb=!wa}
  spec+=r(ra[0],'',ra[1]||'—',rb[1]||'—',wa,wb)});
 $('.dlg-b',dlg).innerHTML='<div class="cvh">'+L.map(function(p){return '<div><img src="'+p.img+'" alt=""><b>'+p.name+'</b><span class="pr">'+p.price+'</span><small>'+p.shop+', '+p.tier+'</small><a class="btn" href="'+p.url+'">Chouf les prix</a></div>'}).join('')+'</div>'
 +'<p class="cvv">'+verdict+'</p>'
 +sizeV(A,B)
 +'<h4 class="cvt">Chkoun nchri?</h4><div class="cvp">'+L.map(function(p){return '<div><p>Khoud <b>'+p.name+'</b> ila:</p><ul>'+p.pick.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>'
 +'<h4 class="cvt">L far9 b sor3a</h4><table class="tbl"><tbody>'
 +r('Niveau','Ch7al mzyan f kolchi',stars(A.lv),stars(B.lv),better===A,better===B)
 +r('Prix','',A.price,B.price,cheap===A,cheap===B)
 +spec
 +r('Marque','',A.brand||'—',B.brand||'—',false,false)
 +r('Machi mzyan','',A.cons.join('<br>'),B.cons.join('<br>'),false,false)
 +'</tbody></table>';
 dlg.showModal()}
(function(){var gd=d.getElementById('gamedata');if(!gd)return;var G=JSON.parse(gd.textContent),sec=d.getElementById('games'),out=$('.gout',sec);
 function cur(sel){var b=$(sel+' [aria-pressed="true"]',sec);return b}
 function draw(){var g=cur('.gg'),b=cur('.gb');if(!g||!b)return;var bud=+b.dataset.b,A=G.r[g.dataset.g].filter(function(x){return G.i[x[0]].p<=bud}),L=[],bs={};while(L.length<3&&A.length){var x=A[0];if(bs[G.i[x[0]].b]){for(var j=1;j<A.length&&A[j][2]>=x[2]-1;j++){if(!bs[G.i[A[j][0]].b]){x=A[j];break}}}A.splice(A.indexOf(x),1);bs[G.i[x[0]].b]=1;L.push(x)}
  out.innerHTML=L.length?'<p class="gh">Ahsan '+L.length+' l <b>'+g.textContent+'</b>'+(bud<99999?' b '+b.textContent:'')+':</p><div class="gcards">'+L.map(function(x,i){var it=G.i[x[0]];return '<a class="gcard" href="'+it.u+'"><span class="gn">'+(i+1)+'</span><img src="'+it.i+'" alt="" loading="lazy" width="96" height="96"><span class="gt"><b>'+it.n+'</b><small>'+x[1]+'</small></span><span class="gp">'+String(it.p).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH</span></a>'}).join('')+'</div>':'<p class="gh">Ma kayna 7ta souris b had l budget. Zid chwiya f l budget.</p>'}
 $$('.gchips',sec).forEach(function(w){w.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;$$('button',w).forEach(function(x){x.setAttribute('aria-pressed',x===t?'true':'false')});draw()})});
 draw()})();
(function(){var sel=d.getElementById('cty');if(!sel)return;var rows=$$('.offer[data-city]'),out=$('.cityr');
 function ap(){var c=sel.value,n=0;rows.forEach(function(r){var on=c&&(' '+r.dataset.city+' ').indexOf(' '+c+' ')>=0;r.classList.toggle('near',!!on);if(on){n++;var dt=r.closest('details');if(dt)dt.open=true}});
  out.textContent=c?(n?n+' boutique 3andha magasin f '+c+': mrkouma b lasfar.':'7ta boutique ma 3andha magasin f '+c+'. Kolhom kaywslo b livraison.'):'';try{localStorage.setItem('sm_city',c)}catch(e){}}
 try{var v=localStorage.getItem('sm_city');if(v)sel.value=v}catch(e){}sel.addEventListener('change',ap);ap()})();
(function(){var s=d.getElementById('pchk');if(!s)return;var i=d.getElementById('pcin'),o=$('.pcout',s),mn=+s.dataset.min,R=s.dataset.root||'../';
 function f(n){return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH'}
 i.addEventListener('input',function(){var p=+i.value;o.className='pcout';if(!p){o.innerHTML='';return}var df=p-mn,r=p/mn;
  if(r<0.7){o.classList.add('bad');o.innerHTML='<b>Rkhis bzaf ('+Math.round((1-r)*100)+'% ta7t ar5es boutique).</b> 7di rassek: momkin tkon fake, occasion wla bla garantie. <a href="'+R+'fake.html">Kifach t3ref souris original</a>.'}
  else if(r<=1.03){o.classList.add('ok');o.innerHTML='<b>Prix mzyan.</b> Ar5es boutique marocaine 3andna: '+f(mn)+' ('+s.dataset.shop+').'+(r<0.95?' Ila kan l bay3 machi boutique, talab facture w garantie.':'')}
  else{o.classList.add('hi');o.innerHTML='<b>Ghali b '+f(df)+'.</b> Kayna b '+f(mn)+' f '+s.dataset.shop+'. <a href="#offres">Chouf les prix</a>.'}})})();
(function(){var gd=d.getElementById('gamedata'),sec=d.getElementById('hand');if(!gd||!sec)return;var G=JSON.parse(gd.textContent).i,hl=d.getElementById('hl'),hv=d.getElementById('hlv'),out=$('.hout',sec),res=$('.hres',sec),F={palm:[.60,.67],claw:[.55,.62],tip:[.50,.57]};
 function go(){var h=+hl.value,g=$('.hg [aria-pressed="true"]',sec).dataset.k,lo=Math.round(h*10*F[g][0]),hi=Math.round(h*10*F[g][1]);hv.textContent=String(h).replace('.',',')+' cm';
  var L=Object.keys(G).filter(function(k){return G[k].L>=lo&&G[k].L<=hi}).sort(function(a,b){return G[b].lv-G[a].lv||G[a].p-G[b].p});
  var pick=[],seen={};[[0,350],[350,800],[800,99999]].forEach(function(r){var k=L.filter(function(k){return G[k].p>=r[0]&&G[k].p<r[1]&&!seen[k]})[0];if(k){seen[k]=1;pick.push(k)}});
  res.innerHTML='Souris li tol dyalha bin <b>'+lo+' w '+hi+' mm</b>. 3andna <b>'+L.length+'</b> souris f had l 7jem.';
  out.innerHTML=pick.map(function(k){var it=G[k];return '<a class="gcard" href="'+it.u+'"><img src="'+it.i+'" alt="" loading="lazy" width="96" height="96"><span class="gt"><b>'+it.n+'</b><small>'+String(it.L).replace('.',',')+' mm</small></span><span class="gp">'+String(it.p).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH</span></a>'}).join('')||'<p>Ma l9ina 7ta souris f had l 7jem. Jreb grip akhor.</p>'}
 hl.addEventListener('input',go);$('.hg',sec).addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;$$('.hg button',sec).forEach(function(x){x.setAttribute('aria-pressed',x===t?'true':'false')});go()});go()})();
function updBar(){if(!bar)return;bar.classList.toggle('on',sel.length>0);$('.cnt',bar).textContent=sel.length===1?'Khtar '+N1+' akhor':'2 m5tarin';$('.go',bar).disabled=sel.length<2}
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

// ---- quiz: budget, then the category's own questions ----
var qz=$('.quiz');
if(qz){var ans={},steps=$$('.qstep',qz),res=$('.qout',qz),again=$('.qagain',qz);qz.hidden=false;
 $$('.qopts button',qz).forEach(function(b){b.addEventListener('click',function(){var st=b.closest('.qstep');ans[st.dataset.q]=b.dataset.v;st.hidden=true;var nx=st.nextElementSibling;
  if(nx&&nx.classList.contains('qstep')){nx.hidden=false}else{show()}})});
 function show(){var L=Object.keys(data).map(function(k){return data[k]}).filter(function(x){return x.pnum<=+ans.b});
  steps.slice(1).forEach(function(st){var v=ans[st.dataset.q];if(!v||v==='any')return;var f=L.filter(function(x){return x.tags.indexOf(v)>-1});if(f.length)L=f});
  L.sort(function(a,b){return (b.lv-a.lv)||(b.pnum-a.pnum)});var p=L[0];
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hada li ynasbek</small><b>'+p.name+'</b>men '+p.price+', '+p.tier+'<br><a class="btn sm" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9ina walo b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}


// ---- setup kamel: budget + with/without screen ----
var sres=$('.sres');
if(sres){var sB=2000,sS='0',sbs=$$('.c-setup .hb'),sts=$$('.stog button');
 function sU(){var any=false;$$('.setup',sres).forEach(function(x){var on=x.dataset.b==String(sB)&&x.dataset.s===sS;x.hidden=!on;if(on)any=true});$('.snone',sres).hidden=any}
 sbs.forEach(function(b){b.addEventListener('click',function(){sB=+b.dataset.b;sbs.forEach(function(x){var o=x===b;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o?'true':'false')});sU()})});
 sts.forEach(function(b){b.addEventListener('click',function(){sS=b.dataset.s;sts.forEach(function(x){var o=x===b;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o?'true':'false')});sU()})});
 var qs=q.get('b');if(qs){var hb2=sbs.filter(function(x){return x.dataset.b===qs})[0];if(hb2)hb2.click()}}

// ---- install as an app (add to home screen) ----
if('serviceWorker' in navigator){addEventListener('load',function(){navigator.serviceWorker.register((d.documentElement.dataset.root||'')+'sw.js').catch(function(){})})}
(function(){var standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;if(standalone)return;
 var seen;try{seen=localStorage.getItem('sm_inst')}catch(e){}if(seen)return;
 var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)&&!/crios|fxios/i.test(navigator.userAgent),deferred=null;
 function bar(html,onGo){var b=d.createElement('div');b.className='instbar';b.setAttribute('role','status');b.innerHTML='<img src="'+(d.documentElement.dataset.root||'')+'assets/icon-192.png" alt="" width="40" height="40"><span>'+html+'</span>'+(onGo?'<button class="btn sm go" type="button">Zid l app</button>':'')+'<button class="x" type="button" aria-label="Sedd">✕</button>';
  d.body.appendChild(b);function bye(){b.remove();try{localStorage.setItem('sm_inst','1')}catch(e){}}
  $('.x',b).addEventListener('click',bye);if(onGo)$('.go',b).addEventListener('click',function(){onGo();bye()})}
 addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();deferred=ev;setTimeout(function(){bar('<b>Setup Motafar f telephone dyalek</b>Zidha l écran d’accueil, t7ellha b click wa7d.',function(){deferred.prompt()})},8000)});
 if(ios&&/safari/i.test(navigator.userAgent)){setTimeout(function(){bar('<b>Zid Setup Motafar l écran d’accueil</b>Wrek 3la <i aria-label="Partager"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><path d="M12 3v12M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></i> lta7t, mn b3d «Sur l’écran d’accueil».',null)},8000)}
})();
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
