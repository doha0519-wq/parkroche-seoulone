/* 파크로쉬 서울원 입주상담 — VL르웨스트 사이트 동작 구조를 단순화해 옮김
   - 열린 창(메뉴·세부 화면·사진·안내창)마다 뒤로 가기 한 칸: 뒤로 가기 = 한 단계 닫기
   - 메인에서 뒤로 가기: 1회는 안내만, 이어서 한 번 더 누르면 나감
   - 주소 #이름(#svc-health #visit #calc #faq 등)으로 들어오면 해당 화면을 바로 엶 (카톡 메뉴·블로그 링크용) */
(function(){'use strict';
var D=document,H=D.documentElement,$=function(s,r){return (r||D).querySelector(s)},$$=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
var HOME=D.body.classList.contains('home');

/* ── 뒤로 가기 단계 관리 ── */
var L=[],guard=false,lastBack=0,toastT;
function toast(t){var el=$('.toast');if(!el)return;el.textContent=t;el.hidden=false;clearTimeout(toastT);toastT=setTimeout(function(){el.hidden=true},2600)}
function snap(){if(!HOME)return;var on=!L.length&&window.innerHeight>=560;H.classList.toggle('snap',on);H.classList.toggle('nosnap',!on)}
function push(name,close){try{history.pushState({pr:name},'')}catch(e){}L.push({n:name,c:close});snap()}
function top(){return L.length?L[L.length-1].n:''}
function back(){if(L.length)history.back()}
window.addEventListener('popstate',function(){
  if(L.length){var x=L.pop();x.c();snap();return}
  if(guard){guard=false;var now=Date.now();
    if(now-lastBack<3000){history.back();return}
    lastBack=now;toast('뒤로 가기를 한 번 더 누르면 홈페이지를 나가요')}
});
// 브라우저는 '손가락으로 누른 순간'에 기록한 칸만 뒤로 가기에서 인정 → 누름이 끝날 때 기록
function arm(){if(guard||L.length||!HOME)return;try{history.pushState({pr:'guard'},'');guard=true}catch(e){}}
['pointerup','keydown'].forEach(function(t){D.addEventListener(t,function(){setTimeout(arm,0)},true)});
window.addEventListener('pageshow',function(){D.body.classList.remove('lock')});

/* ── 글자 크게 ── */
$$('.fs-btn').forEach(function(b){function s(){b.setAttribute('aria-pressed',H.classList.contains('big')?'true':'false')}s();
  b.addEventListener('click',function(){H.classList.toggle('big');try{localStorage.setItem('pr-big',H.classList.contains('big')?'1':'0')}catch(e){}s()})});

/* ── 전체 메뉴 ── */
var nav=$('#nav'),mb=$('.menu-btn');
function navClose(){nav.hidden=true;mb.setAttribute('aria-expanded','false');mb.focus({preventScroll:true})}
if(nav&&mb){mb.addEventListener('click',function(){if(!nav.hidden){back();return}nav.hidden=false;mb.setAttribute('aria-expanded','true');push('nav',navClose);var a=$('a',nav);if(a)a.focus({preventScroll:true})});
  $('.nav-x',nav).addEventListener('click',back);nav.addEventListener('click',function(e){if(e.target===nav)back()})}

/* ── 세부 화면(section.sub) ── */
var cur=null,retY=0,bk=D.createElement('button');bk.type='button';bk.className='sec-back';bk.innerHTML='<span aria-hidden="true">←</span> 뒤로가기';D.body.appendChild(bk);
bk.addEventListener('click',back);
function subClose(){if(cur)cur.classList.remove('show');cur=null;D.body.classList.remove('sub-on');window.scrollTo(0,retY)}
function openSub(sec,el){
  if(cur&&cur!==sec){cur.classList.remove('show')} // 세부 화면끼리 이동: 한 칸 그대로
  else if(!cur){retY=window.scrollY;push('sub',subClose)}
  cur=sec;sec.classList.add('show');D.body.classList.add('sub-on');
  var y=el&&el!==sec?el.getBoundingClientRect().top+window.scrollY-80:0;window.scrollTo(0,y);
  var h=$('h2',sec);if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true})}}
function go(id,smooth){var el=D.getElementById(id);if(!el)return false;var sec=el.closest('main>section');if(!sec)return false;
  if(sec.classList.contains('sub')){openSub(sec,el);return true}
  var run=function(){el.scrollIntoView({behavior:smooth?'smooth':'auto',block:'start'})};
  if(top()==='nav'){back();setTimeout(function(){if(top()==='sub'){back();setTimeout(run,90)}else run()},90);return true}
  if(cur){back();setTimeout(run,90)}else run();return true}
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href');
  var m=/^(?:index\.html)?#([\w-]+)$/.exec(h);if(!m||(h.indexOf('index.html')===0&&!HOME))return;
  if(!D.getElementById(m[1]))return;e.preventDefault();
  if(top()==='nav'&&D.getElementById(m[1]).closest('.sub')){var id=m[1];back();setTimeout(function(){go(id,true)},90);return}
  go(m[1],true)});
// 주소 뒤 #이름으로 들어오면 바로 그 화면
(function(){var h='';try{h=decodeURIComponent(location.hash.slice(1))}catch(e){}
  if(!h||!D.getElementById(h))return;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
  setTimeout(function(){go(h,false)},30)})();
// 같은 페이지에서 주소의 #만 바뀐 경우(주소창 입력·외부 앱 링크)도 같은 방식으로 엶
window.addEventListener('hashchange',function(){var h='';try{h=decodeURIComponent(location.hash.slice(1))}catch(e){}
  if(!h||!D.getElementById(h))return;try{history.replaceState(history.state,'',location.pathname+location.search)}catch(e){}go(h,false)});
snap();window.addEventListener('resize',snap);

/* ── 사진 크게 보기 ── */
var lb=$('.lb'),grp=[],gi=0,lbOpener=null;
function lbShow(){var b=grp[gi],im=$('img',lb);im.src=b.getAttribute('data-full');im.alt=(b.getAttribute('data-cap')||'').split(' — ')[0];
  $('.lb-c',lb).textContent=b.getAttribute('data-cap')||'';$('.lb-i',lb).textContent=(gi+1)+' / '+grp.length;$('.lb-n',lb).style.display=grp.length>1?'':'none'}
function lbClose(){lb.hidden=true;$('img',lb).removeAttribute('src');if(lbOpener)lbOpener.focus({preventScroll:true})}
if(lb){D.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.zoom');if(!b)return;var g=b.getAttribute('data-g');
    grp=$$('.zoom[data-g="'+g+'"]').filter(function(x){return x.offsetParent!==null||x===b});gi=Math.max(0,grp.indexOf(b));lbOpener=b;lb.hidden=false;lbShow();push('lb',lbClose);$('.lb-x',lb).focus({preventScroll:true})});
  $('.lb-x',lb).addEventListener('click',back);
  $('.lb-p',lb).addEventListener('click',function(){gi=(gi-1+grp.length)%grp.length;lbShow()});
  $('.lb-nx',lb).addEventListener('click',function(){gi=(gi+1)%grp.length;lbShow()});
  var sx=0;lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>60&&grp.length>1){gi=(gi+(dx<0?1:-1)+grp.length)%grp.length;lbShow()}},{passive:true})}

/* ── 개인정보 안내 ── */
var pvd=$('#pvd');
function pvClose(){pvd.hidden=true}
if(pvd){D.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.pv-open')){pvd.hidden=false;push('pv',pvClose);$('.pvd-x',pvd).focus({preventScroll:true})}});
  $('.pvd-x',pvd).addEventListener('click',back);pvd.addEventListener('click',function(e){if(e.target===pvd)back()})}

/* ESC = 뒤로 한 단계 */
D.addEventListener('keydown',function(e){if(e.key==='Escape'&&L.length){e.preventDefault();back()}
  if(lb&&!lb.hidden&&(e.key==='ArrowRight'||e.key==='ArrowLeft'))$(e.key==='ArrowRight'?'.lb-nx':'.lb-p',lb).click()});

/* ── CG로 둘러보기 (처음 / 2/8쪽 / 다음) ── */
$$('.tour').forEach(function(t){var s=$$('.ts',t),n=s.length,i=0,c=$('.t-cnt b',t),nx=$('.t-next',t);
  function show(k){i=(k+n)%n;s.forEach(function(x,j){x.classList.toggle('on',j===i);x.setAttribute('aria-hidden',j===i?'false':'true')});c.textContent=i+1;nx.textContent=i===n-1?'처음부터 다시':'다음'}
  nx.addEventListener('click',function(){show(i+1)});$('.t-first',t).addEventListener('click',function(){show(0)})});

/* ── 생활비 계산기 ── */
var T=window.PR_TYPES||[],st={t:'70',p:'g',n:'1'};
function won(m){m=Math.round(m);var a=Math.floor(m/10000),b=m%10000;return (a?a+'억 ':'')+(b?b.toLocaleString('ko-KR')+'만':'')+'원'}
function calc(){var t=T.filter(function(x){return x.k===st.t})[0];if(!t)return;
  var mon=t[(st.p==='g'?'g':'c')+st.n],lo=t.lo,dn=lo*.05;
  $('#rMonth').textContent='약 '+mon+'만원';$('#rDep').textContent=won(lo)+'부터';$('#rDown').textContent='약 '+won(dn);
  $('#rDown2').textContent='약 '+won(dn-1000);$('#rMid').textContent='약 '+won(lo*.5);$('#rBal').textContent='약 '+won(lo*.45);
  $('#rNote').textContent='최저 보증금 기준 예시입니다. 층·향에 따라 최고 약 '+won(t.hi)+'까지 달라집니다. 월 생활비는 '+(st.p==='g'?'더 그로브':'더 사이프레스')+' '+st.n+'인 기준(언론·안내자료 보도).'}
function seg(id,key){var g=$('#'+id);if(!g)return;g.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;st[key]=b.getAttribute('data-v');
  $$('button',g).forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});calc()})}
function setSeg(id,v){var b=$('#'+id+' button[data-v="'+v+'"]');if(b)b.click()}
if($('#calcBox')){seg('cType','t');seg('cProd','p');seg('cPpl','n');calc();
  D.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-calc]');if(!b)return;var k=b.getAttribute('data-calc');
    var run=function(){setSeg('cType',k);$('#calcBox').scrollIntoView({behavior:'smooth',block:'start'})};if(cur){back();setTimeout(run,120)}else run()});
  // '이 조건으로 상담 신청' → 방문 예약 폼에 조건 미리 채움
  $('.calc-visit').addEventListener('click',function(){var f=$('#vrForm');if(!f)return;
    $$('input[name="types"]',f).forEach(function(c){c.checked=c.value===st.t+'㎡'});
    var pe=$('input[name="people"][value="'+st.n+'인"]',f);if(pe)pe.checked=true;
    var pr=$('input[name="prod"][value="'+(st.p==='g'?'더 그로브':'더 사이프레스')+'"]',f);if(pr)pr.checked=true;
    var line='[생활비 계산기] '+st.t+'㎡ · '+(st.p==='g'?'더 그로브':'더 사이프레스')+' · '+st.n+'인 · 월 '+$('#rMonth').textContent+' · 보증금 '+$('#rDep').textContent;
    var ms=$('#vrMsg');ms.value=line+(ms.value.replace(/^\[생활비 계산기\].*\n?/,'')?'\n'+ms.value.replace(/^\[생활비 계산기\].*\n?/,''):'');
    var mo=$('.vr-more',f);if(mo)mo.open=true;go('visit',true);setTimeout(function(){var n=$('#vrName');if(n)n.focus({preventScroll:true})},600)})}

/* ── 방문 예약 폼 → Google Apps Script (주소가 비어 있으면 전화 안내) ── */
(function(){var f=$('#vrForm');if(!f)return;var URL_=f.getAttribute('data-url')||'',ph=$('#vrPhone'),dt=$('#vrDate'),go_=$('#vrGo'),fail=$('#vrFail'),done=$('#vrDone'),busy=false;
  function p2(n){return (n<10?'0':'')+n}function tomorrow(){var d=new Date();d.setDate(d.getDate()+1);return d.getFullYear()+'-'+p2(d.getMonth()+1)+'-'+p2(d.getDate())}
  if(dt)dt.min=tomorrow();
  ph.addEventListener('input',function(){var d=ph.value.replace(/\D/g,'').slice(0,11);ph.value=d.length<4?d:d.length<8?d.slice(0,3)+'-'+d.slice(3):d.length<11?d.slice(0,3)+'-'+d.slice(3,6)+'-'+d.slice(6):d.slice(0,3)+'-'+d.slice(3,7)+'-'+d.slice(7)});
  function mark(box,bad){var e=$('.vr-e',box);box.classList.toggle('bad',bad);if(e)e.hidden=!bad;return bad}
  function vals(n){return $$('[name="'+n+'"]:checked',f).map(function(x){return x.value})}
  function check(){var first=null;function t(box,bad){if(mark(box,bad)&&!first)first=box}
    t($('#vrName').closest('.vr-q'),!$('#vrName').value.trim());
    t(ph.closest('.vr-q'),!/^01[016789]-\d{3,4}-\d{4}$/.test(ph.value));
    if(dt){var bad=!!dt.value&&dt.value<tomorrow();if(bad)$('.vr-more',f).open=true;t(dt.closest('.vr-q'),bad)}
    t($('#vrAgree'),!vals('agree').length);return first}
  f.addEventListener('input',function(e){var b=e.target.closest('.vr-q');if(b&&b.classList.contains('bad'))mark(b,false)});
  f.addEventListener('change',function(e){var b=e.target.closest('.vr-q');if(b&&b.classList.contains('bad'))mark(b,false)});
  f.addEventListener('submit',function(e){e.preventDefault();if(busy)return;fail.hidden=true;
    var bad=check();if(bad){bad.scrollIntoView({behavior:'smooth',block:'center'});var x=$('input,textarea',bad);if(x)x.focus({preventScroll:true});return}
    if(f.elements.website.value)return; // 자동 등록 방지
    var b=new URLSearchParams();b.append('site','파크로쉬 서울원');b.append('name',$('#vrName').value.trim());b.append('phone',ph.value);
    b.append('people',vals('people').join(', '));b.append('types',vals('types').join(', '));b.append('prod',vals('prod').join(', '));b.append('gallery',vals('gallery').join(', '));
    b.append('visitDate',dt?dt.value:'');b.append('message',$('#vrMsg').value.trim());b.append('agree','동의합니다');b.append('page',location.href);
    function bad_(){fail.hidden=false;fail.scrollIntoView({behavior:'smooth',block:'center'})}
    if(!URL_){bad_();return} // TODO: build.py APPS_SCRIPT_URL 입력 전에는 전화 안내만
    busy=true;go_.disabled=true;go_.textContent='접수하는 중입니다…';
    fetch(URL_,{method:'POST',body:b}).then(function(r){return r.json()}).then(function(j){if(!j||j.result!=='ok')throw 0;
      f.hidden=true;done.hidden=false;done.focus({preventScroll:true});done.scrollIntoView({block:'center'})})
    ['catch'](bad_).then(function(){busy=false;go_.disabled=false;go_.textContent='상담 신청하기'})});
})();

/* ── 첫 화면 영상: 포스터 먼저, 페이지가 다 뜬 뒤 재생 (데이터 절약·느린 통신이면 포스터만) ── */
(function(){var v=$('#heroVid');if(!v)return;
  var c=navigator.connection||{};if(c.saveData||/(^|-)(2g|3g)$/.test(c.effectiveType||'')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  function start(){var port=matchMedia('(max-width:900px) and (orientation:portrait)').matches;v.src=v.getAttribute(port?'data-m':'data-pc');
    v.addEventListener('playing',function(){v.classList.add('on')});
    /* 낮→밤 타임랩스가 끝나면 포스터로 천천히 사라졌다가 다시 처음부터 */
    v.addEventListener('ended',function(){v.classList.remove('on');setTimeout(function(){v.currentTime=0;var q=v.play();if(q&&q['catch'])q['catch'](function(){})},1800)});
    var p=v.play();if(p&&p['catch'])p['catch'](function(){})}
  if(D.readyState==='complete')setTimeout(start,800);else window.addEventListener('load',function(){setTimeout(start,800)})})();

/* 외부 링크는 새 창 + noreferrer 보장 */
$$('a[target="_blank"]').forEach(function(a){var r=(a.getAttribute('rel')||'').split(/\s+/);['noopener','noreferrer'].forEach(function(x){if(r.indexOf(x)<0)r.push(x)});a.setAttribute('rel',r.join(' ').trim())});
})();
