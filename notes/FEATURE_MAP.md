# 기능 · 코드 · 테스트 매핑

- **목적:** 바뀐 파일에서 다시 돌릴 테스트를 바로 찾는다(git diff → 기능 → 테스트). 규칙은 `CLAUDE.md` 「ID 컨벤션」 · 「매핑」.
- **읽는 사람이 할 판단:** 코드 칸의 연결이 맞는가, 「공용」 분류가 맞는가.
- **상태:** 기능 70개 모두 테스트 칸이 찼다(2026-12-14). 그중 5개는 「부분」(F-LOCATION-004 · F-CONTACT-003 · F-API-004 · F-DATA-002 · 006 — 아래 각 행).
- 경로는 저장소 루트(`bakerydemo/` git 루트) 기준. 코드 칸은 `파일:클래스.함수` 또는 `파일`(템플릿).

## 관리 규칙 (확장 · 유지보수)

1. 한 행 = 기능 하나. 테스트 여럿은 `<br>`로 잇는다. 하나의 테스트가 기능 여럿을 검증하면 각 행에 같은 테스트 ID를 적는다(다대다).
2. **같은 작업 안에서 갱신한다:** 기능 추가 · 테스트 추가 · 코드 이동 · 파일 이름 변경 · 삭제가 있으면 이 파일의 행과 아래 「파일 → 기능」 역색인을 함께 고친다. 스킬 `map-sync`가 이 일을 한다.
3. 지운 기능 · 테스트는 행을 지우지 않고 상태를 「폐기」로 바꾼다(ID 재사용 금지).
4. 모든 화면이 실행하는 코드는 「공용」 표에 둔다. 공용이 바뀌면 매핑을 찾지 않고 전부 돌린다.
5. 업그레이드로 코드가 이동하면(예: `wagtail.core` → `wagtail`) 경로만 고치고 ID는 그대로 둔다.
6. 자동 검사(`harness/check_ids.py`, 5~6단계): 이 파일의 ID 형식 · 중복, 체크리스트에 있는데 여기 없는 기능(누락), 여기 있는데 시험 코드에 없는 테스트 ID(끊어진 참조), 테스트 칸이 빈 기능 수.

## 선별 실행 절차

1. `git diff --name-only <기준>` (+ `git status --short`의 새 파일)로 바뀐 파일을 구한다.
2. 각 파일을 아래 「공용」 표에서 찾는다 → 하나라도 있으면 **전체 테스트**.
3. 없으면 「파일 → 기능」 역색인에서 기능 ID를 모은다(직접). 그 기능이 「연계」 열에 적힌 기능도 더한다(간접).
4. 모은 기능의 테스트 칸의 라벨만 `manage.py test <라벨>`로 돌린다.
5. 역색인에 없는 파일이 하나라도 있으면 → 영향 범위를 확정할 수 없음 → **전체 테스트** + 역색인에 그 파일을 더한다.
6. 병합(커밋) 전에는 항상 전체 회귀.

## 공용 — 바뀌면 전체 테스트

| 파일 | 이유 |
|---|---|
| `bakerydemo/settings/*.py` · `requirements*.txt` · `requirements/` | 모든 화면 · 버전 |
| `bakerydemo/urls.py` · `bakerydemo/api.py` · `bakerydemo/wsgi.py` · `manage.py` | 모든 주소 |
| `bakerydemo/templates/base.html` · `templates/includes/*.html` · `templates/tags/*.html` · `templates/base/include/*.html` | 모든 화면의 머리 · 메뉴 · 푸터 · breadcrumb |
| `bakerydemo/base/templatetags/navigation_tags.py` | 메뉴 · breadcrumb · 푸터 |
| `bakerydemo/base/blocks.py` · `templates/blocks/*.html` | 모든 본문(StreamField) |
| `bakerydemo/*/migrations/*.py` | DB 구조 · 데이터 |
| `bakerydemo/static/**` | 모든 화면(JS · CSS) |
| `bakerydemo/tests/compat.py` · `tests/fixtures.py` · `tests/factories.py` · `tests/asserts.py` | 모든 테스트의 공통 부품 |

## 기능 매핑

| 기능 ID | 기능 | 코드(파일:함수) | 연계 | 테스트(ID → 이름) | 상태 |
|---|---|---|---|---|---|
| F-MENU-001 | 메뉴 6개 순서 · 링크 | `bakerydemo/base/templatetags/navigation_tags.py:top_menu` 「공용」 · `templates/tags/top_menu.html` | F-MENU-008 | T-MENU-001-FUNC-001 → `test_menu.MenuTests.test_menu_six_items_in_order` · T-MENU-004-FUNC-001 → `test_logo_and_menu_on_every_page` · T-MENU-006-FUNC-001 → `test_every_page_reachable_and_breadcrumb_home` | 테스트 있음 |
| F-MENU-002 | 현재 섹션 active | `navigation_tags.py:top_menu` 「공용」 | | T-MENU-002-FUNC-001 → `test_menu.MenuTests.test_current_section_is_active` | 테스트 있음 |
| F-MENU-003 | ☰ 단추 열기 · 닫기 | `templates/includes/header.html` · `templates/base.html` · `static/js/*` 「공용」 | | T-MENU-003-FUNC-001 → `test_menu.MenuTests.test_hamburger_button_targets_menu`(단추→메뉴 연결 · JS 파일) · T-MENU-003-FUNC-002 → `tests/browser/hamburger.py:test_narrow_toggle_opens_and_closes_menu` · T-MENU-003-FUNC-003 → `test_wide_screen_shows_menu_without_button`(브라우저 시험 — `.venv-browser`로 따로 실행) | 테스트 있음 |
| F-MENU-004 | 로고 → 홈 | `templates/includes/header.html` 「공용」 | | T-MENU-004-FUNC-001 → `test_menu.MenuTests.test_logo_and_menu_on_every_page` | 테스트 있음 |
| F-MENU-005 | 위 검색창 → /search | `templates/includes/header.html` 「공용」 · `bakerydemo/urls.py` 「공용」 | F-SEARCH-001 | T-MENU-005-FUNC-001 → `test_search.SearchTests.test_header_search_box_goes_to_results` | 테스트 있음 |
| F-MENU-006 | breadcrumb | `navigation_tags.py:breadcrumbs` 「공용」 · `templates/tags/breadcrumbs.html` | | T-MENU-006-FUNC-001 → `test_menu.MenuTests.test_every_page_reachable_and_breadcrumb_home` | 테스트 있음 |
| F-MENU-007 | 하위 메뉴 드롭다운 | `navigation_tags.py:top_menu_children` 「공용」 · `templates/tags/top_menu_children.html` | | T-MENU-007-FUNC-001 → `test_menu.MenuMoreTests.test_dropdown_children`(시험 안에서 빵 2개를 메뉴에 넣음) | 테스트 있음 |
| F-MENU-008 | (INT) 메뉴 링크가 실제 페이지로 열림 | `navigation_tags.py:top_menu` 「공용」 | F-MENU-001 | T-MENU-008-INT-001~002 → `test_menu.MenuMoreTests.test_menu_links_open` | 테스트 있음 |
| F-HOME-001 | 히어로 · CTA | `bakerydemo/base/models.py:HomePage` · `templates/base/home_page.html` | | T-HOME-001-FUNC-001~002 → `test_home.HomeTests.test_hero_title_text_and_cta` | 테스트 있음 |
| F-HOME-002 | 소개(promo) | `base/models.py:HomePage` · `templates/base/home_page.html` | | T-HOME-002-FUNC-001 → `test_home.HomeTests.test_promo` | 테스트 있음 |
| F-HOME-003 | 추천 구역 4 · 3 · 6개 | `templates/base/home_page.html` · `blog/models.py:BlogIndexPage.children` · `breads/models.py:BreadsIndexPage.children` · `locations/models.py:LocationsIndexPage.children` | F-HOME-005 | T-HOME-003-FUNC-001~004 → `test_home.HomeTests.test_featured_sections`(빵 5 · 4 · 3개 경계) | 테스트 있음 |
| F-HOME-004 | 홈 본문 | `templates/base/home_page.html` · `base/blocks.py` 「공용」 | | T-HOME-004-FUNC-001~002 → `test_home.HomeTests.test_body` | 테스트 있음 |
| F-HOME-005 | (INT) 섹션 자식 변경이 홈에 반영 | F-HOME-003과 같음 | F-BLOG-001 · F-BREAD-001 · F-LOCATION-001 | T-HOME-005-INT-001 → `test_home.HomeTests.test_sections_follow_children` | 테스트 있음 |
| F-BLOG-001 | 글 목록 날짜 내림차순 | `bakerydemo/blog/models.py:BlogIndexPage.get_context` · `templates/blog/blog_index_page.html` | | T-BLOG-001-FUNC-001 → `test_blog.BlogTests.test_posts_newest_first` | 테스트 있음 |
| F-BLOG-002 | 글 카드 정보 | `blog/models.py:BlogPage.authors` · `templates/blog/blog_index_page.html` | | T-BLOG-002-FUNC-001 → `test_blog.BlogTests.test_post_cards_show_image_title_intro_date_authors` | 테스트 있음 |
| F-BLOG-003 | 태그 8개 목록 | `blog/models.py:BlogIndexPage.get_child_tags` · `blog/models.py:BlogPage.get_tags` · `templates/blog/blog_index_page.html` | F-BLOG-009 | T-BLOG-004-FUNC-001 → `test_blog.BlogTests.test_tag_list_and_filter` | 테스트 있음 |
| F-BLOG-004 | 태그 필터 | `blog/models.py:BlogIndexPage.tag_archive` · `blog/models.py:BlogIndexPage.get_posts` | F-BLOG-009 | T-BLOG-004-FUNC-001 → `test_blog.BlogTests.test_tag_list_and_filter` · T-BLOG-004-FUNC-002 → `test_tag_page_heading` | 테스트 있음 |
| F-BLOG-005 | 없는 태그 → 목록 + 안내 | `blog/models.py:BlogIndexPage.tag_archive` · `templates/includes/messages.html` 「공용」 | | T-BLOG-005-FUNC-001 → `test_blog.BlogTests.test_unknown_tag_redirects_with_message` | 테스트 있음 |
| F-BLOG-006 | 글 상세 | `blog/models.py:BlogPage` · `templates/blog/blog_page.html` · `templates/base/include/header-hero.html` 「공용」 | | T-BLOG-006-FUNC-001 → `test_blog.BlogTests.test_post_detail` | 테스트 있음 |
| F-BLOG-007 | 글 0편 안내 | `templates/blog/blog_index_page.html` | | T-BLOG-007-FUNC-001 → `test_blog.BlogMoreTests.test_empty_blog_message` | 테스트 있음 |
| F-BLOG-008 | 비공개 글 제외 | `blog/models.py:BlogIndexPage.get_context` · `blog/models.py:BlogIndexPage.get_posts` | F-SEARCH-010 | T-BLOG-008-FUNC-001 → `test_blog.BlogMoreTests.test_draft_post_hidden` | 테스트 있음 |
| F-BLOG-009 | (INT) 글 태그 ↔ 태그 칸 ↔ 태그 화면 | `blog/models.py:BlogPage.get_tags` · `blog/models.py:BlogIndexPage.get_child_tags` · `blog/models.py:BlogIndexPage.tag_archive` | F-BLOG-003 · F-BLOG-004 | T-BLOG-009-INT-001 → `test_blog.BlogMoreTests.test_new_tag_flows_to_list_and_tag_page` | 테스트 있음 |
| F-BREAD-001 | 빵 목록 11 · 최신순 | `bakerydemo/breads/models.py:BreadsIndexPage.get_breads` · `templates/breads/breads_index_page.html` | F-HOME-005 | T-BREAD-001-FUNC-001 → `test_bread.BreadTests.test_all_eleven_breads_listed` · T-BREAD-004-FUNC-001 → `test_newest_first_and_paging` | 테스트 있음 |
| F-BREAD-002 | 목록 원산지 · 종류 | `templates/breads/breads_index_page.html` · `breads/models.py:BreadPage` | | T-BREAD-002-FUNC-001 → `test_bread.BreadTests.test_list_shows_origin_and_type` | 테스트 있음 |
| F-BREAD-003 | 원산지 · 종류 없으면 숨김 | `templates/breads/breads_index_page.html` · `templates/breads/bread_page.html` | | T-BREAD-003-FUNC-001~002 → `test_bread.BreadMoreTests.test_missing_origin_or_type_hides_line` | 테스트 있음 |
| F-BREAD-004 | 12개씩 쪽 나눔 | `breads/models.py:BreadsIndexPage.paginate` · `templates/includes/pagination.html` 「공용」 | | T-BREAD-004-FUNC-001 → `test_bread.BreadTests.test_newest_first_and_paging` · T-BREAD-004-FUNC-002 → `test_bread.BreadExtraDataTests.test_paging_splits_at_twelve`(빵 13개로 12개 경계) | 테스트 있음 |
| F-BREAD-005 | 빵 상세 | `breads/models.py:BreadPage` · `templates/breads/bread_page.html` | | T-BREAD-005-FUNC-001 → `test_bread.BreadTests.test_detail_shows_origin_type_ingredients` · T-BREAD-005-FUNC-002 → `test_bread.BreadExtraDataTests.test_detail_shows_ingredient_list`(시험 안에서 재료 3개 붙임) | 테스트 있음 |
| F-LOCATION-001 | 매장 목록 이름순 · Map | `bakerydemo/locations/models.py:LocationsIndexPage.get_context` · `templates/locations/locations_index_page.html` | F-HOME-005 | T-LOCATION-001-FUNC-001 → `test_location.LocationTests.test_list_by_name_with_address_and_map_link` | 테스트 있음 |
| F-LOCATION-002 | 영업시간 표시 | `locations/models.py:LocationPage.operating_hours` · `locations/models.py:OperatingHours` · `locations/choices.py` · `templates/locations/location_page.html` | | T-LOCATION-002-FUNC-001 → `test_location.LocationTests.test_opening_hours` | 테스트 있음 |
| F-LOCATION-003 | 영업 상태 문구 | `locations/models.py:LocationPage.is_open` · `templates/locations/location_page.html` | | T-LOCATION-003-FUNC-001~009 → `test_location.LocationTests.test_open_status_at_fixed_times` | 테스트 있음 |
| F-LOCATION-004 | 주소 · 지도 | `locations/models.py:LocationPage.get_context` · `templates/locations/location_page.html` · `settings/base.py:GOOGLE_MAP_API_KEY` 「공용」 | | T-LOCATION-004-FUNC-001 → `test_location.LocationTests.test_address_and_map`(지도 그림은 외부 — 좌표 · 마커 · 스크립트 주소만) | 부분 |
| F-SEARCH-001 | 검색 결과 · 종류 이름 | `bakerydemo/search/views.py:search` · `templates/search/search_results.html` · `blog/models.py:BlogPage.search_fields` · `breads/models.py:BreadPage.search_fields` · `locations/models.py:LocationPage.search_fields` | F-MENU-005 | T-SEARCH-001-FUNC-001 → `test_search.SearchTests.test_results_with_kind_and_link` | 테스트 있음 |
| F-SEARCH-002 | 대소문자 · 악센트 무시 | `search/views.py:search` · `settings/base.py:WAGTAILSEARCH_BACKENDS` 「공용」 | | T-SEARCH-002-FUNC-001~005 → `test_search.SearchMoreTests.test_case_quotes_accents`(bread 대신 yeast — Bagel 판단) | 테스트 있음 |
| F-SEARCH-003 | 결과 없음 · 빈 검색어 문구 | `search/views.py:search` · `templates/search/search_results.html` | | T-SEARCH-003-FUNC-001 → `test_search.SearchTests.test_no_results_and_empty_query_messages` | 테스트 있음 |
| F-SEARCH-004 | 여러 단어 검색 | `search/views.py:search` | | T-SEARCH-004-FUNC-001~002 → `test_search.SearchMoreTests.test_multiple_words` | 테스트 있음 |
| F-SEARCH-005 | 공백 검색어(🔶 500) | `search/views.py:search` | | T-SEARCH-005-REG-001 → `test_search.SearchMoreTests.test_blank_query`(원본의 500을 지킨다) | 테스트 있음 · 고칠지는 사람 판단 대기 |
| F-SEARCH-006 | 검색 기록 저장 | `search/views.py:search`(Query.add_hit) | | T-SEARCH-006-FUNC-001 → `test_search.SearchMoreTests.test_search_history_counts_hits` | 테스트 있음 |
| F-SEARCH-007 | 10개씩 쪽 나눔 | `search/views.py:search` | | T-SEARCH-007-FUNC-001~004 → `test_search.SearchMoreTests.test_results_paging`(시험 안에서 빵 12개 추가) | 테스트 있음 |
| F-SEARCH-008 | 공개 글 · 빵 · 매장만 | `search/views.py:search` | | T-SEARCH-008-FUNC-001 → `test_search.SearchTests.test_only_live_pages` | 테스트 있음 |
| F-SEARCH-009 | 수정 후 색인 반영 | `search/views.py:search` · 각 모델 `search_fields` | | T-SEARCH-009-FUNC-001 → `test_search.SearchMoreTests.test_edit_updates_index` | 테스트 있음 |
| F-SEARCH-010 | (INT) 비공개 → 검색 제외 | `search/views.py:search` | F-BLOG-008 | T-SEARCH-010-INT-001 → `test_search.SearchMoreTests.test_unpublished_post_leaves_search` | 테스트 있음 |
| F-CONTACT-001 | 문의 양식 5칸 | `bakerydemo/base/models.py:FormPage` · `base/models.py:FormField` · `templates/base/form_page.html` | | T-CONTACT-001-FUNC-001 → `test_contact.ContactTests.test_form_has_five_required_fields` | 테스트 있음 |
| F-CONTACT-002 | 감사 화면 | `base/models.py:FormPage` · `templates/base/form_page_landing.html` | F-CONTACT-007 | T-CONTACT-002-FUNC-001 → `test_contact.ContactTests.test_valid_submit_shows_thanks` | 테스트 있음 |
| F-CONTACT-003 | 잘못된 입력 막기 | `base/models.py:FormPage` · `templates/base/form_page.html` | F-CONTACT-006 | T-CONTACT-003-FUNC-001~005 → `test_contact.ContactTests.test_invalid_input_not_sent`(「너무 길면」 행은 아직 없음) | 부분 |
| F-CONTACT-004 | 제출 기록 저장 | `base/models.py:FormPage` | F-CONTACT-007 | T-CONTACT-004-FUNC-001 → `test_contact.ContactTests.test_submission_is_stored` | 테스트 있음 |
| F-CONTACT-005 | 메일 발송 | `base/models.py:FormPage` · `settings/dev.py:EMAIL_BACKEND` 「공용」 | F-CONTACT-007 | T-CONTACT-005-FUNC-001 → `test_contact.ContactTests.test_mail_is_sent` | 테스트 있음 |
| F-CONTACT-006 | 잘못된 제출은 기록 · 메일 없음 | `base/models.py:FormPage` | F-CONTACT-003 | T-CONTACT-003-FUNC-001~005 → `test_contact.ContactTests.test_invalid_input_not_sent` | 테스트 있음 |
| F-CONTACT-007 | (INT) 제출 → 기록 + 메일 일치 | `base/models.py:FormPage` | F-CONTACT-002 · 004 · 005 | T-CONTACT-007-INT-001 → `test_contact.ContactMoreTests.test_one_submit_one_record_one_mail` | 테스트 있음 |
| F-API-001 | pages 목록 모양 · 값 | `bakerydemo/api.py` 「공용」 | F-API-010 | T-API-001-FUNC-001 → `test_api.ApiTests.test_pages_list_shape` · T-API-001-FUNC-002 → `test_pages_full_response_unchanged` | 테스트 있음 |
| F-API-002 | 거르기 · 정렬 · 검색 | `api.py` 「공용」 | | T-API-002-FUNC-001~005 → `test_api.ApiMoreTests.test_filter_order_search`(search는 yeast) | 테스트 있음 |
| F-API-003 | 한도 20 · offset | `api.py` 「공용」 · `settings/base.py` 「공용」 | | T-API-003-FUNC-001~005 → `test_api.ApiMoreTests.test_limit_and_offset` | 테스트 있음 |
| F-API-004 | 상세 · 오류 응답 | `api.py` 「공용」 | | T-API-004-FUNC-001 → `test_api.ApiTests.test_page_detail_opens`(오류 응답 행은 아직 없음) | 부분 |
| F-API-005 | 비노출 필드 400 | `api.py` 「공용」 · 각 페이지 모델(`api_fields` 없음) | | T-API-005-FUNC-001~003 → `test_api.ApiTests.test_fields_param_is_400` | 테스트 있음 |
| F-API-006 | URL 머리 = Site | `api.py` 「공용」 · Site 데이터 | | T-API-006-FUNC-001 → `test_api.ApiMoreTests.test_urls_follow_site_record` | 테스트 있음 |
| F-API-007 | images 목록 · 상세 | `api.py` 「공용」 | | T-API-007-FUNC-001~002 → `test_api.ApiMoreTests.test_images_endpoint` | 테스트 있음 |
| F-API-008 | documents 목록 | `api.py` 「공용」 | | T-API-008-FUNC-001 → `test_api.ApiMoreTests.test_documents_endpoint_empty` | 테스트 있음 |
| F-API-009 | sitemap.xml | `bakerydemo/urls.py` 「공용」 | | T-API-009-FUNC-001 → `test_api.ApiMoreTests.test_sitemap` | 테스트 있음 |
| F-API-010 | (INT) html_url 열림 · 개수 일치 | `api.py` 「공용」 | F-API-001 | T-API-010-INT-001 → `test_api.ApiMoreTests.test_html_urls_open` | 테스트 있음 |
| F-DATA-001 | 페이지 30개 그대로 | 모든 `migrations/` 「공용」 · `bakerydemodb` | | T-DATA-001-FUNC-001 → `test_data.DataTests.test_thirty_pages_by_type` · T-DATA-001-FUNC-002 → `test_page_urls_and_slugs_unchanged`(예제 데이터 기준. 원본 DB 자체는 `harness/snapshot.py` — 미작성) | 테스트 있음 |
| F-DATA-002 | 이미지 37개 그대로 | `migrations/` 「공용」 · `bakerydemo/media/` | | T-DATA-002-FUNC-001 → `test_data.DataTests.test_thirty_seven_images_with_files`(컬렉션은 아직 없음) | 부분 |
| F-DATA-003 | 글 태그 · 저자 · 날짜 | `blog/migrations/` 「공용」 | | T-DATA-003-FUNC-001 → `test_data.DataMoreTests.test_blog_tags_authors_dates` | 테스트 있음 |
| F-DATA-004 | 빵 원산지 · 종류 · 재료 | `breads/migrations/` 「공용」 | | T-DATA-004-FUNC-001 → `test_data.DataMoreTests.test_bread_origin_type_ingredients` | 테스트 있음 |
| F-DATA-005 | 매장 주소 · 좌표 · 영업시간 | `locations/migrations/` 「공용」 | | T-DATA-005-FUNC-001 → `test_data.DataMoreTests.test_location_address_coords_hours` | 테스트 있음 |
| F-DATA-006 | 문의 기록 · 푸터 · People · Site | `base/migrations/` 「공용」 | | T-DATA-006-FUNC-001 → `test_data.DataTests.test_submission_tags_footer`(People · Site는 아직 없음) | 부분 |
| F-COMMON-001 | About | `base/models.py:StandardPage` · `templates/base/standard_page.html` | | T-COMMON-001-FUNC-001 → `test_common.CommonTests.test_about_page` | 테스트 있음 |
| F-COMMON-002 | 갤러리 11장 | `base/models.py:GalleryPage` · `base/templatetags/gallery_tags.py:gallery` · `templates/tags/gallery.html` · `templates/base/gallery_page.html` | | T-COMMON-002-FUNC-001~002 → `test_common.CommonTests.test_gallery`(컬렉션 없음 행 포함) | 테스트 있음 |
| F-COMMON-003 | 푸터 | `templates/includes/footer.html` 「공용」 · `navigation_tags.py:get_footer_text` 「공용」 · `base/models.py:FooterText` | | T-COMMON-003-FUNC-001 → `test_common.CommonTests.test_footer` | 테스트 있음 |
| F-COMMON-004 | 본문 블록 5종 | `base/blocks.py` 「공용」 · `templates/blocks/*.html` 「공용」 | | T-COMMON-004-FUNC-001 → `test_common.CommonTests.test_body_blocks`(동영상은 가짜 finder — `tests/factories.py`) | 테스트 있음 |
| F-COMMON-005 | 404 | `templates/404.html` | | T-COMMON-005-FUNC-001 → `test_common.CommonTests.test_not_found` | 테스트 있음 |
| F-COMMON-006 | title · description | `templates/includes/head.html` 「공용」 | | T-COMMON-006-FUNC-001 → `test_common.CommonTests.test_title_and_description` | 테스트 있음 |

## 파일 → 기능 (역색인 — git diff 선별용)

공용 파일은 위 「공용」 표로 대신한다(전부 돌림). 경로는 `bakerydemo/bakerydemo/` 아래.

| 파일 | 기능 ID |
|---|---|
| `base/models.py` | F-HOME-001 · 002 · F-CONTACT-001~007 · F-COMMON-001 · 002 · 003 |
| `base/templatetags/gallery_tags.py` | F-COMMON-002 |
| `base/wagtail_hooks.py` | (관리자 화면만 — 범위 밖. 바뀌면 `manage.py check`만) |
| `base/management/commands/load_initial_data.py` · `base/fixtures/**` | F-DATA-001~006 (기준 데이터 — 바뀌면 전체) |
| `blog/models.py` | F-BLOG-001~009 · F-HOME-003 · 005 · F-SEARCH-001 · 008 · 010 |
| `breads/models.py` | F-BREAD-001~005 · F-HOME-003 · 005 · F-SEARCH-001 · 008 |
| `locations/models.py` · `locations/choices.py` | F-LOCATION-001~004 · F-HOME-003 · 005 · F-SEARCH-001 · 008 |
| `search/views.py` | F-SEARCH-001~010 · F-MENU-005 |
| `templates/base/home_page.html` | F-HOME-001~005 |
| `templates/base/form_page.html` · `form_page_landing.html` | F-CONTACT-001~003 · 007 |
| `templates/base/standard_page.html` | F-COMMON-001 |
| `templates/base/gallery_page.html` · `templates/tags/gallery.html` | F-COMMON-002 |
| `templates/blog/*.html` | F-BLOG-001~007 |
| `templates/breads/*.html` | F-BREAD-001~005 |
| `templates/locations/*.html` | F-LOCATION-001~004 |
| `templates/search/search_results.html` | F-SEARCH-001 · 003 |
| `templates/search/search_box.html` | (쓰는 곳 없음 — 바뀌어도 기능 영향 없음, 확인용 전체 1회 권장) |
| `templates/404.html` · `500.html` | F-COMMON-005 |
| `tests/test_<domain>.py` | 그 파일의 DOMAIN 기능 |

## 누락 · 확인 필요 보고

| 날짜 | 내용 | 처리 |
|---|---|---|
| 2026-12-14 | 테스트 칸 전부 비어 있음(5단계 전) | 5단계에 `feature-tests`가 채운다 |
| 2026-12-14 | F-MENU-003(☰)은 Django 테스트로 못 잡음 | 브라우저 시험 `tests/browser/hamburger.py`로 잡는다(사람이 별도 가상환경을 고름) |
| 2026-12-14 | 체크리스트의 예와 예제 데이터가 다른 곳: F-SEARCH-007 `q=the`는 6건뿐(2쪽 없음) · F-SEARCH-002 · F-API-002의 `bread`는 원본 Bagel 버그가 섞임 | 시험은 빵 12개를 더한 `sourdoughpaging`, `yeast`로 쓴다. 체크리스트는 고치지 않았다 |
