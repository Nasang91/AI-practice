# 완료 조건 전후 비교 보고 — 원본(Wagtail 2.16.3) ↔ 지금(Wagtail 8.1)

- **목적:** CLAUDE.md §1 「완료 조건」에 왔는지, 원본과 지금을 같은 입력으로 나란히 놓고 확인한다. 이번에는 확인만 했고 앱 · 테스트 · 데이터는 고치지 않았다.
- **읽는 사람이 할 판단:** 「달라짐」 표시가 붙은 줄을 받아들일지, 「미확인 · 미충족」 줄을 어떻게 끝낼지.

**결론(갱신 2026-12-14):** 완료 조건 1~4를 모두 채운다. 실제 DB를 올렸고(검색 기록 5 · 5행 복원), 기능 ID 70개 모두에 테스트가 붙어 73개가 통과한다. 유저가 보는 결과에서 달라진 곳은 이미 승인한 검색 Bagel 1건뿐이다.

> **갱신 이력:** 첫 판(같은 날)은 「실제 DB 미적용 · 기능 ID 35개 미연결 · 미커밋」이었다. 사람의 지시(「검색 기록 5건 모두 다시 넣고 실제 DB 올려 줘 · 조건 3 맞추도록 해 · 커밋 · origin main에 올려」)로 처리한 결과를 §2 · §4 · §5에 「갱신」으로 덧붙였다.

확인한 날: 2026-12-14. 첫 판의 확인에서는 실제 `bakerydemodb`와 `bakerydemo/media/`를 읽기와 복사에만 썼다(E-1). 갱신 때는 실제 DB에 마이그레이션을 적용했고, `media/`는 그대로다(§4 갱신).

---

## 0. 비교 방법 · 근거 명령

| ID | 무엇 | 명령(요지) | 요약 출력 |
|---|---|---|---|
| C-1 | 판 | `python3 ../setup/kituv.py pip list -p .venv` · `-p .venv312` · `pip check` | 아래 §1 |
| C-2 | 지금 테스트 | `.venv312/bin/python manage.py test bakerydemo.tests -v 2` | `Found 38 test(s).` · `Ran 38 tests in 4.372s` · `OK` |
| C-3 | 원본 테스트 | 기준선 커밋 `34c07b0`을 `git archive`로 scratchpad에 꺼내(이 커밋의 앱 코드는 `legacy-start`와 같다. `git diff --stat legacy-start 34c07b0 -- bakerydemo ':!bakerydemo/tests' requirements` → 출력 없음) 그 폴더에서 `.venv/bin/python manage.py test bakerydemo.tests -v 2` 실행 | `Found 38 test(s).` · `Ran 38 tests in 9.463s` · `OK` |
| C-4 | 실제 데이터 화면 · API 비교 | 실제 DB와 `media/`를 둘씩 복사했다. 「원본」 복사본은 `34c07b0` 코드와 `.venv`로 연다. 「지금」 복사본은 `.venv312`로 `migrate`와 `update_index`를 한 뒤 지금 코드로 연다. 양쪽에 Django test client로 같은 주소 77개를 요청하고, 화면에서 보이는 글 · 링크 · 이미지 alt와 API JSON을 비교했다. 주소 77개 = 화면 43개(페이지 30 + 태그 · 쪽 · 검색 · 404 · sitemap) + API 34개(목록 4 + 상세 30) | `wagtail [2, 16, 3, …] → [8, 1, 0, …]` · **`같은 주소 수: 76 / 77`** (다른 1개는 `/search/?q=bread`) |
| C-5 | ☰ 브라우저 시험 | `.venv-browser/bin/python -I …/hamburger.py`. 원본은 `34c07b0` 사본 + `.venv`. 지금은 마이그레이션한 복사본 + `APP_PYTHON=.venv312/bin/python` | 아래 §3 |
| C-6 | 데이터 개수 | 두 복사본을 SQLite 읽기 전용(`mode=ro`)으로 셌다 | 아래 §4 |

---

## 1. 판 (완료 조건 1)

| 항목 | 원본 `.venv` | 지금 `.venv312` | 목표 | 결과 | 근거 |
|---|---|---|---|---|---|
| Python | 3.10.22 | **3.12.16** | 3.12 | 충족 | C-1 `python --version` |
| Wagtail | 2.16.3 | **8.1** | 8.1 | 충족 | C-1 `wagtail 8.1` |
| Django | 4.0.10 | **6.0.11** | 6 | 충족 | C-1 `django 6.0.11` |
| 그 밖 | debug-toolbar 3.8.1 · DRF 3.15.1 · taggit 2.1.0 · modelcluster 5.3 · Pillow 9.5.0 · wagtailfontawesome 1.1.4 | debug-toolbar 8.0.0 · DRF 3.18.3 · taggit 6.1.0 · modelcluster 6.5.1 · Pillow 13.0.0 · wagtail-modeladmin 2.5.0 (wagtailfontawesome 없음) | — | — | C-1 |
| 의존성 충돌 | 없음 | 없음 | 없음 | 충족 | 양쪽 모두 `All installed packages are compatible` |
| `manage.py check` | — | `System check identified no issues (0 silenced).` | 오류 0 | 충족 | `.venv312/bin/python manage.py check` |
| 모델 변경 남음 | — | `No changes detected` | 없음 | 충족 | `.venv312/bin/python manage.py makemigrations --check --dry-run` |
| 원본 환경 보존 | `.venv`는 그대로 2.16.3 · 4.0.10 | — | 건드리지 않음 | 충족 | C-1. 단, `.venv`로 **지금 코드**는 뜨지 않는다: `.venv/bin/python manage.py check` → `ModuleNotFoundError: No module named 'wagtail_modeladmin'` |

wagtail이 8.1.1이 아니라 8.1인 것은 키트의 `exclude_newer` 2026-12-05 때문이다.

---

## 2. 기능 중심 테스트 (완료 조건 3)

| 항목 | 원본(기준선 `34c07b0`) | 지금 | 줄었나 | 근거 |
|---|---|---|---|---|
| 실행된 테스트 수 | 38 | 38 | 아니오 | C-3 · C-2 `Ran 38 tests` |
| 결과 | OK | OK | — | C-3 · C-2 |
| 건너뜀(skip) · expectedFailure | 0 | 0 | 아니오 | `-v 2` 출력에 `skipped` 0건. `grep -r skip\|expectedFailure bakerydemo/tests` 0건 |
| 테스트 이름 목록 | 38개 | 38개, 이름이 같다 | 아니오 | 두 출력에서 `test_… (모듈.클래스)`를 뽑아 `diff` → 같음 |
| `def test_` 수 (브라우저 2 포함) | 40 | 40 | 아니오 | `git grep -c '    def test_' 34c07b0 -- bakerydemo/tests` · 지금 같은 grep |
| `subTest(` 행 수 | 23 | 23 | 아니오 | 같은 방식 |
| `self.assert…` · `expect` 수 | 126 | 126 | 아니오 | 같은 방식 |
| 기대값 파일 9개의 키 수 | 같음 | 같음 | 아니오 | api · blog · bread · bread_extra · contact · data · location · menu · search 모두 최상위 키 수가 같다 |
| 기대값 값 개수 | `search.json` 213 | `search.json` **199** | **줄었음 (승인함)** | `git diff 34c07b0 -- bakerydemo/tests/expected/`: `bread` · `BREAD` 두 행에서 `Bread Bagel` 줄과 `["Bagel", "/breads/bagel/"]` 링크만 빠졌다. 나머지 8개 파일은 값 개수까지 같다 |
| 테스트 코드 변경 | — | `test_bread.py` 한 줄 | 검증은 줄지 않음 (승인함) | `timezone.utc` → `dt.timezone.utc`. Django 5.0에서 지워진 이름이고 같은 값이다 |
| ☰ 브라우저 시험 2개 | `Ran 2 tests in 2.701s` · `OK` | 마이그레이션한 복사본에서 `Ran 2 tests in 2.735s` · `OK` | 아니오 | C-5. 실제 DB(2.16 구조) 그대로 돌리면 `FAILED (failures=2)`. 서버가 500을 낸다: `no such column: wagtailcore_page.latest_revision_id` |
| 기능 ID 전부에 테스트 매핑 | — | `FEATURE_CHECKLIST.md` 기능 ID 70개 중 **35개만** 테스트 주석에 있다 | — | **미충족(완료 조건 3).** 빠진 35개: F-API-002 · 003 · 006~010, F-BLOG-007~009, F-BREAD-003, F-COMMON-001~006, F-CONTACT-007, F-DATA-003~005, F-HOME-001~005, F-MENU-007 · 008, F-SEARCH-002 · 004~007 · 009 · 010. `FEATURE_MAP.md`에도 「테스트 없음」으로 적혀 있다(예: 51 · 75 · 92행). 이번 테스트는 keep.md 기준으로 만들었기 때문이다 |

**갱신 — 완료 조건 3 충족.** 빠졌던 기능 35개에 테스트 35개를 더했다(새 클래스 9개: `HomeTests` · `CommonTests` · `MenuMoreTests` · `BlogMoreTests` · `BreadMoreTests` · `SearchMoreTests` · `ApiMoreTests` · `ContactMoreTests` · `DataMoreTests`, 공통 부품 `tests/factories.py`와 `compat.py`의 검색 기록 함수 2개).

| 항목 | 결과 | 근거 |
|---|---|---|
| 기대값의 출처 | 새 기대값 파일 9개(`home` · `common` · `*_more`)는 원본 코드 사본(`34c07b0`)에 `.venv`로 `RECORD_EXPECTED=1`을 걸어 뜬 값이다. 기존 9개 파일은 그대로다 | 원본 기록 실행: `Ran 35 tests in 8.315s` · `OK` |
| 원본에서 새 테스트 | 35개 통과. 체크리스트에서 온 상수도 원본에서 맞다 | 같은 실행 |
| 지금(`.venv312`) 전체 | `Found 73 test(s).` · `Ran 73 tests in 9.077s` · `OK`. 순서를 뒤집은 `--reverse`도 `OK` | `.venv312/bin/python manage.py test bakerydemo.tests` |
| 건너뜀 | 0 | — |
| 기능 ID ↔ 테스트 | 체크리스트 70개 = 테스트 주석 70개. `FEATURE_MAP.md`에서 「테스트 없음」 0행, 매핑에만 있는 테스트 ID 0 | `grep -ohE "F-…"` 비교 · `comm` |
| 기존 테스트 | 이번에 고치지 않았다. 같은 파일 끝에 새 클래스만 더했다 | `git diff`(새 클래스 · import만) |

체크리스트의 예와 다르게 쓴 곳 3개 — 원본 동작은 같고 입력만 바꿨다.
1. F-SEARCH-007: 체크리스트 예 `q=the`는 예제 데이터에서 6건뿐이라 2쪽이 생기지 않는다(원본 실행에서 `6 != 10`). 시험 안에서 빵 12개를 더해 `sourdoughpaging`(12건)으로 쓴다.
2. F-SEARCH-002 · F-API-002: `bread`로 검색하면 원본의 Bagel 버그가 섞이므로 `yeast`로 쓴다.
3. F-SEARCH-005(공백 검색어): 원본도 새 판도 **500**이다. 체크리스트 🔶1에 「버그 의심」으로 적힌 동작을 그대로 지키고, 테스트 TYPE을 `REG`로 붙였다.

`notes/decisions.md`는 **없다**(`ls notes/`). 그래서 이번 대화에서 내리신 판단을 근거로 적는다(2026-12-14, 업그레이드 작업 중 질문에 대한 답).
1. 검색 Bagel: 「변경 수용 · 기대값 갱신」
2. `test_bread.py`의 `timezone.utc`: 「고쳐도 됨」
3. ☰ 브라우저 시험: 「지금은 건너뜀」 — 이번 보고에서는 복사본으로 확인만 했다
4. (갱신) 검색 기록: 「5건 모두 다시 넣고 실제 DB 올려 줘」 · 「조건 3 맞추도록 해」 · 「커밋 만들고 origin main에 올려」

---

## 3. 화면 — keep.md 줄마다

- 「테스트」 칸은 C-3(원본)과 C-2(지금)의 결과다. 테스트는 예제 데이터를 넣은 테스트 DB에서 돌고, 기대값은 원본 출력이다.
- 「실제 데이터」 칸은 C-4 결과다. 실제 DB 복사본에서 같은 주소를 원본과 지금으로 열어 보이는 글 · 링크를 비교했다.
- 「달라짐」은 유저가 보는 결과가 달라졌는지다.

| keep.md | 줄 요지 | 테스트 (원본 → 지금) | 실제 데이터 (C-4) | 달라짐 |
|---|---|---|---|---|
| 1-1 | 로고 · 위 메뉴가 모든 화면에 | `test_logo_and_menu_on_every_page` ok → ok | 화면 43개의 글 · 링크가 같다 | 없음 |
| 1-2 | 메뉴 6개 순서 | `test_menu_six_items_in_order` ok → ok | 같음 | 없음 |
| 1-3 | 현재 섹션 `active` | `test_current_section_is_active` ok → ok | (글 · 링크만 비교. class는 테스트로 봄) | 없음 |
| 1-4 | 좁은 화면 ☰ 열기 · 닫기 | `test_hamburger_button_targets_menu` ok → ok, 브라우저 `test_narrow_toggle_opens_and_closes_menu` · `test_wide_screen_shows_menu_without_button` ok → ok | C-5(마이그레이션한 복사본) | 없음 |
| 1-5 | 모든 페이지로 감 · breadcrumb | `test_every_page_reachable_and_breadcrumb_home` ok → ok | 페이지 30개 모두 200, 같은 글 | 없음 |
| 2-1 | 블로그 글 순서 · 6편 | `test_posts_newest_first` ok → ok | `/blog/` 같음 | 없음 |
| 2-2 | 카드: 이미지 · 제목 · 소개 · 날짜 · 저자 | `test_post_cards_show_image_title_intro_date_authors` ok → ok | 같음(이미지 alt 포함) | 없음 |
| 2-3 | 태그 목록 · 태그로 거르기(`yeast` → 3편) | `test_tag_list_and_filter` ok → ok | `/blog/tags/yeast/` 같음 | 없음 |
| 2-4 | 「Viewing all blog posts by …」 | `test_tag_page_heading` ok → ok | 같음 | 없음 |
| 2-5 | 없는 태그 → 안내와 함께 목록으로 | `test_unknown_tag_redirects_with_message` ok → ok | `/blog/tags/no-such-tag/` 상태 · 이동 주소 같음 | 없음 |
| 2-6 | 글 상세 | `test_post_detail` ok → ok | 글 6개 같음 | 없음 |
| 3-1 | 빵 목록: 원산지 · 종류 | `test_list_shows_origin_and_type` ok → ok | `/breads/` 같음 | 없음 |
| 3-2 | 빵 상세: 원산지 · 종류 · 재료 | `test_detail_shows_origin_type_ingredients` · `test_detail_shows_ingredient_list` ok → ok | 빵 11개 같음 | 없음 |
| 3-3 | 최신순 · 12개씩 쪽 | `test_newest_first_and_paging` · `test_paging_splits_at_twelve` ok → ok | `/breads/?page=2` · `?page=x` 같음 | 없음 |
| 3-4 | 빵 11개 모두 | `test_all_eleven_breads_listed` ok → ok | 같음 | 없음 |
| 4-1 | 매장 목록 이름순 · 주소 · Map 링크 | `test_list_by_name_with_address_and_map_link` ok → ok | `/locations/` 같음 | 없음 |
| 4-2 | 영업시간 | `test_opening_hours` ok → ok | 매장 6개 같음 | 없음 |
| 4-3 | 영업 상태 문구 | `test_open_status_at_fixed_times` (고정 시각 9행) ok → ok | 같은 시각에 열어 같은 문구 | 없음 |
| 4-4 | 주소 · Google 지도(위도 · 경도 · 마커) | `test_address_and_map` ok → ok | 같음 | 없음. **지도가 실제로 그려지는지는 미확인**(§6) |
| 5-1 | 위 검색창 → 결과 화면 | `test_header_search_box_goes_to_results` ok → ok | — | 없음 |
| 5-2 | 결과에 글 · 빵 · 매장 + 종류 이름 · 링크 | `test_results_with_kind_and_link` ok → ok (기대값 갱신 뒤) | `anpan` · `yeast` · `reykjavik` · `Höfn` 같음. **`bread`만 다름** | **달라짐 — 유저가 보는 결과다.** `bread`(·`BREAD`) 검색 결과가 6건에서 5건이 되고 `Bread Bagel` 줄과 링크가 빠진다. 원본은 같은 번호 39의 이미지 제목 「Rye Bread」가 빵 Bagel에 섞여 매칭되던 버그(버그 의심 → 원인 확인)였다. 이미 승인함 |
| 5-3 | 「No results found」 · 「You didn’t search for anything!」 | `test_no_results_and_empty_query_messages` ok → ok | `?q=zzzz` · `/search/` 같음 | 없음 |
| 5-4 | 공개 페이지만 | `test_only_live_pages` ok → ok | — | 없음 |
| 6-1 | 문의 양식 5칸 · 필수 · Purpose 3개 | `test_form_has_five_required_fields` ok → ok | `/contact-us/` 같음(입력 칸 · 선택지 포함) | 없음 |
| 6-2 | 잘못 보내면 오류 | `test_invalid_input_not_sent` ok → ok | (복사본에서 보내 보지 않음) | 없음 |
| 6-3 | 감사 화면 | `test_valid_submit_shows_thanks` ok → ok | (같음) | 없음 |
| 6-4 | 제출 기록 저장 | `test_submission_is_stored` ok → ok | (같음) | 없음 |
| 6-5 | 메일 발송(받는 · 보내는 주소 · 제목) | `test_mail_is_sent` ok → ok | (같음) | 없음. 개발 설정에서 콘솔에 찍히는지는 미확인(§6) |
| 7-1 | `/api/v2/pages/` 200 · total 30 · 항목 모양 | `test_pages_list_shape` ok → ok | 목록 4개 주소의 JSON이 같다 | 없음 |
| 7-2 | 항목 이름 · 값이 전후 같다 | `test_pages_full_response_unchanged` ok → ok | **실제 데이터로도 같다** | 없음 |
| 7-3 | 상세 `/api/v2/pages/<id>/` | `test_page_detail_opens` ok → ok | 상세 30개 JSON 같음 | 없음 |
| 7-4 | `fields=` 요청은 400 | `test_fields_param_is_400` ok → ok | `?fields=title` 상태 · 본문 같음 | 없음 |
| 8-1 ~ 8-4 | 데이터 | `test_thirty_pages_by_type` · `test_thirty_seven_images_with_files` · `test_page_urls_and_slugs_unchanged` · `test_submission_tags_footer` ok → ok | §4 | §4 |

C-4에 덧붙여, 없는 주소 `/no-such-page/`(404 화면)와 `/sitemap.xml`도 원본과 같다.

---

## 4. 데이터 (완료 조건 2 · 4)

| 항목 | 원본(실제 DB 복사본, 2.16) | 지금(같은 복사본에 `.venv312`로 `migrate`와 `update_index`) | 같음 | 유저가 보는 결과 | 근거 |
|---|---|---|---|---|---|
| **실제 DB에 마이그레이션 적용** | 185개 적용(2.16 구조) | **적용 안 함.** 실제 DB는 그대로다 | — | **미충족(완료 조건 2)** | `bakerydemodb` sha256 `7420a0ce…`이 확인 전후 같다. 올리는 순서를 보여 드렸지만 승인 전이라 실행하지 않았다 |
| 복사본 마이그레이션 | — | 62개 적용, `exit 0`, 적용 안 된 것 0 | — | — | `migrate` 출력에 `Applying … OK` 62줄 · `showmigrations`에 `[ ]` 0개 · 적용 수 185 → 247 |
| 페이지(루트 제외) · 공개 | 30 · 30 | 30 · 30 | 같음 | 없음 | C-6 |
| 페이지 `url_path` · slug 전체 | 지문 `753e1f17359b` | `753e1f17359b` | 같음 | 없음 | C-6 (id순 전체 목록의 sha256 앞 12자) |
| 이미지 | 37 | 37 | 같음 | 없음 | C-6 |
| 이미지 파일 경로 전체 | 지문 `bfedeeace295` | `bfedeeace295` | 같음 | 없음 | C-6. 파일 자체는 `media/`가 그대로다(E-1) |
| 문의 제출 · `form_data` 내용 | 1 · `{"purpose": "Feedback", "subject": "What's up?", …` | 1 · 같은 글 | 같음 | 없음 | C-6 |
| 태그 · 블로그 태그 연결 | 13 · 12 | 13 · 12 | 같음 | 없음 | C-6 |
| 푸터 문구 · 사람 · 빵 재료 · 영업시간 | 1 · 4 · 5 · 42 | 1 · 4 · 5 · 42 | 같음 | 없음 | C-6 |
| 그룹 페이지 권한 | 7 | 7 | 같음 | 없음(관리자 권한) | C-6 |
| 검색 색인 | 72행 | `update_index` → `indexed 72 objects` | 같음 | 없음 | `update_index` 출력 |
| **검색 기록(검색어 · 일일 조회 수)** | 옛 표 `wagtailsearch_query` 5 · `querydailyhits` 5 | 옛 표 **없음**(`no such table`). 새 표 `wagtailsearchpromotions_query` · `querydailyhits` **0 · 0** | **다름 — 지워진다** | 아니오(관리자 화면의 검색 추천 · 통계에서만 보인다) | C-6. `gap.md` D3의 예상과 같다. Wagtail `search` 마이그레이션 0008이 표를 지우고, 옮겨 주던 `search_promotions` 0004는 6.0부터 빈 마이그레이션이다. 5건 중 2건(`bread` · `iceland`, 2026-12-14)은 예전 시험이 남긴 기록이다 |
| 사용자 | 1 | 1 | 같음 | 없음 | C-6 |

**완료 조건 4**: API 응답은 실제 데이터로도 같고, 페이지 30 · 이미지 37도 같다(복사본 기준). 실제 DB에서는 아직 확인하지 않았다.

### 갱신 — 실제 DB를 올렸다 (완료 조건 2 · 4 충족)

| 단계 | 한 일 | 결과 | 근거 |
|---|---|---|---|
| 1 백업 | `backups/`(새로 만듦, `.gitignore`에 `/backups/`)에 바이트가 같은 사본과 SQLite 백업본 두 개 | 바이트 사본 sha256 `7420a0ce928c71f5…` = 원본. 백업본은 SQL 덤프 해시 `2b3d98ce0e7ea872` = 원본, `integrity_check` → `ok` | `backups/bakerydemodb-2.16-exact.sqlite3` · `backups/bakerydemodb-2.16-20261214-174053.sqlite3` |
| 2 빼 두기 | 검색어 5 · 일일 조회 5행을 JSON으로 | `빼 둔 검색 기록: 5 5` | `backups/search-history-2.16.json` · 올리기 전 개수 `backups/before-counts.json` · `media` 해시 `backups/media-before.sha256` |
| 3 예행연습 | 백업본의 복사본에 4~6단계를 그대로 | 마이그레이션 62개 · 복원 5 · 5 · 색인 72. 개수 차이는 검색 기록 표의 자리와 적용된 마이그레이션 수(185 → 247)뿐. 복원 뒤 새 검색이 6번으로 쌓이고 `bread` 조회 수가 1 → 2로 는다 | scratchpad `rehearsal/` |
| 4 마이그레이션 | `.venv312/bin/python manage.py migrate` (실제 DB, 서버 꺼진 상태) | `migrate exit 0`, `OK` 62줄, `showmigrations`의 `[ ]` 0개 | `backups/migrate-real.txt` |
| 5 다시 넣기 | 새 표 `wagtailsearchpromotions_query` · `querydailyhits`에 같은 id · 값으로 | `다시 넣음: 5 5` — `(1, 'chocolate') … (5, 'iceland')`, 날짜 · 조회 수 그대로 | `manage.py shell` 출력 |
| 6 검색 색인 | `.venv312/bin/python manage.py update_index` | `default: indexed 72 objects` | 명령 출력 |
| 7 확인 | 개수 · 화면 · API · ☰ | 개수는 예행연습과 같다(`실제 DB 개수 = 예행연습 개수`, `backups/after-counts.json`): 페이지 30 · 이미지 37 · 문의 1 · 태그 13 · 권한 7 · 검색 기록 5 · 5 · 색인 72. 원본 화면과 견주면 `같은 주소 수: 76 / 77`(다른 1개는 승인한 `/search/?q=bread`). ☰ 브라우저 시험 `Ran 2 tests in 3.187s` · `OK` | C-4와 같은 스크립트를 올린 실제 DB의 복사본에 적용 |
| media | 손대지 않음 | 96개 파일 해시 목록이 올리기 전과 같다(`media 그대로`) | `diff` 대 `backups/media-before.sha256` |

올린 뒤 실제 DB의 sha256은 `782a168e6277e35f…`이다. 되돌리려면 서버를 끄고 `backups/bakerydemodb-2.16-exact.sqlite3`를 `bakerydemodb`로 복사하면 된다(이 경우 코드도 `.venv`의 2.16 판으로 돌려야 한다).

---

## 5. 커밋

| 항목 | 원본 | 지금 | 결과 | 근거 |
|---|---|---|---|---|
| 브랜치 | `main` 하나 | `main` 하나(+ `origin/main`) | 규칙대로 | `git branch -a` |
| 태그 `legacy-start` | `e6ce35a` | `e6ce35a651f0…` | 그대로 | `git rev-parse legacy-start^{commit}` |
| 업그레이드 변경 커밋 | — | **커밋 안 됨.** 수정 24개 + 새 파일 9개(마이그레이션 2 · Font Awesome CSS와 글꼴 7) | 미완료(직접 하시기로 함) | `git diff --name-only \| wc -l` → 24 · `git ls-files --others --exclude-standard \| wc -l` → 9 |
| 원격과의 차이 | — | `main...origin/main [ahead 2]` (`34c07b0` · `574de9d` 안 올림) | 푸시 안 함 | `git status -sb` · `git rev-list --count origin/main..main` → 2 |
| 커밋 대상에 섞이면 안 되는 것 | — | `.venv312/`는 `.gitignore`의 `.venv*/`로 빠진다. `bakerydemodb`도 무시된다 | 이상 없음 | `git ls-files --others --exclude-standard`에 없음 |
| **갱신** 커밋 · 푸시 | — | 사람의 지시로 `main`에 커밋 3개(업그레이드 코드 · 완료 조건 3 테스트 · 이 보고와 매핑)를 만들고 `origin main`에 올렸다. `backups/`(DB 사본)는 `.gitignore`로 빠진다 | 완료 | `git log --oneline origin/main` |

---

## 6. 확인하지 못한 줄 — 직접 보는 방법

| 줄 | 왜 못 봤나 | 직접 보는 방법 |
|---|---|---|
| 실제 DB에서의 화면 · API · 개수 (완료 조건 2 · 4) | 첫 판: 실제 DB를 올리지 않았다. **갱신: 올렸고, 올린 실제 DB의 복사본으로 76/77 · 개수를 확인했다(§4 갱신).** 사람의 눈으로는 아직 보지 않았다 | `.venv312/bin/python manage.py runserver 8040`을 띄우고 http://127.0.0.1:8040/ 에서 메뉴 6개, `/blog/`, `/breads/`, `/locations/`, `/search/?q=anpan`, `/contact-us/`, `/api/v2/pages/`(`total_count` 30)를 연다 |
| 4-4 Google 지도가 실제로 그려지는가 | 테스트와 C-4는 HTML의 위도 · 경도 · 마커 값만 본다. 지도는 Google 키와 네트워크가 있어야 그려진다 | 위 서버에서 `/locations/reykjavik/`을 열어 지도와 마커가 보이는지 본다 |
| 사람이 보는 모양(글꼴 · 아이콘 · 레이아웃) | 글 · 링크만 비교했고 화면 캡처는 비교하지 않았다. Font Awesome은 같은 파일을 정적 파일로 옮겼다(sha 같음) | 위 서버에서 푸터 아이콘, 블로그 카드, 좁은 화면(폭 375)의 ☰ 단추를 원본 화면과 견준다 |
| 6-5 개발 설정에서 메일이 콘솔에 찍히는가 | 테스트는 메일 보관함(`mail.outbox`)으로만 봤다 | 위 서버에서 `/contact-us/`에 보내고, 서버를 띄운 터미널에 `Subject: Contact message from Wagtail Demo site`가 찍히는지 본다 |
| 관리자 화면(`/admin/`) | keep.md 범위 밖이라 보지 않았다 | 필요하면 `/admin/`에 로그인해 페이지 트리와 검색 추천 메뉴가 열리는지 본다 |

E-1 원본 보존: `shasum -a 256 bakerydemodb` → `7420a0ce928c…` (확인 전후 같음). `media/` 파일 96개의 해시 목록을 다시 해시 → `13c0febd724b…` (확인 전후 같음).

비교에 쓴 출력은 scratchpad `/private/tmp/claude-501/s/074667763904/scratchpad/ev/`에 남아 있다(임시 폴더라 지워질 수 있다): `test312.txt` · `test-orig.txt` · `screens-diff.txt` · `counts-orig.json` · `counts-new.json` · `browser-orig.txt` · `browser-312-migrated.txt`.

---

## 7. 사람이 판단할 것

1. ~~검색 기록 5 · 5행~~ — 정함: 5건 모두 다시 넣었다(§4 갱신).
2. ~~완료 조건 3의 기능 ID 매핑~~ — 정함: 테스트를 더해 70개 모두 연결했다(§2 갱신).
3. **공백 검색어 500(F-SEARCH-005):** 원본 동작이라 지켰다. 고칠지 정해 주세요(고치면 이 테스트의 기대값이 바뀐다).
4. **CLAUDE.md의 실행 명령:** 아직 `.venv`(2.16)를 가리킨다. 이제 지금 코드는 `.venv312`로만 뜬다. 바꿀지 정해 주세요.
5. **검색 Bagel 변경을 문서에 남길지:** `FEATURE_CHECKLIST.md` F-SEARCH-001 · 002와 `problems.md` 128행에는 아직 「`bread` → 6건」이 적혀 있다. 판단 기록용 `notes/decisions.md`를 만들지도 정해 주세요.
