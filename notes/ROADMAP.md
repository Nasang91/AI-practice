# 현대화 로드맵 — bakerydemo 2022 → Wagtail 8.1 · Django 6.0 · Python 3.12

- **목적:** 각 단계를 독립적으로 검증 가능한 순서로 나누고, 단계마다 무엇을 바꾸고 무엇을 지키는지, 어떻게 검증 · 리뷰 · 기록하는지 정한다.
- **읽는 사람이 할 판단:** ① 단계 순서와 경유 버전 ② 「사람이 정할 것」 표의 결정들 ③ 단계 1에 들어가기 전 선행 조건이 갖춰졌는가.
- **현 상태:** 계획만 있다. **현대화 작업은 하지 않았다**(앱 코드 · 패키지 · DB 그대로). 실행은 스킬 `modernize-step <단계>`로 한 단계씩.

## 0. 최상위 목적과 완료 조건 (두괄식)

**목적:** 유저가 쓰는 화면과 외부 연동 API의 동작을 하나도 바꾸지 않고, 지원이 끝난 Wagtail 2.16 · Django 4.0 · Python 3.10을 Wagtail 8.1 · Django 6.0 · Python 3.12로 올린다.

| 구분 | 완료 조건 | 확인 방법 |
|---|---|---|
| 정량 1 | `pip freeze`: wagtail 8.1.x · Django 6.0.x, `python --version` 3.12.x | 명령 출력 |
| 정량 2 | `manage.py check` 오류 0 · `makemigrations --check --dry-run` 변경 없음 · `python -Wa manage.py test`에 이 저장소 코드에서 나온 deprecation 경고 0 | 명령 출력 |
| 정량 3 | `notes/FEATURE_CHECKLIST.md`의 기능 ID 전부가 `FEATURE_MAP.md`에서 테스트와 이어지고(브라우저 전용 · 사람이 뺀 것 제외) 전체 회귀가 **기준선과 같은 수로** 통과 | `manage.py test` · `harness/check_ids.py` |
| 정량 4 | `/api/v2/pages/`(전 쪽) · `/api/v2/images/` · `sitemap.xml` 응답과 DB 스냅샷(페이지 30 · 이미지 37 · 태그 · 영업시간 · 문의 기록)이 기준선과 같다 | `harness/snapshot.py` diff |
| 정성 | 사람이 `notes/request.md`의 8가지를 화면에서 확인 · 테스트를 통과시키려고 기대 결과를 바꾼 곳이 없다 · 모든 단계의 리뷰에 「필수 수정 없음」 | 사람 확인 · `notes/review-log.md` |

**보존 대상(모든 단계 공통):** `notes/request.md` 8가지 = 체크리스트의 MENU · BLOG · BREAD · LOCATION · SEARCH · CONTACT · API · DATA 전부, 그리고 HOME · COMMON. 🔶(버그 의심)은 사람이 정한 대로(아래 「사람이 정할 것」).

## 1. 맥락 — 어떻게 이 로드맵을 만들었나

| 순서 | 한 일 | 산출물 |
|---|---|---|
| 1 | 요청 · 지킬 기능 읽기 | `notes/request.md` · `notes/keep.md` |
| 2 | 코드 전체(주소 → 뷰 → 모델 → 템플릿)를 읽고 복사본 DB로 실행해 기능 70개를 ID로 고정 | `notes/FEATURE_CHECKLIST.md` |
| 3 | 기능 → 코드(파일:함수) 매핑, 공용 코드, 파일 → 기능 역색인 | `notes/FEATURE_MAP.md` |
| 4 | 공식 릴리스 노트(Wagtail 3.0~8.1 전부 · Django 4.0~6.1 · Python 3.12)를 읽고 이 코드에 걸리는 변경을 grep으로 찾아 31개(높음 8 · 중간 9 · 낮음 14) 목록화 | 아래 2절 |
| 5 | 공식 권고 「feature release를 하나씩, Django · Python은 Wagtail과 따로」(https://docs.wagtail.org/en/stable/releases/upgrading.html) + LTS(4.1 · 5.2 · 6.3 · 7.0 · 7.4)를 경유점으로 단계 분해 | 3~4절 |

## 2. 문제 · 근본 원인 · 영향 기능

**문제:** 지금 코드는 Wagtail 2.16에서만 동작하는 경로 · API에 묶여 있고, 테스트가 없어 올렸을 때 무엇이 깨지는지 알 수 없다. **근본 원인:** 2022년 이후 Wagtail 3.0~8.0이 옛 경로 · 패널 · 앱을 차례로 제거했고(아래 높음 항목), 의존 패키지 하한이 목표 버전과 맞지 않는다.

| 위험 | 변경(제거 버전) | 이 코드의 위치 | 영향 기능 | 해결 단계 |
|---|---|---|---|---|
| 높음 | `wagtail.core.*` → `wagtail.*` (3.0 이동 · 5.0 제거) | 50줄 · 18파일: `urls.py:9` · `search/views.py:5` · 각 `models.py` · `navigation_tags.py:3` · `blocks.py:3` · `settings/base.py:60` · 마이그레이션 10개 | 전부(기동 실패) | 1 |
| 높음 | 전용 패널 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` → `FieldPanel` (3.0 · 5.0 제거) | `blog/models.py:13,38,82-83` · `breads/models.py:127-128` · `locations/models.py:169-170` · `base/models.py:60,129-130,253-265,321-322,356-357` | 전부(모델 import 실패) | 1 |
| 높음 | StreamField `use_json_field=True` (3.0 권장 · 5.0 필수) — **DB 데이터 변환** | 7곳: `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · `base/models.py:124,174,306,350` | 모든 본문 · F-COMMON-004 · F-DATA · F-API-001 | 1 |
| 높음 | 스키마 마이그레이션(리비전 · `FormSubmission.form_data` JSONField · 참조 색인) | `bakerydemodb` | F-DATA-001~006 · F-CONTACT-004 | 1~4 |
| 높음 | `wagtailfontawesome` 1.x가 `pkg_resources` · `wagtail.core`를 import (5.0+에서 기동 실패) | `settings/base.py:65` · `templates/includes/head.html:30-31` | 전 화면 head(아이콘) | 2 |
| 높음 | `wagtail.search.models.Query` → `wagtail.contrib.search_promotions` (5.0) | `search/views.py:6,38,41` | F-SEARCH-006 · 기동 | 2 |
| 높음 | `wagtail.contrib.modeladmin` 제거 → `wagtail-modeladmin` (6.0) | `settings/base.py:57` · `base/wagtail_hooks.py` | 관리자 메뉴만(유저 화면 영향 없음 — 단 기동) | 3 |
| 높음 | 의존 패키지 하한(Pillow ≥10.1 · DRF ≥3.18 · django-filter ≥23.3 · taggit ≥5 · modelcluster ≥6.5 …) | `requirements/base.txt` | 기동 · 이미지 | 1~4 |
| 중간 | 템플릿의 `self` 변수(8.1 존속 미확인) | `base.html:7,12` · `head.html:16` · `blog_page.html:6` · `location_page.html:14` · `gallery_page.html:5` | 모든 화면 제목 · 메뉴 active | 4(각 단계에서 확인) |
| 중간 | `/api/v2/` 8.1까지 유지(8.2 deprecation) · StreamField 직렬화 변화 가능(추측) | `api.py` | F-API-001~010 | 1 · 4 |
| 중간 | 검색 엔진 내부 이동(7.2 modelsearch) · 결과 순서 변화 가능(추측) | `search/views.py` | F-SEARCH-001~010 | 4 |
| 중간 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` 제거(Django 5.1) | `settings/production.py:92,101,110` | 운영 정적 · 미디어 | 3 |
| 중간 | `debug_toolbar` 무조건 로드 · 버전 상한 `<4` | `urls.py:5,24` · `settings/base.py:66,78` | 기동 | 3 |
| 중간 | fixture(`load_initial_data`)에 locale 없음 · `wagtailsearch.query` 라벨(7.3 · 5.0) | `base/fixtures/bakerydemo.json` | 시험의 기준 데이터 Fixture | 2 · 4 |
| 낮음 | `BASE_URL` → `WAGTAILADMIN_BASE_URL`(3.0 · 5.0) · `USE_L10N`(Django 5.0) · `INDEX` → `INDEX_PREFIX`(7.2 · 8.0) · `@route`(8.1 문서에 없음 — 미확인) · `classname="full"` · sitemap(8.1, i18n) | `settings/dev.py:8` · `production.py:34` · `base.py:152,181-183` · `blog/models.py:181-182` | F-BLOG-004 · 005(`@route`) · F-API-009(sitemap) | 1 · 3 · 4 |

근거 URL: https://docs.wagtail.org/en/stable/releases/3.0.html · 5.0.html · 6.0.html · 7.0.html · 7.2.html · 7.3.html · 8.0.html · 8.1.html(모두 같은 경로 꼴), https://docs.djangoproject.com/en/6.0/releases/6.0/ · https://docs.djangoproject.com/en/6.0/howto/upgrade-version/. 세부 문구는 실행 단계에서 원문을 다시 확인한다(조사 요약은 요약 모델을 거쳤다).

## 3. 변경 대상 / 변경하지 않을 대상

| 구분 | 파일 |
|---|---|
| **바꿀 수 있는 곳(단계별로 좁힌다)** | `requirements/base.txt` · `requirements/production.txt` · `bakerydemo/settings/*.py` · `bakerydemo/urls.py` · 각 앱 `models.py` · `base/blocks.py` · `base/templatetags/navigation_tags.py` · `base/wagtail_hooks.py` · `search/views.py` · `templates/includes/head.html` · 템플릿의 `self` → `page`(필요할 때만) · 각 앱 `migrations/`(import 경로 수정 + 새 마이그레이션 추가) · `tests/compat.py` |
| **바꾸지 않을 것** | 시험 파일(`tests/test_*.py` · 행 데이터) · `tests/factories.py` · `fixtures.py` · `asserts.py`(베이스라인 뒤) · `notes/FEATURE_CHECKLIST.md` 기대 결과 · `notes/request.md` · `keep.md` · 유저가 보는 템플릿의 글자 · 순서 · 주소 · `api.py`의 엔드포인트 이름 · `bakerydemodb` 원본(백업 · 복사본으로만 시험) · `bakerydemo/media/` · 키트(`../setup/` · `../.tools/`) |
| **범위 밖(하지 않는다)** | jQuery · Bootstrap 교체, 디자인 변경, 🔶 버그 수정(사람이 따로 정하지 않는 한), 관리자 화면 개선, ES 운영 설정의 실제 검증 |

## 4. 단계

공통 규칙(모든 단계):
- 선행: 앞 단계 기록이 「완료」 + 리뷰 「필수 수정 없음」. 시작 시 전체 테스트가 통과(기준선).
- **DB:** 각 단계는 `bakerydemodb`의 복사본(`bakerydemodb.stepN`)에서 `migrate`를 먼저 해 보고, 스냅샷 diff가 같을 때만 사람의 승인 후 원본에 적용한다(백업 `bakerydemodb.bak-stepN` 먼저).
- **패키지:** 설치 · 가상환경 생성은 사람의 승인 후. 단계마다 `pip freeze`를 `requirements/lock-stepN.txt`로 남긴다(제안 — 사람이 정할 것 ⑤).
- **영향 범위:** 작업 전 · 후 `map-sync`의 「선별」. 패키지 버전 변경은 「공용」(`requirements*`)이므로 **모든 단계는 결국 전체 회귀**를 돈다. 선별은 단계 안의 작은 수정(작업 2, 3 …)마다 빠르게 확인하는 데 쓴다.
- **실패 시:** 원인을 추적해(경고 · 트레이스백 → 릴리스 노트의 해당 항목 → 바꿀 파일) 바꿀 파일 안에서 고치고 같은 테스트를 다시 돈다. 테스트 기대 결과 · 체크리스트는 바꾸지 않는다. 두 번 실패하면 멈추고 보고.
- **명령:** `-Wa`로 deprecation 경고를 함께 본다: `.venv/bin/python -Wa manage.py test`.

### 단계 0 — 기준선 · 하네스 (선행, 코드 변경 없음)

| 항목 | 내용 |
|---|---|
| 목적 | 「올리기 전」을 숫자로 고정한다. 이게 없으면 이후 단계의 「그대로」를 증명할 수 없다 |
| 선행 조건 | 체크리스트 · 테스트 기준 · 매핑(완료) · 사람이 「사람이 정할 것」 ①②③ 결정 |
| 해결 대상 | 테스트 0개 · 비교 기준 없음 |
| 변경 범위 | 새 파일만: `bakerydemo/tests/**`(스킬 `feature-tests`) · `harness/check_ids.py` · `select_tests.py` · `snapshot.py` · `notes/baseline/`(스냅샷 JSON). 앱 코드 변경 없음 |
| 작업 방법 | ① `feature-tests`로 DOMAIN별 테스트 → 지금 코드에서 전부 통과 ② `snapshot.py`로 원본 DB · API · sitemap 스냅샷 ③ `-Wa` 경고 목록 저장 ④ 매핑 테스트 칸 채움 ⑤ 사람이 커밋 + 태그 `baseline` |
| 예상 결과 | 테스트 N개(기능 ID 약 70개 대응) 전부 통과, 경고 목록 = 1~4단계 할 일 목록과 일치 |
| 완료 조건 | 전체 통과 · `check_ids.py` 위반 0 · 스냅샷 저장 · 태그 `baseline` |
| 참조 기능 · 테스트 | 전 기능 ID · `T-*-*-FUNC/INT-*` 전부 |
| 하네스 | `.venv/bin/python manage.py test` · `.venv/bin/python harness/check_ids.py` · `.venv/bin/python harness/snapshot.py --label baseline` |

### 단계 1 — Wagtail 2.16 → 4.1 LTS(→ 4.2) · Django 4.0 → 4.2 LTS · Python 3.10 유지

| 항목 | 내용 |
|---|---|
| 목적 | 5.0이 지우는 옛 경로 · 패널 · StreamField 저장 형식을 **아직 둘 다 동작할 때** 새 방식으로 옮긴다 |
| 선행 조건 | 단계 0 완료 · 태그 `baseline` |
| 해결 대상 | 높음: `wagtail.core` 경로 · 전용 패널 · `use_json_field` · 의존 하한(taggit ≥3 등) / 낮음: `BASE_URL` · `classname="full"` |
| 바꿀 파일 | `requirements/base.txt` · `settings/base.py` · `settings/dev.py` · `settings/production.py`(`BASE_URL`만) · `urls.py` · `search/views.py`(import만) · `blog/` · `breads/` · `locations/` · `base/`의 `models.py` · `base/blocks.py` · `navigation_tags.py` · `load_initial_data.py` · 마이그레이션 10개(import 경로) + 새 마이그레이션(`use_json_field`) · `tests/compat.py` |
| 바꾸지 않을 것 | 템플릿 전부 · `api.py` · `wagtail_hooks.py`(아직 동작) · 시험 파일 |
| 작업 방법 | ① 3.0 → 3.x 최신 패치로 올리고 `wagtail updatemodulepaths`로 경로 변경(공식 도구) ② 패널을 `FieldPanel`로 ③ StreamField 7곳에 `use_json_field=True` → `makemigrations` → **복사본 DB**에 `migrate` → 스냅샷 diff ④ 4.0 → 4.1 LTS(→ 4.2)로 올리며 `rebuild_references_index` ⑤ Django 4.2로 ⑥ 작업마다 선별 테스트, 끝에 전체 |
| 예상 결과 | 같은 테스트 수 통과 · API · DB 스냅샷 동일(StreamField 저장 형식만 바뀌고 값은 같음) · `wagtail.core` 0건 |
| 완료 조건 | 전체 통과 · `check` · `makemigrations --check` · `grep -r "wagtail.core\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel"` 0 · 스냅샷 diff 없음 · 리뷰 필수 수정 없음 |
| 참조 기능 ID | 전부(기동). 특히 F-COMMON-004 · F-HOME-004 · F-BLOG-006 · F-BREAD-005 · F-LOCATION-004(본문) · F-API-001 · F-DATA-001~006 |
| 참조 문서 | 3.0 · 4.0 · 4.1 · 4.2 릴리스 노트 · https://docs.djangoproject.com/en/6.0/releases/4.2/ |

### 단계 2 — Wagtail 5.2 LTS · Django 4.2 · Python 3.10 유지

| 항목 | 내용 |
|---|---|
| 목적 | 5.0의 제거 항목을 처리하고 Python 3.12를 지원하는 첫 LTS에 선다 |
| 선행 조건 | 단계 1 완료 · 사람이 ④(아이콘 처리) 결정 |
| 해결 대상 | 높음: `wagtailfontawesome` · `Query` 이동 / 중간: fixture 라벨 · 템플릿 `self` 점검 |
| 바꿀 파일 | `requirements/base.txt` · `settings/base.py`(앱 목록) · `templates/includes/head.html`(아이콘 CSS 경로만 — 화면 모양 불변) · `search/views.py` · `base/wagtail_hooks.py`(아이콘 이름만, 필요 시) · `tests/compat.py` |
| 바꾸지 않을 것 | 템플릿 글자 · 구조 · `api.py` · 시험 파일 |
| 작업 방법 | ① 5.0 → 5.1 → 5.2 최신 패치 ② `Query` import를 새 위치로, 일일 기록은 공식 명령 `copy_daily_hits_from_wagtailsearch`(복사본 DB에서 먼저) ③ FontAwesome CSS를 정적 파일로 직접 포함하고 패키지 제거(사람이 정한 방식) ④ 매 버전 `-Wa` 경고 해소 |
| 예상 결과 | F-SEARCH-006(검색 기록) 유지 · 모든 화면 head 동일(아이콘 표시) |
| 완료 조건 | 전체 통과 · 스냅샷 동일 · `wagtailfontawesome` · `pkg_resources` 의존 0 · 리뷰 필수 수정 없음 |
| 참조 기능 ID | F-SEARCH-001~010 · F-COMMON-003 · 006 · F-MENU-*(head · 메뉴) · F-DATA-006 |
| 참조 문서 | 5.0 · 5.1 · 5.2 릴리스 노트 |

### 단계 3 — Python 3.12 · Wagtail 6.3 LTS → 7.0 LTS · Django 5.2 LTS

| 항목 | 내용 |
|---|---|
| 목적 | Python을 목표 판으로 바꾸고, modeladmin 제거 · Django 5.x 설정 변경을 처리한다 |
| 선행 조건 | 단계 2 완료 · 사람이 ⑥(새 가상환경 생성) 승인 |
| 해결 대상 | 높음: Python 3.12 · `modeladmin` → `wagtail-modeladmin` · Pillow 등 하한 / 중간: `STORAGES` · `debug_toolbar` · `USE_L10N` |
| 바꿀 파일 | `requirements/*.txt` · `runtime.txt` · `settings/base.py` · `settings/production.py` · `base/wagtail_hooks.py`(import 경로) · `urls.py`(debug toolbar 가드 — 사람 결정 ⑦) · `tests/compat.py` |
| 바꾸지 않을 것 | 템플릿 · `api.py` · 모델(마이그레이션 생성이 필요 없어야 함) · 시험 파일 |
| 작업 방법 | ① 키트 Python 3.12.16(`../.tools/python/`)으로 새 가상환경(예: `.venv312`) — 기존 `.venv`는 되돌리기용으로 남긴다 ② 같은 버전(5.2)으로 먼저 설치해 **Python만 바뀐 상태**로 전체 테스트(원인 분리) ③ 6.0 → 6.3 LTS: `wagtail-modeladmin` 도입(6.x 호환 버전은 미확인 — 실행 시 PyPI로 확인) ④ 7.0 LTS · Django 5.2 · `STORAGES` |
| 예상 결과 | 유저 화면 · API 변화 없음, 관리자 메뉴 유지 |
| 완료 조건 | 전체 통과(Python 3.12) · 스냅샷 동일 · `check` · 리뷰 필수 수정 없음 |
| 참조 기능 ID | 전부(Python · 패키지 = 공용) · F-API-* · F-COMMON-002(이미지 · Pillow) |
| 참조 문서 | 6.0 · 6.3 · 7.0 릴리스 노트 · https://docs.djangoproject.com/en/6.0/releases/5.2/ · https://docs.djangoproject.com/en/5.1/releases/5.1/ |

### 단계 4 — Wagtail 7.4 LTS → 8.1 · Django 6.0 · 최종 검증

| 항목 | 내용 |
|---|---|
| 목적 | 목표 판 도달 · 처음 정의한 문제가 풀렸는지와 전 기능 보존을 종합 검증 |
| 선행 조건 | 단계 3 완료 · 사람이 ⑧(Django 6.0 / 6.1) 결정 |
| 해결 대상 | 중간: 검색 엔진 이동(7.2) · `INDEX_PREFIX`(8.0) · 템플릿 `self`(8.1) · fixture locale(7.3) · API · sitemap(8.1) |
| 바꿀 파일 | `requirements/*.txt` · `settings/base.py` · 템플릿의 `self` → `page`(8.1에서 실제로 깨질 때만, 출력 불변) · `blog/models.py`(`@route` → `re_path`, 8.1에서 실제로 깨질 때만) · `tests/compat.py` |
| 바꾸지 않을 것 | 화면 글자 · 순서 · 주소 · API 응답 · 시험 파일 |
| 작업 방법 | ① 7.1 → 7.4 LTS(Django 5.2 유지) ② 8.0 → 8.1 최신 패치 ③ Django 6.0 ④ `update_index` 재실행(복사본 → 원본) ⑤ 전체 회귀 · 스냅샷 diff · `-Wa` 경고 0 ⑥ 사람이 `request.md` 8가지를 화면에서 확인 |
| 예상 결과 | 0절 완료 조건 전부 충족 |
| 완료 조건 | 0절 표 전부 · 리뷰 필수 수정 없음 · 사람 확인 |
| 참조 기능 ID | 전부. 특히 F-SEARCH-001~010(결과 순서) · F-API-001~010 · F-BLOG-004 · 005(`@route`) · F-API-009(sitemap) |
| 참조 문서 | 7.2 · 7.3 · 7.4 · 8.0 · 8.1 릴리스 노트 · https://docs.djangoproject.com/en/6.0/releases/6.0/ |

## 5. 사람이 정할 것 (단계 시작 전에)

| 번호 | 결정 | 기본 제안 | 필요한 단계 |
|---|---|---|---|
| ① | 🔶 버그 의심 7건(공백 검색 500 등)을 「지금 동작 그대로 지킨다」 / 「행에서 뺀다」 | 지금 동작을 지키되, 공백 검색 500은 테스트하지 않고 별도 과제로 | 0 |
| ② | 브라우저 전용 기능(☰ 단추)의 검증 방식 | 사람이 화면에서 확인(단계 끝마다) · Playwright MCP는 `notes/DOCS_MCP.md` 참고 후 결정 | 0 |
| ③ | 시험 기본 데이터: 최소(Factory) / 기준 fixture | 최소 + 순서 · 개수 기능만 기준 fixture(`notes/TEST_STANDARD.md`) | 0 |
| ④ | FontAwesome 처리: 정적 CSS 직접 포함 / 다른 패키지 | 정적 CSS 직접 포함(화면 모양 유지 · 의존 제거) | 2 |
| ⑤ | 단계별 lock 파일 보관 | `requirements/lock-stepN.txt` | 1~4 |
| ⑥ | 새 가상환경 생성 · 패키지 설치 승인 | 단계마다 묻는다 | 1~4 |
| ⑦ | `debug_toolbar`를 개발 설정에서만 켜기 | 그렇게 한다(유저 기능 무관) | 3 |
| ⑧ | Django 6.0 / 6.1 | 6.0(목표 문구 · LTS 경로와 일치) | 4 |

## 6. 기록 양식 (단계마다 복사해 채운다)

```
### 단계 N 기록 — <날짜>
- 상태: 진행 중 / 완료 / 멈춤(이유)
- 버전: wagtail __ · Django __ · Python __  (lock: requirements/lock-stepN.txt)
- 작업 전 영향 범위(map-sync 선별): 바뀔 파일 __ → 직접 기능 __ / 간접 기능 __ / 공용 여부 __
- 작업 목록:
  | 작업 | 바꾼 파일 | 변경 사유(근거 URL) | 돌린 테스트(선별 라벨) | 결과 |
- 테스트 현황(전체 회귀): 실행 __ · 통과 __ · 실패 __ · 미실행 __(이유) — 출력 요약 줄 그대로
- 기준선 대비: 테스트 수 같음? __ · 스냅샷 diff: 없음 / 있음(내용)
- Git Diff 요약: `git diff --stat <이전 단계 태그>` 출력
- 기능 보존: 영향 기능 ID별 통과 여부 · 보호 공백(테스트 없는 기능) __
- 매핑 갱신: map-sync 반영 행 __ · 누락 보고 __
- 리뷰: review-diff 필수 수정 __건 / 참고 __건 → notes/review-log.md 「단계 N」
- 잔여 위험: __
- 사람 확인: 화면 확인 __ · 커밋/태그(stepN) __
```

## 7. 단계 기록

(단계 0부터 6절 양식으로 여기에 누적한다. 리뷰 원문은 `notes/review-log.md`에 단계별로 누적한다.)
