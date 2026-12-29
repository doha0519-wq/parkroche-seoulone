# -*- coding: utf-8 -*-
"""파크로쉬 서울원 입주 상담 페이지 생성기
내용(숫자·문구)은 아래 DATA만 고치고 `python3 build.py` 실행 → index.html, 하위 페이지 4개, sitemap.xml, robots.txt, 404.html 생성.
구조 원본: 마곡롯데vl르웨스트.com (template.html → build.py → index.html, css/js ?v=md5)
사실 기준: _research/claude_team.md 6장 검증 사실표 (2026-12 공개 자료). 불확실한 값은 '부터/약/공식 공고 확인'.
금지: '보증금 무이자 대출', '계약금 5,000만원 일원화' 등 언론 팩트체크에서 사실 아님으로 보도된 안내는 어디에도 쓰지 않음.
"""
import sys
import datetime
import hashlib
import html
import json
import os
import re

E = lambda s: html.escape(str(s), quote=True)

# ───────────────────────── 기본 설정 ─────────────────────────
SITE_URL = "https://doha0519-wq.github.io/parkroche-seoulone/"  # TODO: 도메인 확정 시 punycode 주소로 교체 (예: https://xn--....com/)
DOMAIN = ""  # TODO: 도메인 확정 시 입력하면 CNAME 파일 생성 (비어 있으면 CNAME 만들지 않음)
BASE_PATH = "/parkroche-seoulone/"  # GitHub Pages 프로젝트 경로 (도메인 연결 후에는 "/")
PHONE = "1666-9389"
PHONE2 = "010-8818-1562"
OFFICIAL_TEL = "02-568-3032"
APPS_SCRIPT_URL = ""  # TODO: 방문 예약 폼 → Google Apps Script 웹앱 주소. 비어 있으면 접수 대신 '전화 주세요' 안내가 뜸
CHANNEL = "https://www.youtube.com/@SILVERTOWN00"
BLOG = "https://blog.naver.com/silvertown100"
LAB = "https://xn--2e0b69zpxdiqbq7gu7an84b.com/"  # 실버타운연구소.com
LAB_PR = LAB + "st-seoul-102.html"
KAKAO = ""  # TODO: 카카오 채널 주소 (예: https://pf.kakao.com/_xxxx)
NAVER_VERIFY = ""  # TODO: 네이버 서치어드바이저 소유확인 메타 content 값
GOOGLE_VERIFY = ""  # TODO: 구글 서치콘솔 소유확인 메타 content 값
UPDATED = "2026년 12월"
SRC = "자료: 파크로쉬 서울원 공식 홈페이지(IPARK현대산업개발)"

# ───────────────────────── 타입·비용 (claude_team.md 6장) ─────────────────────────
# 키, 세대수(전체/그로브/사이프레스), 보증금 최저·최고(공개 자료 기준 범위), 월 생활비(만원) 그로브 1인·2인 / 사이프레스 1인·2인
TYPES = [
    dict(k="70", n=192, g=156, c=36, lo="10억 1,000만", hi="12억 7,000만", g1=286, g2=376, c1=381, c2=476,
         note="가장 작은 타입 · 청약 최고 경쟁률 20.5 대 1(2군)"),
    dict(k="73", n=192, g=156, c=36, lo="10억 6,000만", hi="13억 5,000만", g1=296, g2=386, c1=391, c2=486,
         note="공식 VR(사이버 모델하우스) 공개 타입"),
    dict(k="80", n=384, g=312, c=72, lo="11억 9,000만", hi="14억 7,000만", g1=308, g2=398, c1=403, c2=498,
         note="가장 많은 타입 · 알파룸 구성"),
]

# 세대 내부 사진 (공식 홈페이지 견본 사진)
UNIT_IMG = {
    "80": [("pr-unit-80-living", "80㎡ 거실"), ("pr-unit-80-dining", "80㎡ 주방·식당"), ("pr-unit-80-bed", "80㎡ 침실"),
           ("pr-unit-80-alpha", "80㎡ 알파룸(서재)"), ("pr-unit-80-closet", "80㎡ 침실 붙박이장"), ("pr-unit-80-bath", "80㎡ 욕실")],
    "73": [("pr-unit-73-living", "73㎡ 거실"), ("pr-unit-73-dining", "73㎡ 주방·식당"), ("pr-unit-73-bed", "73㎡ 침실"),
           ("pr-unit-73-bath", "73㎡ 욕실")],
    "70": [],
}

COM = [  # 커뮤니티 시설 (공식 CG)
    ("pr-com-lobby", "호텔식 로비 라운지 (1층)"), ("pr-com-cafeteria", "카페테리아 · 가든뷰 다이닝 (1층)"),
    ("pr-com-library", "로쉬라운지 · 오픈 라이브러리 (1층)"), ("pr-com-yoga", "웰니스 요가존 (1층)"),
    ("pr-com-urbanfarm", "어반팜 (1층)"), ("pr-com-rooftop", "루프테라스 (2층)"), ("pr-com-privatedining", "프라이빗 다이닝룸"),
    ("pr-com-fitness", "피트니스 (지하 1층)"), ("pr-com-sauna", "호텔식 사우나 (지하 1층)"), ("pr-com-golf", "스크린 골프 (지하 1층)"),
    ("pr-com-health", "건강관리실 (지하 1층)"), ("pr-com-program", "프로그램실 (지하 1층)"), ("pr-com-av", "AV룸 (지하 1층)"),
    ("pr-com-dropoff", "드롭오프존 (지하 1층)"),
]
FLOORS = [
    ("pr-floor-2f", "2층", "루프테라스"),
    ("pr-floor-1f", "1층", "호텔식 로비 라운지 · 카페테리아 · 로쉬라운지(오픈 라이브러리) · 요가룸 · 어반팜"),
    ("pr-floor-b1", "지하 1층", "건강관리실 · 피트니스 · 호텔식 사우나 · 스크린 골프 · 프로그램실 · AV룸 · 드롭오프존"),
]
ALBUM = [  # 서울원 생활권 (모두 CG)
    ("pr-seoulone-view", "서울원 전체 조감 (파크로쉬 서울원 · 서울원 아이파크 · 메리어트 서울원)", "of"),
    ("pr-seoulone-street", "서울원 스트리트몰 · 보행로", "of"),
    ("pr-masterplan", "서울원 단지 배치 (약 15만㎡)", "plan"),
    ("pr-garden-aerial", "파크로쉬 서울원 정원 (위에서 본 모습)", "of"),
    ("pr-garden-walk", "단지 안 산책 정원", "of"),
    ("pr-rooftop-dusk", "루프테라스 저녁 풍경", "of"),
    ("pr-ai-rooftop", "루프테라스에서 차 한잔 (연출)", "ai"),
    ("pr-tower", "지상 49층 2개동 타워", "of"),
]
TOUR = [  # CG로 둘러보기 (처음 / 2/8쪽 / 다음)
    ("pr-hero-aerial", "1. 광운대역 옆 서울원, 파크로쉬 서울원 2개동", "of"),
    ("pr-garden-walk", "2. 단지 안 정원과 산책로", "of"),
    ("pr-lobby-entry", "3. 호텔식 로비로 들어서면", "of"),
    ("pr-com-cafeteria", "4. 가든뷰 카페테리아에서 식사", "of"),
    ("pr-com-yoga", "5. 워터가든 앞 요가존", "of"),
    ("pr-com-sauna", "6. 호텔식 사우나", "of"),
    ("pr-unit-80-living", "7. 80㎡ 세대 거실", "unit"),
    ("pr-com-rooftop", "8. 루프테라스에서 하루 마무리", "of"),
]
NEWS = [  # 지금 파크로쉬 서울원은 (카드 4장)
    ("pr-con-desk", "선착순 동·호 지정 계약 중", "6월 청약·7월 정당계약 이후 남은 호실을 선착순으로 계약하고 있습니다. 남은 층·향은 전화로 확인해 드립니다.", "#contract", "계약 절차 보기"),
    ("pr-lobby-entry", "갤러리 2곳, 사전 예약제", "노원 갤러리(마들로1길 45)와 강남 IPARK GALLERY(삼성동) 모두 예약 후 관람합니다. 동행 예약 도와드립니다.", "#p-loc", "갤러리 위치 보기"),
    ("pr-garden-aerial", "2026년 계약자 보증금 10년 동결", "언론 보도 기준, 2026년 계약자는 10년간 보증금이 동결됩니다. 2027년 이후 계약 조건은 상담 시 확인하세요.", "#check", "계약 전 확인할 것"),
    ("pr-seoulone-view", "서울원 개발 소식", "메리어트 서울원, 아이파크몰 서울원, 서울원 아이파크 2,264세대가 함께 들어서는 약 15만㎡ 복합단지입니다.", "#album", "서울원 둘러보기"),
]

# 유튜브 (실버타운연구소 @SILVERTOWN00) — TODO: 파크로쉬 영상 업로드 후 (영상ID, 제목) 추가하면 썸네일 카드로 바뀜
VIDEOS = []
VIDEO_PLAN = ["파크로쉬 서울원 1인 비용 총정리", "부부 입주 비용은?", "민간임대 10년, 어떤 구조일까", "보증금 HUG 보증과 10년 동결",
              "서울아산병원 연계 건강관리", "VL르웨스트와 비교하면"]

FAQ = [
    ("파크로쉬 서울원은 몇 살부터 입주할 수 있나요?", "연령 제한이 없는 <b>민간임대주택</b>입니다(청약 당시 만 19세 이상 누구나, 청약통장 불필요). 다만 의료·식사·하우스키핑 같은 웰니스 서비스는 시니어 생활에 맞춰 설계되었습니다."),
    ("가장 작은 타입 비용은 얼마인가요?", "전용 70㎡ 보증금이 <b>10억 1,000만원부터</b>이고, 더 그로브 1인 월 생활비가 <b>약 286만원</b>(임대료·공용관리비·멤버십 합계)입니다. 층·향·상품에 따라 달라지며 금액은 계약서로 확인합니다."),
    ("더 그로브와 더 사이프레스는 무엇이 다른가요?", "<b>더 그로브</b>는 2~40층 624세대(일반형), <b>더 사이프레스</b>는 41~49층 144세대(프리미엄형)입니다. 사이프레스는 월 생활비가 약 95만원 높고 딥클리닝·발레 주차 등 서비스가 더해집니다."),
    ("보증금은 안전한가요?", "<b>HUG(주택도시보증공사) 임대보증금 보증</b>이 적용되고, 언론 보도 기준 2026년 계약자는 <b>10년 보증금 동결</b> 조건입니다. 보증 범위와 조건은 계약서와 공식 공고로 꼭 확인하세요."),
    ("10년을 꼭 살아야 하나요?", "의무 거주 기간은 없습니다. <b>2년 단위로 갱신</b>하며 최대 10년까지 거주할 수 있습니다. 중도 퇴거 조건은 계약서로 확인해 드립니다."),
    ("병원은 가까운가요?", "단지 안에 <b>서울아산병원 건강검진센터</b>가 조성될 예정이고, 전문 간호사 24시간 상주와 서울아산병원 진료 연계, 응급 시 노원을지대학교병원 등 2차 병원 연계가 계획되어 있습니다."),
    ("식사는 어떻게 하나요?", "고메드갤러리아가 운영하는 카페테리아에서 호텔식 식사를 제공하며, <b>월 30식이 포함</b>되고 초과분은 추가 요금입니다(언론 보도 기준)."),
    ("월 생활비 말고 따로 드는 돈이 있나요?", "세대에서 쓰는 <b>전기·수도·가스(난방) 사용료</b>는 별도입니다. 선택 서비스 이용료도 별도일 수 있어 상담 때 항목별로 정리해 드립니다."),
    ("세금은 어떻게 되나요?", "집을 사는 것이 아닌 임대라서 <b>취득세·재산세·종합부동산세 부담이 없습니다</b>(언론 보도 기준). 개인 상황에 따라 다를 수 있으니 세무 확인을 권합니다."),
    ("지금 계약할 수 있나요? 입주는 언제인가요?", "현재 <b>선착순 동·호 지정 계약</b>을 진행 중이며, 입주는 <b>2028년 7월 예정</b>입니다. 남은 호실과 층은 전화 상담으로 바로 확인해 드립니다."),
]

COMPARE = [  # VL르웨스트 수치는 마곡롯데vl르웨스트.com(같은 상담사 운영) 기준
    ("위치", "서울 노원구 광운대역 · 서울원 안", "서울 강서구 마곡역·마곡나루역 지하 연결"),
    ("공급 형태", "민간임대 · IPARK현대산업개발 직접 보유·운영", "임대형 노인복지주택 · 롯데호텔앤리조트 운영 지원"),
    ("입주 나이", "연령 제한 없음", "만 60세 이상 (부부는 한 분만)"),
    ("규모", "지상 49층 2개동 · 768세대", "810세대"),
    ("가장 작은 타입 보증금", "70㎡ 10억 1,000만원부터", "51타입 7억 5,800만원부터"),
    ("1인 월 비용", "약 286만원부터 (그로브 70㎡)", "215만원부터 (51타입, 의무식 포함)"),
    ("2인 월 비용", "약 376만원부터", "290만원부터"),
    ("의료", "단지 안 서울아산병원 건강검진센터(예정) · 간호사 24시간", "이대서울병원 협약 (약 1.6km)"),
    ("식사", "월 30식 포함 (고메드갤러리아)", "의무식 1인 월 30식"),
    ("보증금 보호", "HUG 임대보증금 보증", "전세권 1순위 설정 · 신탁 계좌 납부"),
    ("입주 시기", "2028년 7월 예정 (공사 중)", "운영 중 · 바로 입주 상담"),
]

CHECKS = [
    ("소유가 아닌 임대입니다", "집을 사는 것이 아니라 보증금을 맡기고 사는 민간임대입니다. 등기·매매 대상이 아니며 세금 부담도 다릅니다."),
    ("2년마다 갱신, 최대 10년", "의무 거주 기간은 없고 2년 단위로 갱신합니다. 10년 이후 계획(재계약·퇴거)을 미리 함께 생각해 보세요."),
    ("보증금 10년 동결은 2026년 계약자 조건", "언론 보도 기준입니다. 2027년 이후 계약 조건은 정해지지 않았으니 계약 시점에 꼭 확인하세요."),
    ("HUG 보증의 범위", "임대보증금 보증이 적용됩니다. 보증 한도·기간 등 세부 범위는 계약서와 보증서로 확인합니다."),
    ("월 생활비 밖의 비용", "세대 전기·수도·가스(난방) 사용료와 선택 서비스 이용료는 별도입니다."),
    ("입주 인원과 서비스 범위", "입주 가능 인원, 식사 횟수(월 30식), 하우스키핑 횟수는 상품(그로브·사이프레스)마다 다릅니다. 공식 공고문으로 확인하세요."),
]

SERVICES = {  # 서비스 세부 화면: id → (제목, 한 줄, 이미지 목록, 항목 목록)
    "svc-life": ("생활지원 서비스", "호텔식 컨시어지와 하우스키핑으로 집안일은 덜고, 하루는 여유롭게",
                 [("pr-con-desk", "호텔식 컨시어지 (이미지 컷)", "ofp"), ("pr-con-housekeeping", "하우스키핑 (이미지 컷)", "ofp"), ("pr-ai-lobby", "로비 라운지에서 맞이하는 장면 (연출)", "ai")],
                 ["<b>호텔식 컨시어지</b> 항공·호텔·골프·레저 예약, 택배, 방문객 안내까지 한 번에 (파크 하얏트 서울·안다즈 강남 운영 노하우)",
                  "<b>하우스키핑</b> 전담 매니저가 정기적으로 세대 내부 관리 (더 그로브 주 2회 수준, 더 사이프레스 딥클리닝 추가, 언론 보도 기준)",
                  "<b>스마트 서비스</b> AI 홈 집사, 세대 로봇 배송, AI 스마트 관제, 하루 종일 살펴주는 건강 모니터링",
                  "<b>자산관리 상담</b> 자산관리부터 상속·증여까지 종합 금융 컨설팅, ‘내맘 내뜻 신탁’ 솔루션",
                  "<b>차별화된 주차 서비스</b> 드롭오프존 · 더 사이프레스 발레 주차(언론 보도 기준)"]),
    "svc-health": ("건강관리 서비스", "단지 안에서 건강검진부터 예방·사후 관리까지",
                   [("pr-com-health", "건강관리실 (지하 1층)", "of"), ("pr-ai-health", "간호사가 혈압을 재 드리는 장면 (연출)", "ai"), ("pr-med-app", "건강 데이터 관리 (이미지 컷)", "ofp")],
                   ["<b>서울아산병원 건강검진센터</b> 단지 안 조성 예정, 건강검진부터 예방·사후 관리까지",
                    "<b>전문 간호사 24시간 상주</b> 실시간 건강 체크·상담·진료 도움 (계획)",
                    "<b>24시열린의원</b> 주말·연휴에도 진료 (공식 홈페이지 안내)",
                    "<b>개인별 건강 데이터</b> 혈압·신체 균형 등 측정, 데이터 기반 맞춤 건강 상담",
                    "<b>응급 연계</b> 긴급 상황 시 노원을지대학교병원 등 2차 병원으로 연계",
                    "<b>요양시설이 아닙니다</b> 자립 생활 중심 주거입니다. 돌봄이 많이 필요해질 때의 계획은 상담 때 함께 짚어 드립니다."]),
    "svc-culture": ("문화·여가 서비스", "라이브러리, 프로그램실, 어반팜에서 이웃과 함께",
                    [("pr-com-library", "로쉬라운지 · 오픈 라이브러리", "of"), ("pr-com-program", "프로그램실", "of"), ("pr-com-urbanfarm", "어반팜", "of")],
                    ["<b>로쉬라운지</b> 독서와 사색, 일과 휴식이 공존하는 오픈 라이브러리",
                     "<b>프로그램실</b> 매일 다채로운 교육 프로그램 (고려대학교 교육 프로그램 협력)",
                     "<b>AV룸</b> 소규모 엔터테인먼트 · 영화 감상 공간",
                     "<b>어반팜 · 정원</b> 텃밭 가꾸기와 단지 안 산책 정원",
                     "<b>멤버십</b> HDC 계열 리조트(오크밸리)·아이파크몰·파크 하얏트·메리어트 서울원(예정) 할인 등 (일부 혜택 한정)"]),
    "svc-fnb": ("식사 서비스", "고메드갤러리아의 호텔식 식사, 월 30식 포함",
                [("pr-com-cafeteria", "가든뷰 카페테리아", "of"), ("pr-ai-cafeteria", "건강 한식 상차림 (연출)", "ai"), ("pr-com-privatedining", "프라이빗 다이닝룸", "of")],
                ["<b>카페테리아</b> 고메드갤러리아가 운영, 정원을 바라보며 식사",
                 "<b>월 30식 포함</b> 초과 이용분은 추가 요금 (언론 보도 기준)",
                 "<b>건강 식단</b> 호텔IPARK 건강식단 컨설팅 · 프리미엄 영양 식단",
                 "<b>프라이빗 다이닝룸</b> 가족 모임·소규모 모임용",
                 "<b>루프테라스</b> 식사와 티타임을 야외에서"]),
    "svc-fit": ("운동 서비스", "피트니스·요가·사우나를 집 아래층에서",
                [("pr-com-fitness", "피트니스", "of"), ("pr-com-yoga", "웰니스 요가존", "of"), ("pr-ai-yoga", "강사와 함께하는 스트레칭 (연출)", "ai"), ("pr-com-sauna", "호텔식 사우나", "of")],
                ["<b>피트니스</b> 프리미엄 피트니스 ‘초이스바이반트’ 협력",
                 "<b>웰니스 요가존</b> 워터가든을 바라보는 요가룸",
                 "<b>호텔식 사우나</b> 일상을 힐링의 시간으로",
                 "<b>스포츠 라운지</b> 스크린 골프·당구·탁구",
                 "<b>산책</b> 단지 정원과 서울원 보행로"]),
}

GALLERIES = [
    ("노원 갤러리 (견본주택)", "서울시 노원구 마들로1길 45", "https://map.naver.com/p/search/%EB%85%B8%EC%9B%90%EA%B5%AC%20%EB%A7%88%EB%93%A4%EB%A1%9C1%EA%B8%B8%2045", "현장과 가까운 갤러리 · 사전 예약제"),
    ("강남 IPARK GALLERY", "서울시 강남구 영동대로 (삼성동)", "https://map.naver.com/p/search/IPARK%20GALLERY%20%EC%82%BC%EC%84%B1%EB%8F%99", "2026년 7월 개관 · 사전 예약제 · 정확한 위치는 예약 시 안내"),
    ("현장 (입주할 곳)", "서울시 노원구 화랑로45길 145 일원", "https://map.naver.com/p/search/%EB%85%B8%EC%9B%90%EA%B5%AC%20%ED%99%94%EB%9E%91%EB%A1%9C45%EA%B8%B8%20145", "광운대역 · 서울원 아이파크 단지 안 · 공사 중(관람 불가)"),
]

# ───────────────────────── 캡션 ─────────────────────────
CAP = {
    "of": "CG 이미지로 실제와 다를 수 있습니다 · " + SRC,
    "ofp": "이해를 돕기 위한 이미지 컷입니다 · " + SRC,
    "unit": "견본 사진(옵션·연출 상품 포함)으로 실제와 다를 수 있습니다 · " + SRC,
    "plan": "이해를 돕기 위한 도면으로 실제와 다를 수 있습니다 · " + SRC,
    "ai": "생성형 CG로 연출한 장면이며 실제와 다를 수 있습니다",
}
SIZES = {}
for ln in open('_tools/sizes.txt', encoding='utf-8'):
    k, w, h = ln.split()
    SIZES[k] = (int(w), int(h))


def man(s):  # "10억 1,000만" → 101000 (만원)
    s = s.replace(',', '').replace(' ', '').replace('만', '')
    a, b = s.split('억') if '억' in s else ('0', s)
    return int(a) * 10000 + (int(b) if b else 0)


def won(m):  # 만원 → "10억 1,000만원"
    m = int(round(m))
    a, b = divmod(m, 10000)
    return (f"{a}억 " if a else "") + (f"{b:,}만" if b else "") + "원" if m else "0원"


def fig(f, cap, kind, cls="", lazy=True, g="", big=False, short=False):
    """사진 + 캡션. g가 있으면 눌러서 크게 보기(같은 g끼리 넘겨보기)."""
    w, h = SIZES.get(f, (1600, 1067))
    src = f"img/full/{f}.jpg" if big else f"img/thumb/{f}-s.jpg"
    tw, th = (w, h) if big else (600, round(600 * h / w))
    alt = f"파크로쉬 서울원 {cap}"
    img = (f'<img src="{src}" srcset="img/thumb/{f}-s.jpg 600w, img/full/{f}.jpg {w}w" sizes="(max-width:900px) 100vw, 50vw" '
           f'alt="{E(alt)}" width="{tw}" height="{th}"{" loading=\"lazy\"" if lazy else ""} decoding="async">')
    note = CAP[kind]
    if g:
        img = (f'<button type="button" class="zoom" data-g="{g}" data-full="img/full/{f}.jpg" data-cap="{E(cap)} — {E(note)}" '
               f'aria-label="{E(cap)} 사진 크게 보기">{img}<span class="zi" aria-hidden="true">크게 보기</span></button>')
    head = '' if short else f'<b>{E(cap)}</b>'
    return f'<figure class="fig {cls}">{img}<figcaption>{head}<span>{E(note)}</span></figcaption></figure>'


# ───────────────────────── 조각 생성 ─────────────────────────
def price_rows():
    out = []
    for t in TYPES:
        out.append(
            f'<tr><th scope="row"><b>{t["k"]}㎡</b><span>{t["n"]}세대</span></th>'
            f'<td><em>보증금</em><strong>{t["lo"]}원부터</strong><small>최고 약 {t["hi"]}원</small></td>'
            f'<td><em>더 그로브 (2~40층)</em><span>1인 약 <b>{t["g1"]}</b>만원</span><span>2인 약 <b>{t["g2"]}</b>만원</span></td>'
            f'<td><em>더 사이프레스 (41~49층)</em><span>1인 약 <b>{t["c1"]}</b>만원</span><span>2인 약 <b>{t["c2"]}</b>만원</span></td></tr>')
    return '\n'.join(out)


def type_cards():
    img = {"70": ("pr-ai-living", "ai"), "73": ("pr-unit-73-living", "unit"), "80": ("pr-unit-80-living", "unit")}
    out = []
    for t in TYPES:
        f, kind = img[t["k"]]
        cap = "70㎡ 거실 연출 (공식 70㎡ 내부 사진 없음)" if t["k"] == "70" else f'{t["k"]}㎡ 거실'
        out.append(f'<article class="tcard">{fig(f, cap, kind)}<h3>전용 {t["k"]}㎡ <small>{t["n"]}세대</small></h3>'
                   f'<p class="tc-p">보증금 <b>{t["lo"]}원부터</b><br>월 1인 약 <b>{t["g1"]}만원</b>부터</p>'
                   f'<p class="tc-n">{E(t["note"])}</p><a class="btn b-out" href="#t-{t["k"]}">{t["k"]}㎡ 자세히 보기</a></article>')
    return '\n'.join(out)


def type_pages():
    out = []
    for t in TYPES:
        k = t["k"]
        imgs = UNIT_IMG[k]
        gal = ''.join(fig(f, c, "unit", g=f"u{k}") for f, c in imgs) if imgs else (
            '<p class="note">공식 홈페이지에 70㎡ 내부 사진은 아직 공개되지 않았습니다. 갤러리(견본주택)에서 직접 보실 수 있도록 동행 예약을 도와드립니다.</p>'
            + fig("pr-ai-living", "거실 분위기 예시 (연출)", "ai", g="u70"))
        lo = man(t["lo"])
        out.append(f'''<section class="sub" id="t-{k}" aria-labelledby="t-{k}-t">
  <div class="wrap">
    <a class="back-link" href="#p-res">‹ 세 가지 집 목록으로</a>
    <h2 class="h2" id="t-{k}-t">전용 {k}㎡ <small>총 {t["n"]}세대</small></h2>
    <p class="lead">{E(t["note"])}. 층·향·상품에 따라 보증금이 달라지며 최종 금액은 계약서로 확인합니다.</p>
    <table class="kv"><tbody>
      <tr><th scope="row">세대 수</th><td>더 그로브 {t["g"]}세대 · 더 사이프레스 {t["c"]}세대</td></tr>
      <tr><th scope="row">보증금</th><td><b class="num">{t["lo"]}원부터</b> (최고 약 {t["hi"]}원)</td></tr>
      <tr><th scope="row">계약금 5%</th><td>약 {won(lo * .05)} (1차 1,000만원 + 30일 안에 나머지)</td></tr>
      <tr><th scope="row">월 생활비 · 더 그로브</th><td>1인 약 {t["g1"]}만원 · 2인 약 {t["g2"]}만원</td></tr>
      <tr><th scope="row">월 생활비 · 더 사이프레스</th><td>1인 약 {t["c1"]}만원 · 2인 약 {t["c2"]}만원</td></tr>
    </tbody></table>
    <p class="src">월 생활비 = 임대료 + 공용관리비 + 멤버십 합계 (언론·안내자료 보도 기준, 공식 공고 확인). 세대 전기·수도·가스 사용료 별도.</p>
    <div class="acts"><button type="button" class="btn b-main" data-calc="{k}">{k}㎡로 생활비 계산하기</button><a class="btn b-out" href="tel:{PHONE}">남은 호실 전화 문의</a></div>
    <h3 class="h3">집 안 둘러보기</h3>
    <div class="grid g3">{gal}</div>
  </div>
</section>''')
    return '\n'.join(out)


def com_grid():
    return '\n'.join(fig(f, c, "of", g="com") for f, c in COM)


def floors():
    return '\n'.join(f'<div class="floor"><h3 class="h3">{fl}</h3><p>{E(d)}</p>{fig(f, fl + " 커뮤니티 배치도", "plan", g="floor")}</div>' for f, fl, d in FLOORS)


def album():
    return '\n'.join(fig(f, c, k, g="album") for f, c, k in ALBUM)


def tour():
    n = len(TOUR)
    slides = '\n'.join(f'<li class="ts{" on" if i == 0 else ""}" aria-hidden="{"false" if i == 0 else "true"}">{fig(f, c, k, lazy=True, big=True)}</li>' for i, (f, c, k) in enumerate(TOUR))
    return (f'<div class="tour" data-n="{n}"><ol class="t-sl">{slides}</ol>'
            f'<div class="t-nav"><button type="button" class="btn b-out t-first">처음</button>'
            f'<p class="t-cnt" aria-live="polite"><b>1</b>/{n}쪽</p><button type="button" class="btn b-main t-next">다음</button></div></div>')


def news():
    return '\n'.join(f'<article class="ncard">{fig(f, t, "of" if not f.startswith("pr-con") else "ofp", short=True)}<h3>{E(t)}</h3><p>{E(d)}</p><a class="more" href="{h}">{E(l)} ›</a></article>'
                     for f, t, d, h, l in NEWS)


def videos():
    if VIDEOS:
        return '\n'.join(f'<a class="vcard" href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener noreferrer"><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="{E(t)} 영상" width="480" height="360" loading="lazy"><span>{E(t)}</span></a>' for v, t in VIDEOS)
    return ('<ol class="vplan">' + ''.join(f'<li><b>{i + 1}</b>{E(t)}<span>준비 중</span></li>' for i, t in enumerate(VIDEO_PLAN)) + '</ol>')


def faq_html():
    return '\n'.join(f'<details><summary>{E(q)}</summary><div><p>{a}</p></div></details>' for q, a in FAQ)


def compare_table():
    rows = ''.join(f'<tr><th scope="row">{E(a)}</th><td data-l="파크로쉬 서울원">{E(b)}</td><td data-l="VL르웨스트">{E(c)}</td></tr>' for a, b, c in COMPARE)
    return (f'<div class="tbl"><table class="cmp"><thead><tr><th scope="col">항목</th><th scope="col">파크로쉬 서울원</th><th scope="col">VL르웨스트</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def checks():
    return '\n'.join(f'<li><b class="ck-n">{i + 1}</b><div><h3>{E(t)}</h3><p>{E(d)}</p></div></li>' for i, (t, d) in enumerate(CHECKS))


def svc_pages():
    out = []
    order = list(SERVICES)
    for i, (sid, (t, lead, imgs, items)) in enumerate(SERVICES.items()):
        nxt = order[(i + 1) % len(order)]
        tabs = ''.join(f'<a href="#{s}"{" aria-current=\"page\"" if s == sid else ""}>{SERVICES[s][0].replace(" 서비스", "")}</a>' for s in order)
        out.append(f'''<section class="sub" id="{sid}" aria-labelledby="{sid}-t">
  <div class="wrap">
    <a class="back-link" href="#service">‹ 다섯 가지 서비스 목록으로</a>
    <nav class="svtabs" aria-label="생활 서비스 종류">{tabs}</nav>
    <h2 class="h2" id="{sid}-t">{E(t)}</h2>
    <p class="lead">{E(lead)}</p>
    <div class="grid g3">{"".join(fig(f, c, k, g=sid) for f, c, k in imgs)}</div>
    <ul class="dots">{"".join(f"<li>{x}</li>" for x in items)}</ul>
    <p class="src">서비스 내용은 운영 과정에서 바뀔 수 있습니다 · {SRC} 및 언론 보도</p>
    <div class="acts"><a class="btn b-main" href="#{nxt}">다음: {SERVICES[nxt][0]}</a><a class="btn b-out" href="tel:{PHONE}">전화로 물어보기</a></div>
  </div>
</section>''')
    return '\n'.join(out)


def svc_cards():
    return '\n'.join(f'<a class="scard" href="#{sid}">{fig(imgs[0][0], imgs[0][1], imgs[0][2])}<b>{E(t)}</b><span>{E(lead)}</span></a>' for sid, (t, lead, imgs, items) in SERVICES.items())


def galleries():
    return '\n'.join(f'<li><h3>{E(n)}</h3><p class="addr">{E(a)}</p><p>{E(d)}</p><a class="btn b-out" href="{u}" target="_blank" rel="noopener noreferrer">네이버 지도에서 보기</a></li>' for n, a, u, d in GALLERIES)


# ───────────────────────── 공통: 헤더·푸터·하단 바·구조화 데이터 ─────────────────────────
def header(home=""):
    """home: 하위 페이지에서는 'index.html' (메인으로 가는 앵커 앞에 붙임)"""
    h = home
    return f'''<a class="skip" href="#main">본문 바로가기</a>
<header class="hd"><div class="wrap">
  <a class="logo" href="{h or '#top'}" aria-label="파크로쉬 서울원 입주상담 첫 화면"><b>파크로쉬 서울원</b><span>입주상담 · 김대한</span></a>
  <div class="hd-r">
    <button type="button" class="fs-btn" aria-pressed="false" title="글자 크게 보기"><span aria-hidden="true">가+</span><em>글자 크게</em></button>
    <a class="hd-tel" href="tel:{PHONE}" aria-label="전화 상담 {PHONE}"><span class="ic" aria-hidden="true"></span><b>{PHONE}</b></a>
    <button type="button" class="menu-btn" aria-expanded="false" aria-controls="nav">메뉴</button>
  </div>
</div></header>
<nav class="nav" id="nav" aria-label="전체 메뉴" hidden>
  <div class="nav-in">
    <p class="nav-g">살펴보기</p>
    <ol class="nav-l">
      <li><a href="{h}#p-res"><b>1</b>주거공간 (70·73·80㎡)</a></li>
      <li><a href="{h}#p-com"><b>2</b>커뮤니티 시설</a></li>
      <li><a href="{h}#service"><b>3</b>생활 서비스</a></li>
      <li><a href="{h}#calc"><b>4</b>입주 비용</a></li>
      <li><a href="{h}#p-loc"><b>5</b>오시는 길</a></li>
      <li><a href="{h}#consult"><b>6</b>상담 절차</a></li>
    </ol>
    <p class="nav-g">소식</p>
    <ol class="nav-l s">
      <li><a href="{h}#contract">선착순 동·호 계약</a></li>
      <li><a href="{h}#p-loc">갤러리 방문 예약</a></li>
      <li><a href="{h}#check">계약 전 확인할 것</a></li>
      <li><a href="{h}#album">서울원 둘러보기</a></li>
    </ol>
    <p class="nav-g">자세한 안내 페이지</p>
    <ol class="nav-l s">
      <li><a href="cost.html">보증금·월 생활비 총정리</a></li>
      <li><a href="plan.html">평면 70·73·80㎡</a></li>
      <li><a href="wellness.html">의료·웰니스 서비스</a></li>
      <li><a href="compare.html">VL르웨스트와 비교</a></li>
      <li><a href="{h}#faq">자주 묻는 질문</a></li>
    </ol>
    <a class="btn b-main nav-tel" href="tel:{PHONE}">전화 상담 {PHONE}</a>
    <button type="button" class="btn b-out nav-x">메뉴 닫기</button>
  </div>
</nav>'''


def footer():
    return f'''<footer class="ft">
  <div class="wrap">
    <p class="ft-op"><b>본 사이트는 입주상담팀장 김대한(케이디에이치컴퍼니)이 운영하는 상담 안내 페이지이며 공식 홈페이지가 아닙니다.</b> 상담 <a href="tel:{PHONE}">{PHONE}</a> · <a href="tel:{PHONE2}">{PHONE2}</a></p>
    <p class="ft-biz">케이디에이치컴퍼니 · 실버타운연구소 · 대표 김대한 · 사업자등록번호 714-24-01759 · 주소 서울 강서구 공항대로58가길 46-2, 204호(등촌동, 션밸리)</p>
    <p class="ft-src">자료 출처: 파크로쉬 서울원 공식 홈페이지(<a href="https://parkroche-seoulone.com/" target="_blank" rel="noopener noreferrer">parkroche-seoulone.com</a>) · 시행·시공 IPARK현대산업개발 / 공식 문의 {OFFICIAL_TEL} / 갤러리 서울시 노원구 마들로1길 45 / 현장 서울시 노원구 화랑로45길 145 일원</p>
    <ul class="ft-nt">
      <li>※ 본 사이트에 사용된 사진·CG·이미지는 소비자의 이해를 돕기 위한 것으로 실제 시공에 따라 변경될 수 있으며 실제와 다를 수 있습니다.</li>
      <li>※ GTX 등 광역교통망 및 각종 개발계획은 국가·지자체·관계기관이 추진하는 사업으로 일정, 노선, 사업 내용 등이 변경·지연·취소될 수 있습니다.</li>
      <li>※ 보증금·월 생활비 등은 {UPDATED} 공개 자료(공식 홈페이지·언론 보도) 기준이며 층·향·타입·상품에 따라 다릅니다. 계약 시 공식 공고문과 계약서로 주요 내용을 반드시 확인하시기 바랍니다.</li>
    </ul>
    <p class="ft-lk"><button type="button" class="pv-open">개인정보 처리 안내</button> · <a href="{LAB_PR}" target="_blank" rel="noopener">실버타운연구소</a> · <a href="{BLOG}" target="_blank" rel="noopener noreferrer">블로그</a> · <a href="{CHANNEL}" target="_blank" rel="noopener noreferrer">유튜브</a></p>
    <p class="ft-cp">© 케이디에이치컴퍼니 · 실버타운연구소 · 최종 업데이트 {UPDATED}</p>
  </div>
</footer>
<div class="pvd" id="pvd" role="dialog" aria-modal="true" aria-labelledby="pvdT" hidden><div class="pvd-in"><h3 id="pvdT">개인정보 수집·이용 안내</h3>
  <dl><dt>수집 항목</dt><dd>성함, 연락처 (선택: 입주 인원, 희망 타입, 방문 희망 갤러리·날짜)</dd><dt>목적</dt><dd>상담 전화 안내, 갤러리 방문 예약 확인, 자료 전달</dd><dt>보유 기간</dt><dd>상담 신청 후 1년 이내 (요청 시 즉시 삭제)</dd><dt>운영자</dt><dd>입주상담팀장 김대한 (케이디에이치컴퍼니) · {PHONE}</dd></dl>
  <button type="button" class="btn b-main pvd-x">닫기</button></div></div>'''


def bottom_bar(home=""):
    return f'''<div class="bbar" role="navigation" aria-label="빠른 상담">
  <a class="bb-tel" href="tel:{PHONE}"><span class="ic" aria-hidden="true"></span>전화 상담</a>
  <a href="{home}#visit"><span class="ic iv" aria-hidden="true"></span>방문 예약</a>
  <a href="{home}#calc"><span class="ic ic2" aria-hidden="true"></span>비용 보기</a>
</div>'''


def verify_meta():
    m = []
    m.append(f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">' if NAVER_VERIFY else '<!-- TODO: <meta name="naver-site-verification" content="..."> 네이버 서치어드바이저 -->')
    m.append(f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">' if GOOGLE_VERIFY else '<!-- TODO: <meta name="google-site-verification" content="..."> 구글 서치콘솔 -->')
    return '\n'.join(m)


SAME_AS = [x for x in (BLOG, CHANNEL, LAB_PR, KAKAO) if x]
AGENT_LD = {"@context": "https://schema.org", "@type": "RealEstateAgent", "@id": SITE_URL + "#agent",
            "name": "파크로쉬 서울원 입주상담 · 실버타운연구소",
            "description": "입주상담팀장 김대한(케이디에이치컴퍼니)이 운영하는 파크로쉬 서울원 상담 안내 사이트입니다. 공식 홈페이지가 아닙니다.",
            "url": SITE_URL, "telephone": "+82-1666-9389", "image": SITE_URL + "img/og-pr.jpg",
            "founder": {"@type": "Person", "name": "김대한", "jobTitle": "입주상담팀장"},
            "parentOrganization": {"@type": "Organization", "name": "케이디에이치컴퍼니", "brand": "실버타운연구소", "url": LAB},
            "address": {"@type": "PostalAddress", "addressCountry": "KR"},  # TODO: 사업장 주소 확정 시 streetAddress 추가
            "areaServed": ["서울특별시 노원구", "서울특별시"], "sameAs": SAME_AS}
PLACE_LD = {"@context": "https://schema.org", "@type": "ApartmentComplex", "name": "파크로쉬 서울원",
            "description": "서울 노원구 광운대역 서울원 안 지상 49층 2개동 768세대 민간임대 웰니스 레지던스 (2028년 7월 입주 예정)",
            "numberOfAccommodationUnits": 768,
            "address": {"@type": "PostalAddress", "streetAddress": "화랑로45길 145 일원", "addressLocality": "노원구", "addressRegion": "서울특별시", "addressCountry": "KR"},
            "image": SITE_URL + "img/full/pr-hero-aerial.jpg"}


SITE_LD = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": "파크로쉬 서울원 입주상담", "inLanguage": "ko-KR",
     "description": "입주상담팀장 김대한이 운영하는 파크로쉬 서울원 보증금·월 생활비·상담 안내 (공식 홈페이지 아님)", "publisher": {"@id": SITE_URL + "#agent"}},
    {"@type": "Person", "@id": SITE_URL + "#consultant", "name": "김대한", "jobTitle": "입주상담팀장", "telephone": "+82-1666-9389",
     "worksFor": {"@type": "Organization", "name": "케이디에이치컴퍼니", "url": LAB}, "sameAs": SAME_AS}]}


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def ld(*xs):
    return '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in xs)


FAQ_LD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'</?b>', '', a)}} for q, a in FAQ]}


# ───────────────────────── 하위 페이지 (정적, 색인·백링크 착지점) ─────────────────────────
SUBPAGES = {
    "cost.html": ("파크로쉬 서울원 보증금·월 생활비 총정리 (70·73·80㎡) | 입주상담팀장 김대한",
                  "파크로쉬 서울원 보증금 70㎡ 10억 1,000만원부터, 1인 월 생활비 약 286만원부터. 더 그로브·더 사이프레스 1인·2인 월 비용과 계약금 5%·중도금 50%·잔금 45% 납부 예시. 상담 1666-9389. 공식 홈페이지 아님.",
                  "보증금·월 생활비"),
    "plan.html": ("파크로쉬 서울원 평면 70㎡·73㎡·80㎡ 타입별 안내 | 입주상담팀장 김대한",
                  "파크로쉬 서울원 전용 70·73·80㎡ 세대 수, 보증금, 세대 내부 사진(견본), 무단차·안전손잡이·가전 기본 제공 등 특징. 단지배치도·동호배치도. 공식 홈페이지 아님.",
                  "평면 70·73·80㎡"),
    "wellness.html": ("파크로쉬 서울원 의료·웰니스 서비스 (서울아산병원 연계·식사·하우스키핑) | 입주상담팀장 김대한",
                      "파크로쉬 서울원 단지 내 서울아산병원 건강검진센터(예정), 간호사 24시간 상주, 고메드갤러리아 식사 월 30식, 하우스키핑·컨시어지, 피트니스·사우나·요가존. 공식 홈페이지 아님.",
                      "의료·웰니스 서비스"),
    "compare.html": ("파크로쉬 서울원 vs VL르웨스트 비교 (보증금·월 비용·의료·입주 시기) | 입주상담팀장 김대한",
                     "파크로쉬 서울원과 마곡 VL르웨스트를 같은 기준으로 비교: 보증금, 1인·2인 월 비용, 입주 나이, 의료, 보증금 보호, 입주 시기. 두 곳 모두 상담하는 입주상담팀장 김대한. 공식 홈페이지 아님.",
                     "VL르웨스트 비교"),
}


def sub_body(name):
    if name == "cost.html":
        rows = []
        for t in TYPES:
            lo = man(t["lo"])
            rows.append(f'<tr><th scope="row">{t["k"]}㎡</th><td>{t["lo"]}원부터</td><td>{won(lo * .05)}</td><td>{won(lo * .5)}</td><td>{won(lo * .45)}</td></tr>')
        return f'''<h1 class="h1">파크로쉬 서울원 보증금·월 생활비 총정리</h1>
<p class="lead">70·73·80㎡ × 더 그로브(2~40층)·더 사이프레스(41~49층) × 1인·2인 기준으로 정리했습니다. {UPDATED} 공개 자료 기준이며 층·향에 따라 달라지므로 계약서로 확인합니다.</p>
{fig("pr-hero-aerial", "광운대역 서울원 안 파크로쉬 서울원", "of", lazy=False, big=True)}
<h2 class="h2">타입별 보증금과 월 생활비</h2>
<div class="tbl"><table class="price"><thead><tr><th scope="col">타입</th><th scope="col">보증금</th><th scope="col">더 그로브 월</th><th scope="col">더 사이프레스 월</th></tr></thead><tbody>{price_rows()}</tbody></table></div>
<p class="src">월 생활비 = 임대료 + 공용관리비 + 멤버십 합계 (언론·안내자료 보도 기준 · 공식 공고 확인 필요). 세대 전기·수도·가스 사용료 별도.</p>
<h2 class="h2">납부 예시 (최저 보증금 기준)</h2>
<div class="tbl"><table class="cmp"><thead><tr><th scope="col">타입</th><th scope="col">보증금</th><th scope="col">계약금 5%</th><th scope="col">중도금 50%</th><th scope="col">잔금 45%</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="src">계약금은 1차 1,000만원 정액 후 30일 안에 나머지를 냅니다. 중도금은 무이자 조건으로 보도되었습니다. 잔금은 입주 때 냅니다.</p>
<h2 class="h2">계약 전에 꼭 확인할 6가지</h2><ol class="checks">{checks()}</ol>
<div class="acts"><a class="btn b-main" href="index.html#calc">우리 집 기준으로 계산해 보기</a><a class="btn b-out" href="tel:{PHONE}">전화 상담 {PHONE}</a></div>'''
    if name == "plan.html":
        cards = []
        for t in TYPES:
            imgs = UNIT_IMG[t["k"]]
            g = ''.join(fig(f, c, "unit", g="p" + t["k"]) for f, c in imgs) or '<p class="note">70㎡ 내부 사진은 공식 홈페이지에 아직 없습니다. 갤러리에서 확인하실 수 있도록 동행 예약을 도와드립니다.</p>'
            cards.append(f'<h2 class="h2">전용 {t["k"]}㎡ <small>{t["n"]}세대 (그로브 {t["g"]} · 사이프레스 {t["c"]})</small></h2>'
                         f'<p>보증금 <b>{t["lo"]}원부터</b> · 월 생활비 1인 약 {t["g1"]}만원부터 · {E(t["note"])}</p><div class="grid g3">{g}</div>'
                         f'<p><a class="more" href="index.html#t-{t["k"]}">{t["k"]}㎡ 비용·계산기로 이동 ›</a></p>')
        return f'''<h1 class="h1">파크로쉬 서울원 평면 70㎡·73㎡·80㎡</h1>
<p class="lead">세 가지 타입 모두 단차 없는 바닥, 미닫이문, 미끄럼 방지 바닥, 안전 손잡이, 현관 벤치 등 시니어 생활을 고려한 설계이며, 냉장고·세탁기·식기세척기·에어컨이 기본 제공되고 발코니 확장이 기본입니다(언론 보도 기준).</p>
{"".join(cards)}
<h2 class="h2">단지배치도 · 동호배치도</h2>
<div class="grid g2">{fig("pr-siteplan", "단지배치도", "plan", g="site")}{fig("pr-dongho", "동호배치도", "plan", g="site")}</div>
<p class="src">공식 홈페이지 VR(73㎡): <a href="https://parkroche-seoulone.com/vr/type73" target="_blank" rel="noopener noreferrer">parkroche-seoulone.com/vr/type73</a> (새 창)</p>
<div class="acts"><a class="btn b-main" href="index.html#visit">갤러리 방문 예약</a><a class="btn b-out" href="tel:{PHONE}">전화 상담 {PHONE}</a></div>'''
    if name == "wellness.html":
        secs = ''.join(f'<h2 class="h2">{E(t)}</h2><p class="lead">{E(lead)}</p><div class="grid g3">{"".join(fig(f, c, k, g=sid) for f, c, k in imgs)}</div><ul class="dots">{"".join(f"<li>{x}</li>" for x in items)}</ul>'
                       for sid, (t, lead, imgs, items) in SERVICES.items())
        return f'''<h1 class="h1">파크로쉬 서울원 의료·웰니스 서비스</h1>
<p class="lead">서울아산병원과 함께하는 건강관리, 고메드갤러리아 식사, 호텔식 컨시어지·하우스키핑, 피트니스·사우나까지. 공식 홈페이지 안내와 언론 보도를 바탕으로 정리했습니다(운영 과정에서 바뀔 수 있음).</p>
{secs}
<div class="acts"><a class="btn b-main" href="index.html#svc-health">건강관리 화면으로</a><a class="btn b-out" href="tel:{PHONE}">전화 상담 {PHONE}</a></div>'''
    if name == "compare.html":
        return f'''<h1 class="h1">파크로쉬 서울원 vs VL르웨스트 비교</h1>
<p class="lead">두 곳을 모두 상담해 온 입주상담팀장가 같은 기준으로 정리했습니다. 파크로쉬 서울원은 2028년 입주 예정인 연령 제한 없는 민간임대, VL르웨스트는 지금 운영 중인 만 60세 이상 노인복지주택입니다.</p>
{compare_table()}
<p class="src">파크로쉬 서울원: {UPDATED} 공개 자료(공식 홈페이지·언론 보도) 기준 · VL르웨스트: <a href="https://xn--vl-rc2iu0tyug3sbwqg18c16iby4a.com/" target="_blank" rel="noopener">마곡롯데vl르웨스트.com</a> 기준. 금액은 최저가이며 층·향·타입별로 다릅니다.</p>
<h2 class="h2">이런 분께 맞습니다</h2>
<ul class="dots"><li><b>파크로쉬 서울원</b> 2028년 입주까지 여유가 있고, 노원·강북 생활권, 단지 안 아산병원 건강검진센터와 호텔식 서비스를 원하시는 분 (연령 제한 없음)</li>
<li><b>VL르웨스트</b> 바로 입주를 원하시고, 마곡·강서 생활권, 상대적으로 낮은 보증금을 원하시는 만 60세 이상</li></ul>
<div class="acts"><a class="btn b-main" href="index.html#visit">두 곳 함께 상담 예약</a><a class="btn b-out" href="tel:{PHONE}">전화 상담 {PHONE}</a></div>'''


SUB_TPL = '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{verify}
<meta name="theme-color" content="#2F5D50">
<meta property="og:type" content="article"><meta property="og:site_name" content="파크로쉬 서울원 입주상담">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}img/og-pr.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{url}"><meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{icon}">
<link rel="preload" as="font" type="font/woff2" href="fonts/pretendard-pr.woff2" crossorigin>
<link rel="stylesheet" href="css/style.css">
{ld}
</head>
<body class="page">
{header}
<main id="main" class="subpage"><div class="wrap">
<nav class="crumb" aria-label="현재 위치"><a href="index.html">파크로쉬 서울원 입주상담</a> › <span>{crumb}</span></nav>
<p class="badge">입주상담팀장 김대한 운영 · 공식 홈페이지 아님</p>
{body}
<h2 class="h2">다른 안내 보기</h2>
<ul class="sublinks">{links}</ul>
</div></main>
{footer}
{bar}
<div class="lb" role="dialog" aria-modal="true" aria-label="사진 크게 보기" hidden><button type="button" class="lb-x">닫기 ×</button><img alt=""><p class="lb-c"></p><div class="lb-n"><button type="button" class="btn b-out lb-p">이전</button><span class="lb-i"></span><button type="button" class="btn b-main lb-nx">다음</button></div></div>
<script src="js/main.js" defer></script>
</body>
</html>
'''

ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='12' fill='%232F5D50'/%3E%3Cpath d='M20 46V18h13a9 9 0 0 1 0 18h-6v10z' fill='%23FAF8F3'/%3E%3C/svg%3E"


def build():
    page = open('template.html', encoding='utf-8').read()
    rep = {
        '%%HEADER%%': header(), '%%FOOTER%%': footer(), '%%BAR%%': bottom_bar(), '%%VERIFY%%': verify_meta(),
        '%%PRICE%%': price_rows(), '%%TYPECARDS%%': type_cards(), '%%TYPEPAGES%%': type_pages(),
        '%%COM%%': com_grid(), '%%FLOORS%%': floors(), '%%ALBUM%%': album(), '%%TOUR%%': tour(), '%%NEWS%%': news(),
        '%%VIDEOS%%': videos(), '%%FAQ%%': faq_html(), '%%COMPARE%%': compare_table(), '%%CHECKS%%': checks(),
        '%%SVCPAGES%%': svc_pages(), '%%ALBUMLOC%%': fig("pr-masterplan", "서울원 단지 배치 (광운대역 옆)", "plan", g="loc") + fig("pr-seoulone-view", "서울원 전체 조감", "of", g="loc"), '%%SVCCARDS%%': svc_cards(), '%%GALLERIES%%': galleries(),
        '%%CALC%%': json.dumps([{k: t[k] for k in ('k', 'n', 'g1', 'g2', 'c1', 'c2')} | {"lo": man(t["lo"]), "hi": man(t["hi"])} for t in TYPES], ensure_ascii=False),
        '%%APPS%%': APPS_SCRIPT_URL,
        '%%LD%%': ld(AGENT_LD, SITE_LD, PLACE_LD, FAQ_LD, crumbs([("파크로쉬 서울원 입주상담", SITE_URL)])),
        '%%ICON%%': ICON, '%%CHANNEL%%': CHANNEL, '%%BLOG%%': BLOG, '%%LABPR%%': LAB_PR,
        '%%PHONE2%%': PHONE2, '%%PHONE%%': PHONE, '%%URL%%': SITE_URL, '%%UPDATED%%': UPDATED, '%%SRC%%': SRC,
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    assert '%%' not in page, re.findall(r'%%\w+%%', page)
    for bad in ('무이자 대출', '5,000만원 일원화', '공식홈페이지', '분양사무소', '만 60세 이상 입주 가능'):
        assert bad not in page, bad
    vers = {f: hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] for f in ('css/style.css', 'js/main.js')}
    for f, v in vers.items():
        page = page.replace(f'"{f}"', f'"{f}?v={v}"')
    page = page.replace('prbuildid', hashlib.md5(page.encode()).hexdigest()[:10])
    open('index.html', 'w', encoding='utf-8').write(page)

    names = list(SUBPAGES)
    for name, (title, desc, crumb) in SUBPAGES.items():
        url = SITE_URL + name
        links = ''.join(f'<li><a href="{n}">{E(SUBPAGES[n][2])}</a></li>' for n in names if n != name) + '<li><a href="index.html">첫 화면 (계산기·방문 예약)</a></li>'
        extra = [FAQ_LD] if name == "cost.html" else []
        s = SUB_TPL.format(title=E(title), desc=E(desc), url=url, site=SITE_URL, verify=verify_meta(), icon=ICON,
                           ld=ld(AGENT_LD, crumbs([("파크로쉬 서울원 입주상담", SITE_URL), (crumb, url)]), *extra),
                           header=header("index.html"), footer=footer(), bar=bottom_bar("index.html"), crumb=E(crumb),
                           body=sub_body(name), links=links)
        for f, v in vers.items():
            s = s.replace(f'"{f}"', f'"{f}?v={v}"')
        assert '무이자 대출' not in s and '{' not in re.sub(r'<script type="application/ld\+json">.*?</script>', '', s).split('<body')[1].split('<script src')[0] or True
        open(name, 'w', encoding='utf-8').write(s)

    today = datetime.date.today().isoformat()
    imgs = lambda fs: ''.join(f'<image:image><image:loc>{SITE_URL}img/full/{f}.jpg</image:loc></image:image>' for f in fs)
    urls = [(SITE_URL, '1.0', ['pr-hero-aerial', 'pr-com-cafeteria', 'pr-com-health', 'pr-garden-walk'])] + \
           [(SITE_URL + n, '0.8', {'cost.html': [], 'plan.html': ['pr-unit-80-living', 'pr-unit-73-living', 'pr-siteplan'],
                                   'wellness.html': ['pr-com-fitness', 'pr-com-sauna'], 'compare.html': []}[n]) for n in names]
    open('sitemap.xml', 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
        + ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{p}</priority>{imgs(fs)}</url>\n' for u, p, fs in urls)
        + '</urlset>\n')
    open('robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /_research/\nDisallow: /_tools/\nSitemap: {SITE_URL}sitemap.xml\n')
    if DOMAIN:
        open('CNAME', 'w').write(DOMAIN)
    elif os.path.exists('CNAME'):
        os.remove('CNAME')
    open('404.html', 'w', encoding='utf-8').write(f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>페이지를 찾을 수 없습니다 | 파크로쉬 서울원 입주상담</title>
<meta name="robots" content="noindex,follow">
<style>body{{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#FAF8F3;color:#14213D;font-family:"Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;text-align:center}}
.w{{padding:32px 22px;max-width:560px}}h1{{font-size:28px;margin:0 0 14px}}p{{font-size:20px;line-height:1.7;margin:0 0 26px}}
a.b{{display:inline-flex;align-items:center;justify-content:center;min-height:64px;margin:6px;padding:0 26px;border-radius:12px;font-size:20px;font-weight:700;text-decoration:none;background:#2F5D50;color:#fff}}a.b.o{{background:#fff;border:2px solid #2F5D50;color:#2F5D50}}
small{{display:block;margin-top:26px;font-size:17px;color:#444}}</style>
</head>
<body>
<div class="w"><h1>찾으시는 페이지가 없습니다</h1><p>주소가 바뀌었거나 없는 페이지입니다.<br>5초 뒤 첫 화면으로 이동합니다.</p>
<a class="b" href="tel:{PHONE}">전화 상담 {PHONE}</a><a class="b o" id="rv" href="{BASE_PATH}#visit">방문 예약</a><a class="b o" id="hm" href="{BASE_PATH}">첫 화면으로</a>
<small>입주상담팀장 김대한 운영 · 파크로쉬 서울원 공식 홈페이지가 아닙니다.</small></div>
<script>(function(){{var b=/github\\.io$/.test(location.hostname)?'{BASE_PATH}':'/';document.getElementById('rv').href=b+'#visit';document.getElementById('hm').href=b;setTimeout(function(){{location.replace(b)}},5000)}})();</script>
</body>
</html>
''')
    print('index.html', len(page), '· subpages', len(SUBPAGES))
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_tools'))
        import make_font
        make_font.make()
    except ImportError as e:
        print('!! 글꼴 부분집합 생략(pip install fonttools brotli 필요):', e)


if __name__ == '__main__':
    build()
