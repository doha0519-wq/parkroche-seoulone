# -*- coding: utf-8 -*-
"""_research 원본(공식 이미지·생성 CG) → 사이트용 img/·media/ 로 변환.
실행: python3 _tools/prep_images.py  (저장소 최상위에서)
- 공식 이미지: 자료 파크로쉬 서울원 공식 홈페이지(IPARK현대산업개발). 캡션은 build.py에서 붙임.
- 생성 CG(1024 정사각): 3:2로 크롭. 남산타워가 보이는 위쪽을 잘라 냄(노원구에서 보이지 않는 풍경).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = '_research'
OF = R + '/official_img/'
CG = R + '/cg/'
T = os.path.dirname(os.path.abspath(__file__))

OFFICIAL = {  # 출력이름: 원본
    'pr-hero-aerial': 'svis1.jpg', 'pr-garden-aerial': 'svis2.jpg', 'pr-rooftop-dusk': 'svis3.jpg',
    'pr-lobby-entry': 'svis4.jpg', 'pr-garden-walk': 'svis7.jpg', 'pr-seoulone-view': 'cg-img1.jpg',
    'pr-seoulone-street': 'cg-img2.jpg', 'pr-tower': 'overview-img.jpg', 'pr-masterplan': 'complex-map-new.jpg',
    'pr-siteplan': 'unit1-img1-zoom.jpg', 'pr-dongho': 'unit2-img1.jpg',
    'pr-floor-2f': 'sub-floor-img1.png', 'pr-floor-1f': 'sub-floor-img2.png', 'pr-floor-b1': 'sub-floor-img3.png',
    'pr-com-rooftop': 'sub-cg1.jpg', 'pr-com-lobby': 'sub-cg2-1.jpg', 'pr-com-library': 'sub-cg2-2.jpg',
    'pr-com-cafeteria': 'sub-cg2-3.jpg', 'pr-com-yoga': 'sub-cg2-4.jpg', 'pr-com-urbanfarm': 'sub-cg2-5.jpg',
    'pr-com-dropoff': 'sub-cg3-1.jpg', 'pr-com-sauna': 'sub-cg3-2.jpg', 'pr-com-golf': 'sub-cg3-3.jpg',
    'pr-com-fitness': 'sub-cg3-4.jpg', 'pr-com-program': 'sub-cg3-5.jpg', 'pr-com-health': 'sub-cg3-6.jpg',
    'pr-com-av': 'sub-cg3-7.jpg', 'pr-com-privatedining': 'community-img1-3.jpg',
    'pr-med-app': 'medical-img02.jpg', 'pr-med-doctor': 'medical-img03.jpg', 'pr-med-er': 'medical-img04.jpg',
    'pr-con-chef': 'concierge-img1.jpg', 'pr-con-housekeeping': 'concierge-img2.jpg', 'pr-con-desk': 'concierge-img3.jpg',
    'pr-con-asset': 'concierge-img4.jpg', 'pr-mem-resort': 'membership-img1.jpg', 'pr-mem-fitness': 'membership-img2.jpg',
    'pr-mem-mall': 'membership-img3.jpg', 'pr-mem-hotel': 'membership-img4.jpg', 'pr-mem-shopping': 'membership-img5.jpg',
    'pr-unit-80-living': 'unit-livingroom-img01.jpg', 'pr-unit-73-living': 'unit-livingroom-img02.jpg',
    'pr-unit-80-dining': 'unit-diningroom-img01.jpg', 'pr-unit-73-dining': 'unit-diningroom-img02.jpg',
    'pr-unit-80-bed': 'unit-bedroom-img01.jpg', 'pr-unit-80-alpha': 'unit-bedroom-img02.jpg',
    'pr-unit-80-closet': 'unit-bedroom-img03.jpg', 'pr-unit-73-bed': 'unit-bedroom-img04.jpg',
    'pr-unit-80-bath': 'unit-bathroom-img01.jpg', 'pr-unit-73-bath': 'unit-bathroom-img02.jpg',
    'pr-design-arch': 'architect-img1.jpg', 'pr-design-land': 'partner-img1.jpg', 'pr-design-int': 'interior-img1.jpg',
}
AI = {  # 출력이름: (원본, 3:2 크롭 시작 y)  — 1024x683 영역
    'pr-ai-cafeteria': ('cafeteria_dining.jpg', 300), 'pr-ai-living': ('unit_living_80.jpg', 320),
    'pr-ai-rooftop': ('rooftop_terrace.jpg', 341), 'pr-ai-consult': ('consult_scene.jpg', 200),
    'pr-ai-lobby': ('lobby_lounge.jpg', 220), 'pr-ai-health': ('health_care_room.jpg', 200),
    'pr-ai-yoga': ('fitness_yoga.jpg', 220), 'pr-ai-spa': ('sauna_spa.jpg', 200),
}


def save(im, path, maxw, q=80, limit=300):
    im = im.convert('RGB')
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    while True:
        im.save(path, 'JPEG', quality=q, optimize=True, progressive=True)
        if os.path.getsize(path) <= limit * 1024 or q <= 50:
            return im.size
        q -= 5


def flat(p):
    im = Image.open(p)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); return bg
    return im.convert('RGB')


sizes = {}
for out, src in OFFICIAL.items():
    im = flat(OF + src)
    big = out in ('pr-siteplan', 'pr-dongho')
    sizes[out] = save(im, f'img/full/{out}.jpg', 1600, limit=600 if big else 300)
    save(im, f'img/thumb/{out}-s.jpg', 600, q=76, limit=80)
for out, (src, y) in AI.items():
    im = flat(CG + src).crop((0, y, 1024, y + 683))
    sizes[out] = save(im, f'img/full/{out}.jpg', 1600)
    save(im, f'img/thumb/{out}-s.jpg', 600, q=76, limit=80)

# 히어로 포스터: PC 16:9 (공식 조감도), 모바일 9:16 (공식 타워 투시도)
h = flat(OF + 'svis1.jpg')  # 1920x960
save(h, 'media/hero-poster.jpg', 1600, q=66, limit=170)
t = flat(OF + 'overview-img.jpg')  # 670x968
cw = round(968 * 9 / 16)
t = t.crop(((670 - cw) // 2, 0, (670 - cw) // 2 + cw, 968)).resize((450, 800), Image.LANCZOS)  # 느린 3G 3초 목표로 60KB 안쪽
save(t, 'media/hero-poster-m.jpg', 450, q=55, limit=68)

# OG 이미지 1200x630
F = lambda w, s: ImageFont.truetype(f'{T}/Pretendard-{w}.otf', s)
og = flat(OF + 'svis1.jpg').resize((1260, 630), Image.LANCZOS).crop((30, 0, 1230, 630))
d = ImageDraw.Draw(og, 'RGBA')
d.rectangle((0, 0, 700, 630), fill=(20, 33, 61, 222))
d.text((60, 70), '파크로쉬 서울원', font=F('ExtraBold', 64), fill='white')
d.text((60, 155), '보증금 · 월 생활비 총정리', font=F('Bold', 44), fill=(255, 236, 196))
d.line((60, 232, 640, 232), fill=(199, 164, 98), width=3)
d.text((60, 262), '70㎡ 보증금 10억 1,000만원부터', font=F('Bold', 36), fill='white')
d.text((60, 314), '1인 월 생활비 약 286만원부터', font=F('Bold', 36), fill='white')
d.text((60, 400), '상담 1666-9389', font=F('ExtraBold', 46), fill=(255, 236, 196))
d.text((60, 520), '입주상담사 김대한 운영 · 공식 홈페이지 아님', font=F('Medium', 24), fill=(230, 230, 230))
d.text((60, 556), '이미지: 공식 홈페이지 CG(IPARK현대산업개발) · 실제와 다를 수 있음', font=F('Medium', 20), fill=(200, 200, 200))
og.save('img/og-pr.jpg', 'JPEG', quality=84, optimize=True)

with open('_tools/sizes.txt', 'w') as f:
    for k, v in sizes.items():
        f.write(f'{k} {v[0]} {v[1]}\n')
print(len(sizes), 'images')
