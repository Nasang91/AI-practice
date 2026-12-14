# 기능 체크리스트 — bakerydemo (유저 화면 · 외부 연동 API)

- **목적:** 올리기 전(2022 판)의 동작을 기능 ID별로 고정한다. 이 체크리스트가 4~5단계에서 Fixture · Factory · Parameterized 테스트로 확장된다.
- **읽는 사람이 할 판단:** ① 기능이 빠지거나 겹치지 않았나 ② 「버그 의심」 · 「미확인」을 지킬 동작에 넣을지 ③ 정답 값이 맞나.
- **범위:** 유저가 쓰는 화면 · 외부 연동 API · 화면에 안 보이는 결과(문의 기록 · 메일 · 검색 기록). 관리자 화면(`/admin/`)은 뺐다. 앱 코드 · 테스트는 만들지도 고치지도 않았다.
- **근거:** 모두 코드(파일:줄)를 읽고 **복사본 DB로 실제 실행**한 결과다(`bakerydemodb`를 복사해 돌렸다). 실행 환경: Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10 · 서버 시각 UTC · Site `127.0.0.1:8000`. 요청 · 이전 체크리스트: `notes/request.md` · `notes/keep.md`.
- **표기:** 🔶 버그 의심(지금 동작이 의도와 달라 보임 — 사람이 정한다) · ❓ 미확인(실행하지 못함 — 이유 적음). ID 규칙은 `CLAUDE.md` 「ID 컨벤션」.

## 0. 기준 데이터 (실행으로 확인한 값)

| 데이터 | 값 |
|---|---|
| 페이지 | 30개(루트 제외): 홈 1 · 빵 목록 1 + 빵 11 · 매장 목록 1 + 매장 6 · 블로그 목록 1 + 글 6 · 갤러리 · 문의 · About 각 1. 모두 공개 |
| 메뉴 항목(`show_in_menus`) | 빵(`/breads/`) · 매장(`/locations/`) · 블로그(`/blog/`) · 갤러리(`/gallery/`) · 문의(`/contact-us/`) · About(`/about/`) — 이 순서. 자식 메뉴 없음 |
| 이미지 · 문서 | 이미지 37 · 문서 0 · 갤러리 컬렉션 `Bakeries` 11장 |
| 블로그 글 6편(날짜 · 태그 · 저자) | Icelandic Baking Show(03-21 · grain, fermentation · Lightnin' Hopkins) · Desserts with Benefits(02-24 · dessert · Olivia Ava) · Bread and Circuses(02-14 · yeast, fire · Olivia Ava) · Joy of (Baking) Soda(02-08 · grain, soda, yeast · Hopkins, Roberta Johnson) · Sliced Bread(02-02 · sandwich, baking · Johnson, Hopkins) · Wild Yeast(01-12 · yeast, fermentation · Johnson) |
| 태그 | DB 13개, 글에 쓰이는 것 8개(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast). `yeast` = 3편 |
| 매장 6곳 | Akranes · Hof(주소 slug `new-york`) · Höfn · Reykjavik · Selfoss(slug `wellington`) · Vik(slug `london`). 일요일 휴무가 대부분(Hof는 토 · 일, Selfoss는 화 · 일, Vik는 금) |
| 영업시간 예(Reykjavik) | 월 09–18 · 화 09–20 · 수 06–18 · 목 09–22 · 금 09–18 · 토 09–13 · 일 휴무(`closed`, 시각 없음) |
| 문의 양식 | Subject · Your Name · Your Email · Purpose(Comment/Question/Feedback) · Body — 모두 필수. 받는 us@example.com · 보내는 you@example.com · 제목 「Contact message from Wagtail Demo site」. 제출 기록 1건 |
| 푸터 문구 · 사람(People) | 1건 · 4명 |
| 검색 기록(Query) | 있음(검색할 때마다 `hits` 증가) |

## 1. 기능 목록

열 설명: **사전 조건**(필요한 데이터 · 상태) / **입력 · 행동** / **기대 결과**(외부에서 보이는 것). 데이터의 종류 · 구조 · 제약은 3절.

### MENU — 메뉴 · 탐색

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-MENU-001 | 모든 화면 위에 메뉴 6개가 순서대로 나오고 누르면 그 화면으로 간다 | 홈의 자식 중 `show_in_menus` 페이지 6개 | 아무 화면을 연다(홈 · 상세 · 검색 포함) | 빵 · 매장 · 블로그 · 갤러리 · 문의 · About 링크 6개, 같은 순서 | `navigation_tags.py:40-55`, `top_menu.html:4-13` |
| F-MENU-002 | 지금 보는 섹션의 메뉴 항목에 `active`가 붙는다 | — | `/blog/wild-yeast/`를 연다 | 블로그 항목만 `active` | `navigation_tags.py:48` |
| F-MENU-003 | 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고 다시 누르면 닫힌다 | 브라우저(좁은 창), Bootstrap 3 collapse + jQuery 1.12 | ☰ 클릭 | `#main-navigation`이 펼쳐진다 / 접힌다 | `header.html:8,23`, `base.html:42-43` · ❓ Django 테스트로 불가 — 브라우저 자동화 필요 |
| F-MENU-004 | 로고를 누르면 홈(`/`)으로 간다 | — | 로고 클릭 | `/` 이동 | `header.html:7` |
| F-MENU-005 | 위 검색창에 말을 넣어 보내면 `/search?q=…`로 간다 | — | `q=bread` 전송 | 검색 결과 화면(F-SEARCH-001). `/search` → `/search/`로 301 | `header.html:15-16`, `urls.py:21` · ❓ 돋보기 아이콘(`<a href="#">`)은 JS가 없어 동작 확인 불가 |
| F-MENU-006 | 상세 · 목록 화면에 홈 아이콘 + 상위 경로 breadcrumb이 나오고 홈에서는 안 나온다 | 깊이 3 이상 페이지 | `/breads/anpan/` / `/` | 홈 > Breads > Anpan(마지막은 링크 없음) / 홈은 breadcrumb 없음 | `navigation_tags.py:79-91`, `breadcrumbs.html` |
| F-MENU-007 | 하위 메뉴가 있는 항목은 드롭다운으로 자식을 보여 준다 | 메뉴에 들어가는 자식이 있는 메뉴 페이지 | — | 지금 데이터에서는 해당 없음 | ❓ 코드만 있음(`top_menu_children.html`) — 데이터를 만들어 확인해야 함 |

### HOME — 홈

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-HOME-001 | 히어로에 제목 · 소개 문구 · CTA 링크가 나온다 | 홈의 `hero_text` · `hero_cta`(「Learn more about Wagtail」) · `hero_cta_link`(About) | `/` | 제목 「Welcome to the Wagtail Bakery!」, CTA가 About으로 링크. CTA 링크가 없으면 글자만 | `home_page.html:12-23` |
| F-HOME-002 | 소개(promo) 영역에 이미지 · 제목 · 문구가 나온다 | promo 필드 | `/` | 「Our most excellent bread」 | `home_page.html:29-37` |
| F-HOME-003 | 추천 구역 1·2·3이 각각 지정한 섹션의 자식을 4개 · 3개 · 6개까지 보여 준다 | 구역 1=Breads(11) · 2=Locations(6) · 3=Blog(6) | `/` | 빵 4개 · 매장 3개(소개 15단어) · 글 6개, 제목 링크. 구역 제목 표시 | `home_page.html:43,83,108` · 🔶 모델 도움말은 「three child items」(구역 1)이라 쓰였지만 템플릿은 4개 |
| F-HOME-004 | 홈 본문(StreamField)이 있으면 나온다 | `body` 1블록 | `/` | 본문 표시 | `home_page.html:65-75` |

### BLOG — 블로그

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-BLOG-001 | 글 목록은 발행일 내림차순으로 6편이 모두 나온다 | 글 6편 | `/blog/` | Icelandic → Desserts → Bread and Circuses → Soda → Sliced Bread → Wild Yeast | `blog/models.py:170-175` |
| F-BLOG-002 | 글 카드에 이미지 · 제목 · 소개(15단어) · 날짜 · 저자가 나온다 | 글의 저자 1명 이상 | `/blog/` | 카드마다 「날짜 by 저자1, 저자2」 | `blog_index_page.html:27-45` |
| F-BLOG-003 | 목록 위에 쓰이는 태그 8개가 나온다 | — | `/blog/` | 태그 링크 8개(`/blog/tags/<slug>`), 글자순 | `blog/models.py:213-219` |
| F-BLOG-004 | 태그를 누르면 그 태그의 글만 남는다 | 태그 `yeast` | `/blog/tags/yeast/` | 3편(Bread and Circuses · Soda · Wild Yeast)과 「Viewing all blog posts by yeast」 | `blog/models.py:181-198` · 🔶 태그 화면의 글 순서는 정렬이 없어 정해져 있지 않다(`:206-210`) — 검증은 집합으로 |
| F-BLOG-005 | 없는 태그는 안내 문구와 함께 블로그 목록으로 돌아간다 | — | `/blog/tags/nope/` | 302 → `/blog/`, 메시지 「There are no blog posts tagged with "nope"」 | `blog/models.py:185-191` |
| F-BLOG-006 | 글 상세에 이미지 · 소개 · 저자(아바타 · 이름) · 날짜 · 본문 · 태그 링크가 나온다 | 글 1편 | `/blog/wild-yeast/` | 저자 Roberta Johnson, 날짜, 태그 yeast · fermentation | `blog_page.html` |
| F-BLOG-007 | 글이 하나도 없으면 안내 문구가 나온다 | 글 0편 | `/blog/` | 「Oh, snap. Looks like we were too busy baking…」 | `blog_index_page.html:48-52` · ❓ 지금 데이터에서는 불가 — 시험 데이터로 확인 |
| F-BLOG-008 | 비공개(draft) 글은 목록 · 태그에 안 나온다 | 글 1편을 비공개로 | `/blog/` | 5편 | `blog/models.py:172` `.live()` · ❓ 시험 데이터로 확인 |

### BREAD — 빵

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-BREAD-001 | 목록에 빵 11개가 최신 첫 게시순으로 나온다 | 빵 11 | `/breads/` | 첫 줄 Bolani … 마지막 Anadama(실행 순서 그대로: Bolani, Black bread, Bhakri, Bazin, Bammy, Baguette, Bagel, Arepa, Appam, Anpan, Anadama) | `breads/models.py:182-184` |
| F-BREAD-002 | 목록의 빵마다 원산지 · 종류가 보인다 | 빵의 `origin` · `bread_type` | `/breads/` | Anpan = Origin Japan · Type Sweet bun / Anadama = United States (New England) · Yeast bread | `breads_index_page.html:25-33` |
| F-BREAD-003 | 원산지나 종류가 없으면 그 줄이 숨는다 | 빵 1개의 `origin`을 비움 | 목록 · 상세 | 해당 줄 없음 | `breads_index_page.html:27-32`, `bread_page.html:32-43` · ❓ 시험 데이터로 확인 |
| F-BREAD-004 | 한 쪽에 12개씩 나뉜다 | 빵 13개 이상 | `/breads/?page=2` | 2쪽에 나머지. 잘못된 쪽(`x`)은 1쪽, 범위 밖은 마지막 쪽 | `breads/models.py:195-204` · 🔶 쪽 표시 조건이 `paginator.count > 1`(항목 수)이라 1쪽뿐이어도 쪽 표시가 나온다(`breads_index_page.html:41`) · 🔶 쪽 번호 링크가 `?page=&page=N` 꼴(`pagination.html:19`) |
| F-BREAD-005 | 상세에 이름 · 이미지 · 소개 · 본문 · 원산지 · 종류 · 재료가 나온다 | 빵 1개 | `/breads/anpan/` | 원산지 Japan, 종류 Sweet bun, 재료 목록 | `bread_page.html` |

### LOCATION — 매장

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-LOCATION-001 | 목록에 매장 6곳이 이름순으로 나오고 주소와 Map 링크가 붙는다 | 매장 6 | `/locations/` | Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. Map = `https://google.com/maps/?q=<위도,경도>` | `locations/models.py:114-119`, `locations_index_page.html:27-28` |
| F-LOCATION-002 | 상세에 요일별 영업시간이 나온다(휴무일은 Closed) | 영업시간 7행 | `/locations/reykjavik/` | MON 9 a.m. – 6 p.m. · … · SAT 9 a.m. – 1 p.m. · SUN Closed | `location_page.html:41-61` |
| F-LOCATION-003 | 지금 시각이 영업시간 안이면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」 | 영업시간 · **시각 고정** | 시각을 고정해 상세를 연다 | Reykjavik 월 09:00 → open, 08:59 → closed, 18:00 → open, 18:01 → closed, 일요일 → closed(실행 확인) | `location_page.html:22-26`, `locations/models.py:185-197` · 🔶 `datetime.now()`는 서버 시각(시간대 없음)인데 화면에는 UTC로 표기(`__str__`) |
| F-LOCATION-004 | 상세에 주소와 지도(위도 · 경도 · 마커)가 나온다 | `lat_long` | `/locations/reykjavik/` | 주소 줄바꿈 표시, 지도 스크립트에 위도 64.144018 · 경도 -21.950953 | `location_page.html:70,88-109`, `locations/models.py:201-206` · ❓ 지도 그림 자체는 외부(Google) — HTML에 좌표 · 키가 들어갔는지만 본다 |

### SEARCH — 검색

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-SEARCH-001 | 검색어에 맞는 공개 글 · 빵 · 매장이 나오고 종류 이름이 붙는다 | 색인된 데이터 | `/search/?q=anpan` | Bread Anpan 1건 / `yeast` → 글 1건(Tracking Wild Yeast) / `reykjavik` → 매장 1건 / `bread` → 6건 | `search/views.py:26-36`, `search_results.html:17-31` · 🔶 빵 줄은 「Bread」(콜론 없음), 글은 「Blog post:」, 매장은 「Location:」 |
| F-SEARCH-002 | 대소문자 · 따옴표 · 악센트(Höfn)에 상관없이 찾는다 | — | `BREAD` · `"bread"` · `Höfn` | `bread`와 같은 6건 · Höfn 매장 1건 | 실행 확인 |
| F-SEARCH-003 | 결과가 없으면 「No results found」, 검색어가 없으면 「You didn’t search for anything!」 | — | `q=zzzz` / `q=` | 각각의 문구 | `search_results.html:33-37` |
| F-SEARCH-004 | 여러 단어는 모두 들어 있는 글만 찾는다 | — | `q=bread bagel` | 0건(실행 확인) | 🔶 의도인지 불분명 |
| F-SEARCH-005 | 공백만 넣은 검색어는 오류 없이 처리한다 | — | `q=%20%20` | 지금: **500 서버 오류**(`wagtail/search/backends/database/sqlite/query.py:175` 안에서 발생) | 🔶 버그 의심 — 「없는 검색어」처럼 처리되는 것이 맞아 보임. 지킬지 고칠지 사람이 정한다 |
| F-SEARCH-006 | 검색할 때마다 검색어와 조회 횟수가 기록된다 | Query 테이블 | `q=bread` 두 번 | `bread`의 `hits`가 2 늘어난다 | `search/views.py:38-41` |
| F-SEARCH-007 | 결과가 10개씩 나뉜다 | 결과 11건 이상 | `?q=the&page=2` | 2쪽. 잘못된 쪽은 1쪽, 범위 밖은 마지막 쪽(200) | `search/views.py:47-54` · 🔶 화면에 쪽 이동 링크가 없다(`search_results.html`) |
| F-SEARCH-008 | 비공개 페이지와 다른 종류(소개 · 문의 등)는 나오지 않는다 | — | `q=about` 등 | 글 · 빵 · 매장만 | `search/views.py:26-36` · ❓ 시험 데이터로 확인 |
| F-SEARCH-009 | 내용을 고치면 색인이 갱신되어 검색에 반영된다 | 페이지 수정 | 수정 후 검색 | 새 문구가 검색된다 | ❓ 색인은 저장 시점에 갱신됨(Wagtail) — 시험으로 확인 |

### CONTACT — 문의

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-CONTACT-001 | 문의 화면에 다섯 칸과 보내기 단추가 나온다 | FormPage 필드 5 | `/contact-us/` | Subject · Your Name · Your Email · Purpose(드롭다운 3개) · Body, 필수 표시 | `form_page.html:37-50` |
| F-CONTACT-002 | 올바르게 보내면 감사 화면이 뜬다 | 다섯 칸을 올바르게 | POST | 200, 「Thanks! We've received your message and will get back to you shortly.」 | `form_page_landing.html`, `base/models.py:351` |
| F-CONTACT-003 | 필수 칸이 비었거나 이메일 · 선택값이 틀리거나 너무 길면 보내지지 않는다 | — | 빈 Subject / `your_email=bad` / `purpose=Hack` / 빈 Body / 빈 폼 / Subject 300자 | 감사 화면이 아님, 제출 기록 · 메일 증가 없음(실행 확인) | 🔶 오류 문구를 화면이 보여 주는지는 템플릿이 `subject` 오류만 따로 그린다(`form_page.html:29-35`) — 다른 칸의 오류 표시는 ❓ |
| F-CONTACT-004 | 보낸 내용이 제출 기록으로 저장된다 | — | 올바른 POST | 제출 기록 +1, 내용에 5칸 값 | `wagtail.contrib.forms` |
| F-CONTACT-005 | 보낸 내용이 받는 주소로 메일로 간다 | 메일 백엔드(시험: 메모리) | 올바른 POST | 메일 1통: 받는 us@example.com · 보내는 you@example.com · 제목 「Contact message from Wagtail Demo site」 · 본문에 5칸 | `base/models.py:342`, `settings/dev.py:5` |
| F-CONTACT-006 | 올바르지 않은 제출은 메일 · 기록을 남기지 않는다 | — | F-CONTACT-003의 입력 | 메일 +0, 기록 +0 | 실행 확인 |

### API — 외부 연동

| ID | 기능 | 사전 조건 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| F-API-001 | `/api/v2/pages/` 목록이 항목 이름 · 값을 그대로 돌려준다 | 페이지 30 | `GET /api/v2/pages/` | 200, `meta.total_count` 30, 항목 키는 `id` · `meta` · `title`만, `meta`는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`. 첫 항목 id 60 「Welcome to the Wagtail Bakery!」(`base.HomePage`) | `api.py:7-13` |
| F-API-002 | 거르기 · 정렬 · 검색이 동작한다 | — | `?type=blog.BlogPage` / `?slug=anpan` / `?search=bread` / `?order=title&limit=2` | 총 6 / 1 / 6 / (30개 중 2개, 제목순) | 실행 확인 |
| F-API-003 | 쪽 나눔: 한 번에 20개까지, `offset`으로 이어 받는다 | — | `?limit=20&offset=20` | 10개(총 30). `limit=1000` → 400 「limit cannot be higher than 20」 | 실행 확인 |
| F-API-004 | 상세 `/api/v2/pages/<id>/`가 열리고 없는 id · 잘못된 유형은 오류다 | — | `/pages/61/` · `/pages/99999/` · `?type=nope.X` | 200 · 404 · 400(`message`) | 실행 확인 |
| F-API-005 | 노출하지 않은 필드를 요청하면 400이다 | — | `?fields=date_published` · `?tags=yeast` | 400 | 🔶 `api_fields`를 정의한 모델이 없다(코드 전체 검색 결과 0). 이 동작도 응답의 일부로 본다 |
| F-API-006 | `meta.detail_url` · `html_url`의 주소 머리는 Site 레코드(127.0.0.1:8000)를 따른다 | Site 1개 | 목록 | `http://127.0.0.1:8000/api/v2/pages/<id>/` | 실행 확인 — 시험 DB의 Site 값이 다르면 달라진다(Fixture로 맞춘다) |
| F-API-007 | `/api/v2/images/`가 목록(37) · 상세(`width` · `height`)를 돌려준다 | 이미지 37 | `/images/` · `/images/8/` | 항목에 `download_url`(`/media/original_images/…`) | `api.py:14` |
| F-API-008 | `/api/v2/documents/`가 열리고 지금은 비어 있다 | 문서 0 | `/documents/` | 200, `total_count` 0 | `api.py:15` |
| F-API-009 | `/sitemap.xml`에 페이지 30개의 주소가 들어 있다 | — | `GET /sitemap.xml` | 200 `application/xml`, `<url>` 30개 | `urls.py:23` |

### DATA — 데이터

| ID | 기능 | 확인 방법 | 기대 결과 |
|---|---|---|---|
| F-DATA-001 | 페이지 30개의 종류 · 제목 · `url_path`가 그대로다 | 페이지 전체를 `(type, title, url_path, live)`로 뽑아 견준다 | 0절 표와 같다 |
| F-DATA-002 | 이미지 37개(제목 · 파일 · 컬렉션)가 그대로다 | 이미지 전체를 `(id, title, file, collection)`으로 견준다 | 37, 파일이 `bakerydemo/media/`에 있다 |
| F-DATA-003 | 블로그 글의 태그 · 저자 · 날짜가 그대로다 | 글 6편 | 0절 표와 같다 |
| F-DATA-004 | 빵의 원산지 · 종류 · 재료가 그대로다 | 빵 11개 | 예: Anpan = Japan · Sweet bun |
| F-DATA-005 | 매장의 주소 · 좌표 · 영업시간이 그대로다 | 매장 6 × 7행 | 0절 표와 같다 |
| F-DATA-006 | 문의 제출 기록 1건 · 푸터 문구 1건 · People 4명 · Site 1개가 그대로다 | 개수와 내용 | `Site(127.0.0.1:8000)`의 루트 = 홈 |

### COMMON — 공통 화면

| ID | 기능 | 입력 · 행동 | 기대 결과 | 근거 |
|---|---|---|---|---|
| F-COMMON-001 | About에 이미지 · 제목 · 본문이 나온다 | `/about/` | 200 | `standard_page.html` |
| F-COMMON-002 | 갤러리에 컬렉션 `Bakeries`의 이미지 11장이 이미지 · 제목으로 나온다 | `/gallery/` | `gallery-figure` 11개 | `gallery_tags.py:9-16`, `gallery.html` |
| F-COMMON-003 | 푸터에 아이콘 링크 3개와 푸터 문구가 나온다 | 아무 화면 | GitHub · Twitter · wagtail.org 링크, 푸터 문구 | `footer.html`, `navigation_tags.py:94-102` |
| F-COMMON-004 | 본문 블록 5종(제목 · 문단 · 이미지 · 인용 · 동영상)이 각자 꼴로 그려진다 | 블록이 든 페이지 | h2~h4 · 문단 · figure+캡션 · blockquote · 임베드 | `base/blocks.py`, `templates/blocks/` · ❓ 현재 데이터에 모든 블록이 있는지 미확인 |
| F-COMMON-005 | 없는 주소는 「Page not found」(404)다 | `/nope/` | 404 | `templates/404.html` |
| F-COMMON-006 | 화면마다 `<title>`과 `description`이 나온다 | 아무 화면 | `Wagtail demo bakery <제목>` | `head.html:11-23` |

## 2. 기능 간 연계 · 데이터 정합성 (INT)

| ID | 연계 | 확인할 것 | 근거 |
|---|---|---|---|
| F-BLOG-009 | 글의 태그 ↔ 목록의 태그 칸 ↔ 태그 화면 | 글에 태그를 더하면 목록 위 태그에 나오고, 그 태그 화면에 그 글이 나온다 | `blog/models.py:109-123,213-219` |
| F-MENU-008 | 메뉴 노출 ↔ 홈의 자식 · `show_in_menus` ↔ 주소 | 메뉴 항목의 링크가 실제 페이지(200)로 열린다 | `navigation_tags.py:40-55` |
| F-HOME-005 | 홈 추천 구역 ↔ 대상 섹션의 자식 | 섹션의 자식이 바뀌면 홈에도 따라간다 | `home_page.html:43,83,108` |
| F-CONTACT-007 | 문의 제출 ↔ 제출 기록 ↔ 메일 | 한 번의 올바른 제출이 기록 1 + 메일 1을 낳고 내용이 같다 | `base/models.py:342` |
| F-SEARCH-010 | 검색 ↔ 공개 상태 · 색인 | 글을 비공개로 바꾸면 검색에서 빠진다 | `search/views.py:26-32` · ❓ 시험으로 확인 |
| F-API-010 | API ↔ 화면 | API 항목의 `html_url`이 실제 화면(200)으로 열린다, 목록의 `meta.total_count`가 DB의 공개 페이지 수(루트 제외)와 같다 | `api.py` |

## 3. 데이터 구축 흐름 · 의존 관계

기능마다 「초기 상태 → 사전 데이터 → 입력 → 기대 결과」 순서로 만든다. 4단계에서 Fixture · Factory로 옮긴다(이 문서는 설계만).

| 단계 | 내용 | 재사용하는 공통 방식(이름만 — 구현은 5단계) |
|---|---|---|
| ① 초기 상태 | 두 가지 중 고른다. **(a) 기준 데이터**: `bakerydemo/base/fixtures/bakerydemo.json`(앱이 쓰는 예제 데이터 — 페이지 30 · 이미지 37이 이것에서 나온다)을 시험 DB에 올린다. **(b) 최소 데이터**: 기능에 필요한 페이지만 Factory로 만든다 | `BaseFixture`(기준 데이터) · 각 기능의 `setUpTestData` |
| ② 사전 데이터 | 페이지 트리(Root → Site → Home → 목록 → 상세), Site 레코드(127.0.0.1:8000), 이미지(한 장), 태그 · 저자 · 원산지 · 종류 | `site_tree()` · `make_image()` |
| ③ 입력 구성 | 요청 주소 · 쿼리 · POST 값 | 행 목록(Parameterized) |
| ④ 기대 결과 | 이 문서의 값(손으로 계산한 값). 화면 값을 베끼지 않는다 | `asserts.py`의 보이는-결과 도우미 |

| 데이터 | 종류 · 구조 | 제약 · 의존 |
|---|---|---|
| 페이지 트리 | Wagtail 트리(treebeard). `HomePage`는 Site 루트. 목록 페이지는 홈의 자식, 글 · 빵 · 매장은 목록의 자식 | 부모 종류가 정해져 있다(`parent_page_types` — 블로그 글은 블로그 목록 아래만, `blog/models.py:126`). 목록 · 홈에 `show_in_menus` |
| Site | 호스트 `127.0.0.1`:8000, 루트=홈, `is_default_site` | 없으면 메뉴 · 홈 오류. API의 `detail_url` 머리가 여기서 나온다 |
| 이미지 | `wagtailimages.Image` + 실제 파일 | 파일이 없으면 `{% image %}`는 깨진다. 시험용 작은 이미지 한 장을 재사용 |
| 블로그 글 | `BlogPage`: 날짜 · 태그(`ClusterTaggableManager`) · 저자(`People`, 최소 1명 — `min_num=1`) | 저자는 `People` 스니펫이 먼저 있어야 한다 |
| 빵 | `BreadPage`: `origin`(Country) · `bread_type`(BreadType) · 재료(M2M) | `Country` · `BreadType`이 먼저. 둘 다 비워도 된다 |
| 매장 | `LocationPage`: `address` · `lat_long`(정규식 `^-?\d+(\.\d+)?,\s*-?\d+(\.\d+)?$`) · 영업시간 7행 | `lat_long` 필수(없으면 상세에서 오류 — `get_context` 분할). `closed` 행은 시각이 없다 |
| 문의 | `FormPage` + `FormField` 5 | 폼 페이지의 `to_address` · `from_address` · `subject`가 메일의 값 |
| 색인 | `wagtail.search` DB 백엔드 | 시험에서 페이지를 만든 뒤 색인이 갱신되는지(저장 시 자동) 확인 필요. 기준 데이터를 올리면 `update_index`를 한 번 돌린다 |
| 시각 | `LocationPage.is_open`이 `datetime.now()`를 읽는다 | 시각을 고정(`unittest.mock`)해서 시험한다. 요일은 `strftime('%a').upper()` = MON · TUES · WED · THUR · FRI · SAT · SUN과 맞아야 한다(`locations/choices.py`) |

## 4. 검증 커버리지 설계

종류: ① 정상값 ② 경계값 ③ 경계 직전 · 직후 ④ 비정상값 ⑤ 누락값 ⑥ 권한 · 데이터 상태. 아래는 기능별 대표 예시와 고른 이유다(행 하나 = Parameterized 한 행).

| 기능 | 종류 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| F-LOCATION-003 | ② 경계 | Reykjavik, 월 18:00 → open | `closing_time__gte`(이상)이라 마감 시각 정각은 영업 중(`models.py:192`) |
| | ③ 직전 · 직후 | 월 08:59 → closed · 09:00 → open · 18:01 → closed | 여는 시각이 `lte`(이하) — 한 칸 어긋나면 잡힌다 |
| | ⑥ 상태 | 일요일 12:00 → closed(시각 없는 휴무 행) · 화(Selfoss, 휴무) → closed | 휴무 행의 시각이 비어 있다 |
| F-BLOG-004 | ① 정상 | `/blog/tags/yeast/` → 3편 | 태그 하나가 여러 글에 걸림 |
| | ④ 비정상 | `/blog/tags/nope/` → 302 `/blog/` + 안내 | 없는 태그 |
| | ⑤ 누락 | `/blog/tags/` → 302 `/blog/`(안내 없음) | 태그 없는 요청 |
| F-BREAD-004 | ③ 직전 · 직후 | 빵 12개 → 1쪽 12 · 쪽 표시 / 13개 → 2쪽 1개 | 쪽 크기 12 |
| | ④ 비정상 | `?page=x` → 1쪽, `?page=99` → 마지막 쪽 | 예외 처리 두 갈래 |
| F-SEARCH-001/005 | ① ④ ⑤ | `anpan`·`BREAD`·`zzzz`·``(빈)·`%20%20`(공백) | 정상 · 대소문자 · 결과 없음 · 빈 값 · **공백 = 500(버그 의심)** |
| F-CONTACT-003 | ④ ⑤ | 빈 Subject · `bad` 이메일 · `Hack` 선택값 · 빈 Body · 빈 폼 · Subject 300자 | 필수 · 형식 · 선택지 · 길이(255 넘는 칸은 막힘) |
| F-API-003 | ② ③ | `limit=20` 200 · `limit=21` 400 · `offset=30` → 빈 목록 | 최대 한도 20(`WAGTAILAPI_LIMIT_MAX` 기본값) |
| F-API-001 | ① | 항목 키 집합 = {id, meta, title}, `meta` 키 6개 | 응답 모양 고정 |
| F-HOME-003 | ③ | 구역 1의 자식 3 · 4 · 5개 → 3 · 4 · 4개 표시 | 4개 자르기, 구역 2는 3, 구역 3은 6 |
| F-COMMON-002 | ⑤ | 컬렉션 지정 없음(`collection=None`) → 빈 갤러리 | 누락 데이터 ❓ |
| F-BLOG-008 / F-SEARCH-010 | ⑥ 데이터 상태 | 비공개 글 → 목록 · 검색에서 빠짐 | `.live()` 조건 |
| 권한 | ⑥ | 유저 화면은 로그인이 필요 없다(익명으로 모두 200) | 사용자 역할이 하나(익명)다. 관리자 로그인은 범위 밖 |

## 5. 확인된 위험 · 버그 의심 · 미확인 (사람이 정한다)

| 번호 | 내용 | 근거 | 판단할 것 |
|---|---|---|---|
| 🔶 1 | 공백만 넣은 검색어가 500 오류 | 실행 확인, `sqlite/query.py:175` | 지킬 동작인가 / 고칠 것인가(고친다면 현대화 범위 밖 변경) |
| 🔶 2 | 태그 화면의 글 순서가 정렬 없음 | `blog/models.py:206-210` | 시험은 집합으로 확인하고 순서는 지키지 않는다 |
| 🔶 3 | 빵 목록 쪽 표시 조건 · 쪽 번호 링크 형식 | `breads_index_page.html:41`, `pagination.html:19` | 지금 동작 그대로 지킬 것인가 |
| 🔶 4 | 검색 결과에 쪽 이동 링크 없음 · 빵 라벨 콜론 없음 | `search_results.html` | 〃 |
| 🔶 5 | 영업 상태가 서버 시각(`datetime.now()`)이고 화면에는 UTC 표기 | `locations/models.py:185-197` | 서버 시간대가 UTC가 아니면 어긋난다 — 시험은 시각 고정 |
| 🔶 6 | 홈 구역 1은 4개 표시(도움말은 3개) | `home_page.html:43`, `base/models.py:214` | 지금 동작(4개)을 지킨다 |
| 🔶 7 | `api_fields` 없음 — `fields=` 요청은 400 | 코드 검색 0건 | 응답의 일부로 지킨다(keep.md 7번과 일치) |
| ❓ 1 | ☰ 단추 · 돋보기 아이콘 | JS 동작 — 브라우저 필요 | 브라우저 자동화(MCP) 필요 여부 |
| ❓ 2 | 드롭다운 · 빈 블로그 · 컬렉션 없는 갤러리 · 본문 블록 5종 | 지금 데이터에 없음 | 시험 데이터를 만들어 확인 |
| ❓ 3 | 문의 오류 문구가 모든 칸에 보이는가 | 템플릿이 `subject` 오류만 그림 | 화면에서 직접 확인 |
| ❓ 4 | 색인 갱신 · 비공개 제외 | 시험 데이터 필요 | 〃 |
| 참고 | 원본 DB 변경: 위 탐색 중 `/search/?q=bread` · `q=iceland` 등을 원본 `bakerydemodb`에 대해 호출해 검색 기록(Query)의 `hits`가 몇 번 늘었다(기능 자체에 영향 없음). 이후 탐색은 복사본으로 했다 | `search/views.py:38-41` | 검색 기록 개수를 지킬 값으로 쓰지 않는다 |

## 6. 확장 구조 (Fixture · Factory · Parameterized · 매핑)

- **ID 부여:** 위 표의 ID가 정식이다. 번호는 기능 ID를 한 번 쓰면 바꾸지 않는다. 새 기능은 마지막 번호 다음을 쓴다. (참고: F-BLOG-009 · F-MENU-008 · F-HOME-005 · F-CONTACT-007 · F-SEARCH-010 · F-API-010은 2절의 연계 항목이며 TYPE은 `INT`로 시험한다.)
- **테스트 ID:** `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` — 예 `T-BLOG-004-FUNC-001`(yeast) · `T-BLOG-004-FUNC-002`(nope). 한 기능을 한 테스트 함수 + 행 목록으로 쓰면 행마다 `-NNN`을 붙인다.
- **Parameterized 행 형식(제안):** `(시험 ID, 입력, 기대 결과, 근거 번호)` 목록 한 개 + 공통 실행 · 검증 한 개. 확장은 행 추가.
- **매핑:** 각 기능의 「코드」 칸(근거 열의 파일:줄)이 `notes/FEATURE_MAP.md`의 코드 칸 출발점이다.
- 이 문서에서 하지 않은 것: 시험 데이터 생성 · 시험 코드 · 앱 코드 수정.

## 7. 최종 검토 (자체 점검)

| 점검 | 결과 |
|---|---|
| 기능 누락 | `notes/request.md` 8가지는 모두 대응(메뉴 MENU · 블로그 BLOG · 빵 BREAD · 매장 LOCATION · 검색 SEARCH · 문의 CONTACT · API · 데이터 DATA). 요청에 없던 것(홈 · 갤러리 · About · 푸터 · 블록 · 404 · 검색 기록 · 메일 · images/documents/sitemap)도 넣었다 |
| 중복 | 같은 동작을 두 ID에 쓰지 않았다. 연계 항목은 「서로 다른 화면을 가로지르는 것」만 따로 뒀다 |
| ID 규칙 | 모두 `F-{DOMAIN}-{NNN}`, DOMAIN은 `CLAUDE.md` 용어 사전 10개 안. 번호 중복 없음 |
| 데이터 구축 가능성 | 기준 데이터(fixture json)가 저장소에 있어 (a) 방식이 가능. (b) 방식은 페이지 트리 · 이미지 · People이 선행 조건 |
| 커버리지 | 정상 · 경계 · 직전/직후 · 비정상 · 누락 · 상태를 4절에 표시. 권한은 익명 한 종류뿐이라 따로 나누지 않았다 |
| 직접 확인하지 못한 것 | 5절 ❓ 4건. 브라우저 동작(F-MENU-003 · 005의 아이콘)과 현재 데이터에 없는 상태 |
