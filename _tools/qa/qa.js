const {chromium}=require('playwright');
const U=process.env.U||'http://127.0.0.1:8765/';
const R=[];const ok=(k,v,d)=>R.push((v?'PASS':'FAIL')+' | '+k+' | '+(d||''));
(async()=>{const b=await chromium.launch();
for(const [n,vp] of [['모바일 390x844',{width:390,height:844}],['PC 1440x900',{width:1440,height:900}]]){
 const ctx=await b.newContext({viewport:vp,hasTouch:n.startsWith('모바일')});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(U,{waitUntil:'load'});await p.waitForTimeout(400);
 // 첫 화면 요소
 const first=await p.evaluate(()=>{const vis=s=>{const e=document.querySelector(s);if(!e)return false;const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight-(innerWidth<900?76:0)};
   return {h1:vis('#top h1'),tel:vis('#top .b-tel'),vis:vis('#top .b-vis'),price:vis('.pbox p'),op:vis('.h-op b')}});
 ok(n+' 첫 화면: 제목·전화·예약·가격·운영자 표기 보임',Object.values(first).every(x=>x),JSON.stringify(first));
 // 글자 크기 (보이는 글자 최소)
 const fs=await p.evaluate(()=>{let min=99,where='';document.querySelectorAll('body *').forEach(e=>{if(!e.childNodes.length)return;const t=[...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim());if(!t)return;const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden],.sr,.hp,.sub:not(.show),.skip,.ts:not(.on),script'))return;const f=parseFloat(cs.fontSize);if(f<min){min=f;where=e.tagName+'.'+e.className+':'+e.textContent.trim().slice(0,20)}});return {min,where,body:parseFloat(getComputedStyle(document.querySelector('.lead')).fontSize)}});
 ok(n+' 본문 글자 크기',fs.body>=(vp.width<900?20:21),fs.body+'px');ok(n+' 최소 글자 17px 이상',fs.min>=17,fs.min+'px '+fs.where);
 // 버튼 높이
 const bh=await p.evaluate(()=>{const bad=[];document.querySelectorAll('.btn,.bbar a,.seg button,.faq summary').forEach(e=>{const r=e.getBoundingClientRect();if(r.height&&r.height<63.5)bad.push(e.textContent.trim().slice(0,15)+':'+r.height)});return bad});
 ok(n+' 주요 버튼 높이 64px 이상',!bh.length,bh.slice(0,5).join(', '));
 // 영문·로마숫자 메뉴
 const en=await p.evaluate(()=>[...document.querySelectorAll('nav a,.tiles span,.bbar a,.menu-btn,.h2')].map(e=>e.textContent).filter(t=>/\b(I{1,3}|IV|V|VI|MENU|SPACES)\b/.test(t)));
 ok(n+' 영문·로마숫자 메뉴 없음',!en.length,en.join(','));
 // 로고 잘림
 const lg=await p.evaluate(()=>{const l=document.querySelector('.logo b');return l.scrollWidth<=l.clientWidth+1&&l.getBoundingClientRect().left>=0});ok(n+' 좌상단 로고 잘림 없음',lg);
 // 가로 넘침
 const ov=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);ok(n+' 가로 스크롤(넘침) 없음',ov<=0,ov+'px');
 // 해시 딥링크
 for(const h of ['svc-health','visit','calc','faq','t-80','p-loc','contract']){
  await p.goto('about:blank');await p.goto(U+'#'+h,{waitUntil:'load'});await p.waitForTimeout(500);
  const r=await p.evaluate(h=>{const e=document.getElementById(h);const t=e.getBoundingClientRect();return {shown:e.offsetParent!==null,top:Math.round(t.top)}},h);
  ok(n+' 해시 #'+h+' 바로 열림',r.shown&&r.top<200&&r.top>-20,JSON.stringify(r));
 }
 // 같은 문서 안에서 #만 바뀌는 경우
 await p.goto('about:blank');await p.goto(U,{waitUntil:'load'});await p.waitForTimeout(300);await p.evaluate(()=>{location.hash='faq'});await p.waitForTimeout(500);
 const hc=await p.evaluate(()=>{const t=document.getElementById('faq').getBoundingClientRect().top;return t<200&&t>-20});ok(n+' 주소 #만 바뀌어도(hashchange) 해당 위치로 이동',hc);
 // 세부 화면 뒤로가기
 await p.goto(U,{waitUntil:'load'});await p.waitForTimeout(300);
 await p.click('.tiles a[href="#svc-health"]');await p.waitForTimeout(400);
 let s1=await p.evaluate(()=>document.body.classList.contains('sub-on')&&document.getElementById('svc-health').classList.contains('show'));
 await p.goBack();await p.waitForTimeout(400);
 let s2=await p.evaluate(()=>!document.body.classList.contains('sub-on')&&location.href.indexOf('127.0.0.1')>0);
 ok(n+' 메뉴 타일→세부 화면 열림, 뒤로 가기 1회로 닫힘',s1&&s2);
 // 메인 뒤로가기 2회
 await p.mouse.click(5,300);await p.waitForTimeout(100);
 await p.goBack();await p.waitForTimeout(400);
 const t1=await p.evaluate(()=>!document.querySelector('.toast').hidden&&location.hostname==='127.0.0.1');
 ok(n+' 메인 뒤로가기 1회는 안내',t1);
 // 스냅
 const sn=await p.evaluate(()=>document.documentElement.classList.contains('snap')&&getComputedStyle(document.getElementById('menu')).scrollSnapAlign);ok(n+' 1~3페이지 CSS scroll-snap 켜짐',!!sn&&sn!=='none',String(sn));
 // 메뉴 열면 스냅 끔
 await p.click('.menu-btn');await p.waitForTimeout(200);const sn2=await p.evaluate(()=>document.documentElement.classList.contains('nosnap'));
 await p.goBack();await p.waitForTimeout(300);const nv=await p.evaluate(()=>document.getElementById('nav').hidden);
 ok(n+' 메뉴 열면 스냅 끔, 뒤로 가기로 메뉴 닫힘',sn2&&nv);
 // 계산기 → 폼
 await p.goto('about:blank');await p.goto(U+'#calc',{waitUntil:'load'});await p.waitForTimeout(300);
 await p.click('#cType button[data-v="80"]');await p.click('#cProd button[data-v="c"]');await p.click('#cPpl button[data-v="2"]');
 const m=await p.textContent('#rMonth');ok(n+' 계산기 80㎡ 사이프레스 2인 = 약 498만원',m.includes('498'),m);
 await p.click('.calc-visit');await p.waitForTimeout(700);
 const pf=await p.evaluate(()=>({t:document.querySelector('input[name=types][value="80㎡"]').checked,pp:document.querySelector('input[name=people][value="2인"]').checked,msg:document.getElementById('vrMsg').value}));
 ok(n+' "이 조건으로 상담 신청" → #visit 폼 자동 입력',pf.t&&pf.pp&&pf.msg.includes('80㎡'),pf.msg);
 // 폼: 동의 없으면 접수 불가 / URL 비어 있으면 전화 안내
 await p.fill('#vrName','테스트');await p.fill('#vrPhone','01012345678');await p.click('#vrGo');await p.waitForTimeout(300);
 const ag=await p.evaluate(()=>!document.querySelector('#vrAgree .vr-e').hidden&&document.getElementById('vrFail').hidden);
 ok(n+' 개인정보 동의 없으면 접수 불가',ag);
 await p.check('input[name=agree]');await p.click('#vrGo');await p.waitForTimeout(300);
 const fl=await p.evaluate(()=>!document.getElementById('vrFail').hidden&&document.getElementById('vrFail').textContent.includes('1666-9389'));
 ok(n+' 접수 실패 시 "전화 주세요" 안내 표시 (Apps Script TODO)',fl);
 // 사진 크게 보기
 await p.goto('about:blank');await p.goto(U+'#p-com',{waitUntil:'load'});await p.waitForTimeout(400);await p.click('#p-com .zoom >> nth=3');await p.waitForTimeout(300);
 const lb1=await p.evaluate(()=>!document.querySelector('.lb').hidden);await p.click('.lb-nx');const cnt=await p.textContent('.lb-i');
 await p.goBack();await p.waitForTimeout(300);const lb2=await p.evaluate(()=>document.querySelector('.lb').hidden&&document.body.classList.contains('sub-on'));
 ok(n+' 사진 뷰어 열기·넘기기·뒤로 가기로 닫기',lb1&&lb2,cnt);
 // 투어
 await p.goto('about:blank');await p.goto(U+'#tour',{waitUntil:'load'});await p.waitForTimeout(300);await p.click('.t-next');const tc=await p.textContent('.t-cnt');ok(n+' 둘러보기 처음 / 2/8쪽 / 다음',tc.replace(/\s/g,'')==='2/8쪽',tc);
 ok(n+' 자바스크립트 오류 없음',!errs.length,errs.join(';'));
 await ctx.close();
}
// 정적 점검
const p=await b.newPage();await p.goto(U,{waitUntil:'load'});
const st=await p.evaluate(()=>{const imgs=[...document.images].filter(i=>!i.getAttribute('width')||!i.getAttribute('height')).map(i=>i.src);
  const ext=[...document.querySelectorAll('a[target=_blank]')].filter(a=>!/noreferrer/.test(a.rel)).map(a=>a.href);
  const figs=[...document.querySelectorAll('figure')].filter(f=>!f.querySelector('figcaption span')||!f.querySelector('figcaption span').textContent.trim()).length;
  const lds=[...document.querySelectorAll('script[type="application/ld+json"]')].map(s=>{const j=JSON.parse(s.textContent);return j['@type']||j['@graph'].map(x=>x['@type']).join('+')});
  return {imgs,ext,figs,lds,canon:document.querySelector('link[rel=canonical]').href,og:document.querySelector('meta[property="og:image"]').content,title:document.title,desc:document.querySelector('meta[name=description]').content.length,
   cssv:/style\.css\?v=\w{8}/.test(document.documentElement.innerHTML),jsv:/main\.js\?v=\w{8}/.test(document.documentElement.innerHTML)}});
ok('모든 img에 width/height',!st.imgs.length,st.imgs.slice(0,3).join(','));ok('외부 링크 rel=noreferrer',!st.ext.length,st.ext.join(','));
ok('모든 사진에 CG·출처 캡션',st.figs===0,st.figs+'개 누락');ok('JSON-LD',['RealEstateAgent','FAQPage','BreadcrumbList'].every(t=>st.lds.join(',').includes(t)),st.lds.join(', '));
ok('canonical·og',st.canon.includes('github.io/parkroche-seoulone/')&&st.og.endsWith('og-pr.jpg'),st.canon);ok('css/js ?v=md5',st.cssv&&st.jsv);
R.push('INFO | title | '+st.title+' | description '+st.desc+'자');
// 하위 페이지
for(const s of ['cost.html','plan.html','wellness.html','compare.html','404.html']){const r=await p.goto(U+s);const t=await p.title();const e=await p.evaluate(()=>document.querySelector('.h1,h1')&&document.querySelector('.h1,h1').textContent);ok('하위 페이지 '+s,r.status()===200&&t.length>5,t+' / '+e)}
// 느린 3G: 첫 이미지
const ctx=await b.newContext({viewport:{width:390,height:844}});const p3=await ctx.newPage();const cdp=await ctx.newCDPSession(p3);
await cdp.send('Network.enable');await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:562.5,downloadThroughput:1.6*1024*1024/8*.9,uploadThroughput:750*1024/8*.9});
await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
await p3.addInitScript(()=>{window.__lcp=0;window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})});
const t0=Date.now();await p3.goto(U,{waitUntil:'domcontentloaded',timeout:120000});
await p3.waitForFunction(()=>{const i=new Image();return document.fonts.status==='loaded'},null,{timeout:60000}).catch(()=>{});
const poster=await p3.evaluate(()=>performance.getEntriesByType('resource').filter(r=>/hero-poster/.test(r.name)).map(r=>({n:r.name.split('/').pop(),end:Math.round(r.responseEnd)})));
await p3.waitForTimeout(4000);
const perf=await p3.evaluate(()=>({lcp:Math.round(window.__lcp),cls:+window.__cls.toFixed(4),vid:document.getElementById('heroVid').getAttribute('src')}));
const poster2=await p3.evaluate(()=>performance.getEntriesByType('resource').filter(r=>/hero-poster/.test(r.name)).map(r=>({n:r.name.split('/').pop(),end:Math.round(r.responseEnd)})));
ok('느린 3G: 첫 화면 포스터 3초 이내',poster2.length&&poster2[0].end<3000,JSON.stringify(poster2));
ok('느린 3G: LCP',perf.lcp<4000,perf.lcp+'ms (참고)');ok('CLS 0.01 이하',perf.cls<=0.01,String(perf.cls));
R.push('INFO | 느린 3G 영상 | '+(perf.vid?'재생 시도: '+perf.vid:'로드 안 함(포스터 유지)'));
await b.close();console.log(R.join('\n'));})();
