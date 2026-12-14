# 지킬 기능 체크리스트 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

범위: 유저가 쓰는 화면과 외부 연동 API만. 관리자 화면(/admin/)은 뺀다.
기준: `notes/request.md`의 「유지할 기능」 8가지를 현재 코드·데이터로 확인해 구체화했다. 업그레이드 전후에 같은 입력으로 견준다.

## 1. 메뉴
- [ ] 모든 화면 위에 로고(`The Wagtail Bakery`, `/` 링크)와 위 메뉴가 있다 — `templates/includes/header.html:7`, `:22-30`
- [ ] 위 메뉴 항목 6개가 이 순서로 나온다: Breads · Locations · Blog · Gallery · Contact Us · About (`show_in_menus`인 홈의 자식 페이지) — `base/templatetags/navigation_tags.py:40-55`
- [ ] 지금 보는 섹션의 메뉴 항목이 `active`로 표시된다 — `navigation_tags.py:48`, `templates/tags/top_menu.html:5`
- [ ] 좁은 화면에서 ☰ 단추(`navbar-toggle`)를 누르면 메뉴가 열리고 다시 누르면 닫힌다 — `header.html:8`(Bootstrap 3 collapse · jQuery 1.12 의존, `base.html:42-43`)
- [ ] 모든 페이지로 갈 수 있다: 메뉴 6개 + 홈 링크, 각 페이지에서 홈(`/`)으로 돌아가는 breadcrumb — `templates/tags/breadcrumbs.html`

## 2. 블로그 (`/blog/`)
- [ ] 글 목록은 `date_published` 내림차순이다. 기대 순서(실행 확인): The Great Icelandic Baking Show(2019-03-21) → Desserts with Benefits(02-24) → Bread and Circuses(02-14) → The Joy of (Baking) Soda(02-08) → The Greatest Thing Since Sliced Bread(02-02) → Tracking Wild Yeast(01-12). 6편이 모두 나온다 — `blog/models.py:170-175`
- [ ] 목록 카드마다 이미지 · 제목 · 소개(15단어) · 날짜 · 저자가 보인다 — `templates/blog/blog_index_page.html:27-45`
- [ ] 목록 위에 태그 목록이 나오고(`yeast`, `fermentation`, `grain`, `soda`, `fire`, `sandwich`, `baking`, `dessert`) 태그를 누르면 그 태그의 글만 남는다. 예: `yeast` → 3편(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda) — `blog/models.py:181-198`, `:206-219`
- [ ] 태그 화면에 「Viewing all blog posts by …」 문구가 나온다 — `blog_index_page.html:8-14`
- [ ] 없는 태그 주소는 안내 문구와 함께 블로그 목록으로 돌려보낸다 — `blog/models.py:185-191`
- [ ] 글 상세: 큰 이미지 · 제목 · 소개 · 저자(아바타 + 이름) · 날짜 · 본문 · 태그 링크 — `templates/blog/blog_page.html`

## 3. 빵 (`/breads/`)
- [ ] 목록에서 빵마다 이미지 · 이름 · 원산지(Origin) · 종류(Type)가 보인다. 예: Anadama = United States (New England) · Yeast bread, Anpan = Japan · Sweet bun — `templates/breads/breads_index_page.html:25-33`
- [ ] 상세 화면에 원산지 · 종류 · 재료 목록이 보인다 — `templates/breads/bread_page.html:31-57`
- [ ] 목록은 최신 첫 게시순이고 12개씩 쪽으로 나뉜다 — `breads/models.py:182-204`
- [ ] 빵 11개가 모두 나온다(DB 기준, 한 쪽 12개 이내)

## 4. 매장 (`/locations/`)
- [ ] 목록은 이름순이고 매장 6곳(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik)이 주소와 「Map」 링크(`google.com/maps/?q=위도,경도`)와 함께 나온다 — `locations/models.py:114-119`, `templates/locations/locations_index_page.html`
- [ ] 상세 화면에 영업시간(요일 · 여는 시각 – 닫는 시각, 휴무면 Closed)이 보인다 — `templates/locations/location_page.html:41-61`
- [ ] 영업 상태 문구가 지금 시각 기준으로 나온다: 열었으면 「This location is currently open」, 아니면 「Sorry, this location is currently closed」 — `location_page.html:22-26`, `locations/models.py:185-197`
- [ ] 주소와 Google 지도(위도 · 경도 · 마커)가 나온다 — `location_page.html:70`, `:88-109`, `locations/models.py:201-206`

## 5. 검색 (`/search/?q=…`)
- [ ] 위 검색창에 입력해 보내면(`/search?q=…`) 결과 화면으로 간다 — `header.html:15-16`
- [ ] 결과에 맞는 블로그 글 · 빵 · 매장이 나오고, 종류 이름(Blog post: / Location: / Bread)과 링크가 붙는다 — `search/views.py:26-36`, `templates/search/search_results.html:17-31`
- [ ] 결과가 없으면 「No results found」, 검색어가 없으면 「You didn’t search for anything!」 — `search_results.html:33-37`
- [ ] 라이브(공개) 페이지만 나온다 — `search/views.py:26-32`

## 6. 문의 (`/contact-us/`)
- [ ] 문의 양식에 Subject · Your Name · Your Email · Purpose(Comment, Question, Feedback 중 선택) · Body 다섯 칸이 있고 모두 필수다 — DB의 FormPage 필드, `templates/base/form_page.html`
- [ ] 빈 칸이나 잘못된 이메일로 보내면 보내지지 않고 오류가 나온다
- [ ] 올바르게 보내면 감사 화면(「Thanks! We've received your message…」)이 뜬다 — `templates/base/form_page_landing.html`, `base/models.py:351`
- [ ] 보낸 내용이 문의 제출 기록으로 저장된다(지금 1건 있음) — `wagtail.contrib.forms`, `base/models.py:342`
- [ ] 이메일 발송이 일어난다: 받는 주소 us@example.com · 보내는 주소 you@example.com · 제목 「Contact message from Wagtail Demo site」(개발 설정은 콘솔 출력) — `base/models.py:342`, `settings/dev.py:5`

## 7. 외부 연동 API (`/api/v2/`)
- [ ] `/api/v2/pages/` 가 200이고 `meta.total_count`가 30이다. 항목은 `id` · `meta`(`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`) · `title`이다 — `bakerydemo/api.py:7-13`
- [ ] 항목 이름과 값이 업그레이드 전후에 같다(전체 응답을 저장해 두고 견준다). 특히 `meta.type`의 모델 이름(`base.HomePage`, `blog.BlogPage` 등)과 `detail_url` 꼴
- [ ] `/api/v2/pages/<id>/` 상세가 열린다
- [ ] 이 사이트는 `api_fields`를 따로 정하지 않았다. 그래서 `fields=` 로 요청하는 쪽은 지금도 400이다(응답이 같아야 하므로 이 동작도 그대로여야 한다) — `grep api_fields` 결과 없음

## 8. 데이터
- [ ] 페이지 30개(루트 제외)가 그대로다: 홈 1 · 빵 목록 1 + 빵 11 · 매장 목록 1 + 매장 6 · 블로그 목록 1 + 글 6 · 갤러리 1 · 문의 1 · About 1
- [ ] 이미지 37개가 그대로다(파일 포함)
- [ ] 페이지 주소(`url_path`)와 slug가 바뀌지 않는다 — 예: `/blog/wild-yeast/`, `/breads/anpan/`, `/locations/reykjavik/`
- [ ] 문의 제출 기록 1건, 태그 13개, 푸터 문구가 남아 있다
