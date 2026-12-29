# parkroche-seoulone
파크로쉬 서울원 입주 상담 홈페이지 (입주상담팀장 김대한 운영, 공식 홈페이지 아님)

주소(임시): https://doha0519-wq.github.io/parkroche-seoulone/

## 고치는 법
- 숫자·문구: `build.py` 위쪽 DATA(TYPES, FAQ, COMPARE …), 화면 틀: `template.html`, 디자인: `css/style.css`, 동작: `js/main.js`
- 고친 뒤 `python3 build.py` → `index.html`, 하위 4쪽(cost·plan·wellness·compare), `sitemap.xml`, `robots.txt`, `404.html`, 글꼴 부분집합 재생성
  (글꼴 부분집합에는 `pip install fonttools brotli` 필요)
- `index.html`을 직접 고치지 말 것(다음 생성 때 덮어씀)

## 문서
- `_research/회의록.md` 3팀 비교·교차 검토·최종 결정
- `_research/QA.md` 오류검수 결과와 남은 TODO
- `_research/backlinks.md` 실버타운연구소·블로그·유튜브·카카오 채널 연결 계획
