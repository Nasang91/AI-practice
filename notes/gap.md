# 올리기 막는 것 · 깨질 위험 — 2022 판 → Wagtail 8.1 · Django 6 · Python 3.12

- **목적:** 고치기 · 설치하기 전에, 목표 판으로 가는 길을 **막는 것**과 **깨질 위험**을 한 표로 모은다. 이번에는 아무것도 고치거나 설치하지 않았다.
- **읽는 사람이 할 판단:** 「막음」 줄은 모두 반드시 풀어야 한다. 「위험」 · 「추측」 줄 중 어느 것을 먼저 시험으로 확인할지 정한다.
- **기준:** 요청 `notes/request.md` · 지킬 기능 `notes/keep.md`(① 메뉴 ② 블로그 ③ 빵 ④ 매장 ⑤ 검색 ⑥ 문의 ⑦ API ⑧ 데이터). 기능 ID는 `notes/FEATURE_CHECKLIST.md`.
- **설치된 판(실행 확인):** `kituv.py pip list -p .venv` → Python 3.10.22 · wagtail 2.16.3 · Django 4.0.10 외 37개, `pip check` 이상 없음. (macOS라 `py -3.12` 대신 키트 Python 3.12.16으로 실행)
- **판정:** **막음** = 이대로는 목표 판을 설치하거나 기동할 수 없다 · **위험** = 설치는 되지만 기능이 바뀌거나 깨질 수 있다 · **낮음** = 유저 기능 영향이 없거나 작다 · **없음** = 확인해 보니 문제없다.
- **확인:** **확인** = 이번에 직접 본 근거(PyPI 메타데이터 · 공식 문서 원문 · 코드 grep · 실행) · **추측** = 직접 확인하지 못함.

## 결과 표

| # | 구분 | 항목 | 판정 | 누가 무엇을 요구하나 (설치된 판 → 필요한 범위) | 이 코드의 위치 | 지킬 기능 영향 (keep.md · 기능 ID) | 근거 | 확인 |
|---|---|---|---|---|---|---|---|---|
| P1 | 패키지 | Python | **막음** | 3.10.22 → wagtail 8.1.1 `requires_python >=3.11`, Django 6.0.11 `>=3.12`. 지원 표: Wagtail 8.1은 3.11~3.15(3.10 제거는 8.1) | `.venv` · `runtime.txt:1`(`python-3.10.2`) | 전부 ①~⑧ — 기동 불가 | PyPI JSON · 「Upgrading Wagtail」 지원 표 · 8.1 노트 「Removed support for Python 3.10」 | 확인 |
| P2 | 패키지 | Django | **막음** | 4.0.10 → wagtail 8.1.1 `Django>=5.2`. 지원 표상 Django 4.0은 Wagtail 2.16~4.2까지만, Django 4.2는 **5.0부터**, 6.0은 7.2부터 | `requirements/base.txt:1`(`Django>=4.0,<4.1`) | 전부 ①~⑧ | PyPI JSON · 지원 표 · 5.0 노트 「Dropped support for Django 4.0」 · 6.0 노트 「Remove support for Django 4.1 and below」 | 확인 |
| P3 | 패키지 | Wagtail 경유 | **막음** | 2.16.3 → 8.1. 공식 권고: 「feature release를 하나씩」(2.16 → 3.0 → 4.0 … → 8.1). 한 번에 못 간다 | `requirements/base.txt:3`(`wagtail>=2.16,<2.17`) | 전부 ①~⑧ | 「Upgrading Wagtail」 「We recommend upgrading one feature release at a time」 | 확인 |
| P4 | 패키지 | django-modelcluster | **막음** | 5.3 → wagtail 8.1 `>=6.5,<7` | `blog/models.py:7-8`(태그 · 저자) · `locations/models.py:7`(영업시간) · `base/models.py:5-6` · `breads/models.py:5` | ② 태그 · 저자(F-BLOG-002~004) · ④ 영업시간(F-LOCATION-002) · ⑥ 문의 칸(F-CONTACT-001) | PyPI JSON(wagtail 8.1.1 requires_dist) | 확인 |
| P5 | 패키지 | django-taggit | **막음** | 2.1.0 → wagtail 8.1 `>=5.0,<7` | `blog/models.py:10,42-48,74,186` | ② 태그 필터 · 태그 목록(F-BLOG-003 · 004 · 005) | PyPI JSON | 확인 |
| P6 | 패키지 | django-treebeard | **막음** | 4.7.1 → `>=4.8,<6` | 페이지 트리 전체(Wagtail 내부) | ① 메뉴 · breadcrumb(F-MENU-001 · 006) 등 전 화면 | PyPI JSON | 확인 |
| P7 | 패키지 | djangorestframework | **막음** | 3.15.1 → `>=3.18,<4` (3.15.1 분류자는 Django 5.0까지) | `bakerydemo/api.py`(`/api/v2/`) | ⑦ API 전부(F-API-001~008) | PyPI JSON | 확인 |
| P8 | 패키지 | django-filter | **막음** | 21.1 → `>=23.3` (21.1 분류자는 Django 4.0까지) | API 거르기(Wagtail 내부) | ⑦ `?type=` · `?slug=` 거르기(F-API-002) | PyPI JSON | 확인 |
| P9 | 패키지 | Willow | **막음** | 1.4.1 → `Willow[heif]>=1.11,<2` | 모든 `{% image %}` 렌디션 | ② ③ ④ 목록 이미지 · 갤러리(F-COMMON-002) · 홈 히어로 | PyPI JSON | 확인 |
| P10 | 패키지 | draftjs-exporter · beautifulsoup4 | **막음** | 2.1.7 → `>=7.3,<8` · 4.9.3 → `>=4.13.3,<5` | 리치 텍스트(본문 문단 · 홈 promo · 문의 감사 문구) | ⑥ 감사 문구(F-CONTACT-002) · 본문(F-COMMON-004) — 화면 출력 변화 여부는 추측 | PyPI JSON | 확인(요구 범위) · 추측(출력 영향) |
| P11 | 패키지 | 새 필수 의존성 | **막음**(설치 필요) | 지금 없음 → wagtail 8.1이 새로 요구: django-permissionedforms · django-ninja · pydantic · laces · django-tasks · modelsearch · swapper · Willow[heif] | 없음(설치만) | 기동 | PyPI JSON | 확인 |
| P12 | 패키지 | Pillow | 위험 | 9.5.0 → wagtail 8.1은 `>=9.1`로 통과하지만, 9.5.0의 Python 분류자는 3.11까지라 3.12 바이너리가 없을 수 있다 | 이미지 처리 | 이미지가 나오는 화면 전부 | PyPI JSON(분류자) | 요구 범위 확인 · 3.12 설치 여부 추측 |
| P13 | 패키지 | wagtailfontawesome | **막음** | 1.1.4(최신 1.2.1, 2020년 이후 갱신 없음). 설치된 소스가 `from pkg_resources import parse_version`, `from wagtail.core import hooks`를 쓴다 → Wagtail 5.0(`wagtail.core` 제거) 이상에서 import 실패 | `settings/base.py:65` · `templates/includes/head.html:30-31` · `requirements/base.txt:4`(`<1.2`) | 전 화면 기동 · 아이콘(T1 · F2) | `.venv/.../wagtailfontawesome/wagtail_hooks.py:2,11` · PyPI JSON | 확인 |
| P14 | 패키지 | setuptools 81.0.0 | 위험 | `pkg_resources`를 쓰는 P13 때문에 남아 있다(lock 주석 「이 버전이 있어야 서버가 뜬다」). P13을 없애면 필요 없음 | `../setup/lock-2022.txt:2` | P13과 같음 | lock 주석 · P13 소스 | 확인 |
| P15 | 패키지 | django-debug-toolbar | **막음** | 3.8.1(분류자 Django 4.1까지) · 저장소 상한 `<4` → Django 6을 지원하는 최신 9.0.0은 `django>=5.2`. 앱 · 미들웨어 · 주소에 **조건 없이** 들어 있다 | `requirements/base.txt:5` · `settings/base.py:66,78` · `urls.py:5,24` | 기동(전부) — 유저 기능 자체는 무관 | PyPI JSON | 요구 범위 확인 · 3.8.1이 Django 6에서 실패하는지는 추측 |
| P16 | 패키지 | 운영 전용 고정 판 | 위험 | `elasticsearch==5.5.3` · `psycopg2<3` · `whitenoise<5.1` · `django-storages<1.9` · `boto3==1.9.189` · `dj-database-url==0.4.1` 등 | `requirements/production.txt` | 운영 배포의 검색 · 정적 · 이미지(개발 화면 무관) | 파일 내용 | 고정 판 확인 · 호환 여부 추측 |
| P17 | 패키지 | 그대로 써도 되는 것 | 없음 | sqlparse 0.6.1(Django 6 `>=0.5`) · asgiref 3.12.1(`>=3.9.1`) · telepath 0.3.1(`>=0.3.1`) · openpyxl 3.1.5(`>=3.0.10`) · requests · anyascii · django-dotenv 1.4.1(표준 라이브러리만 import) | — | — | PyPI JSON · `dotenv.py:1-4` | 확인 |
| C1 | 코드 | `wagtail.core` 경로 | **막음** | 3.0에서 `wagtail`로 이동, **5.0에서 제거** | 50줄 · 18개 파일: `urls.py:9` · `search/views.py:5` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/models.py:16-17` · `navigation_tags.py:3` · `base/blocks.py:3` · `load_initial_data.py:8` · `settings/base.py:60` · 마이그레이션 10개 | 전부 ①~⑧ — 기동 · `migrate` 실패 | 5.0 노트 「The modules wagtail.core … are removed」 · grep | 확인 |
| C2 | 코드 | 전용 패널 · `edit_handlers` | **막음** | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `wagtail.admin.edit_handlers` — **5.0에서 제거** | `blog/models.py:13,16,18,38,82-83,156` · `breads/models.py:7-9,14,127-128,174` · `locations/models.py:10,13,123,169-170` · `base/models.py:8-19,60,129-130,253-277,321-322,356-357` | 전부 — 모델 모듈 import가 실패하면 유저 화면도 뜨지 않는다 | 5.0 노트 「The field panel classes … are removed」 | 확인 |
| C3 | 코드 | `wagtail.search.models.Query` | **막음** | 5.0에서 `wagtail.contrib.search_promotions`로 이동 | `search/views.py:6,38,41` (`urls.py:12`가 이 파일을 import) | ⑤ 검색 화면 전체 · 검색 기록(F-SEARCH-006) — import 실패면 사이트 전체 기동 불가 | 5.0 노트 「Move models and forms for wagtailsearch.Query to wagtail.contrib.search_promotions」 | 확인 |
| C4 | 코드 | `wagtail.contrib.modeladmin` | **막음** | **6.0에서 제거** → 외부 패키지 `wagtail-modeladmin`(최신 2.5.0은 `Wagtail>=7.0`) | `settings/base.py:57` · `base/wagtail_hooks.py:1-2` 외 | 기동(훅은 시작할 때 읽힌다). 유저 화면 기능 자체는 무관(관리자 메뉴) | 6.0 노트 「The wagtail.contrib.modeladmin app has been removed」 · PyPI JSON | 확인 |
| C5 | 코드 | 검색 엔진 교체 | 위험 | 7.2부터 검색을 외부 라이브러리 Django Modelsearch가 처리(「자동 적용」) | `search/views.py:21-36` · 모델의 `search_fields` | ⑤ 결과 개수 · 순서 · 대소문자 · 여러 단어(F-SEARCH-001~004) — 결과가 같은지는 추측 | 7.2 노트 「Wagtail's search mechanism is now handled by the external Django Modelsearch library」 | 변경 확인 · 결과 영향 추측 |
| C6 | 코드 | 블로그 태그 주소 `@route` | 위험 | 4.0에 `path` · `re_path` 도입. `@route`가 8.1에서도 동작하는지는 못 찾음 | `blog/models.py:12,181-182` | ② 태그 필터 · 없는 태그 안내(F-BLOG-004 · 005) | 8.1 노트에 `route` 언급 없음(직접 검색) | 추측 |
| C7 | 코드 | 태그 정렬 | 위험 | `get_child_tags`가 `sorted(set(tags))`로 Tag 객체를 비교한다. 지금은 taggit 2.1의 `__lt__`로 동작. taggit 5에도 있는지는 못 봄 | `blog/models.py:213-219` · `.venv/.../taggit/models.py:28-31` | ② 태그 목록(F-BLOG-003) | 설치된 taggit 소스 | 2.1 동작 확인 · 5.x 추측 |
| C8 | 코드 | `/api/v2/` | 위험 | 8.1에서는 「변경 없이 지원」, 8.2부터 deprecation 경고. 3.0~8.1 사이 응답 `meta` 모양이 바뀌었는지는 못 봄. 8.0에서 v2에 「리치 텍스트 HTML 직렬화」 추가 | `bakerydemo/api.py:7-15` · `urls.py:24` | ⑦ 항목 이름 · 값(F-API-001~006). 이 앱은 `api_fields`가 없어 본문 필드가 응답에 없다 → 영향은 작을 것(추측) | 8.1 노트 「It remains available and supported in this release, with no changes」 · 8.0 노트 | 8.1 확인 · 중간 판 응답 모양 추측 |
| C9 | 코드 | sitemap | 위험 | 8.1 「Multilingual, faster sitemaps」: 다국어 사이트에서 항목이 더 들어갈 수 있다. 이 앱은 `WAGTAIL_I18N_ENABLED = True` | `settings/base.py:189` · `urls.py:23` | sitemap 30개(F-API-009 — keep.md에는 없음) | 8.1 노트 | 변경 확인 · 개수 변화 추측 |
| C10 | 코드 | `BASE_URL` 설정 | 낮음 | 3.0에서 `WAGTAILADMIN_BASE_URL`로 개명, **5.0부터 인식 안 함** | `settings/dev.py:8` · `settings/production.py:34` | 관리자 알림 메일 링크. 문의 메일(⑥)은 이 값을 쓰지 않는다(추측) | 3.0 노트 · 5.0 노트 「The BASE_URL setting is no longer recognized」 | 확인 |
| C11 | 코드 | `USE_L10N` · 검색 `INDEX` | 낮음 | `USE_L10N`: Wagtail 8.1이 「obsolete」로 내부 사용 제거(Django 쪽 제거 판은 추측: 5.0). `INDEX`: 7.2에서 Elasticsearch · OpenSearch 백엔드만 `INDEX_PREFIX`로 | `settings/base.py:152,182` | 없음(날짜 표기 기본값 동일 — 추측) | 8.1 노트 · 7.2 노트 | 일부 확인 |
| C12 | 코드 | 운영 설정 | 위험 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(Django 5.1 제거로 알려짐) · Elasticsearch5 백엔드 | `settings/production.py:54,92,101,110` | 운영의 정적 · 이미지 · 검색(개발 화면 무관) | Django 5.1 노트(직접 안 읽음) · 6.0 노트에 `elasticsearch5` 문자열 없음 | 추측 |
| C13 | 코드 | `DEFAULT_AUTO_FIELD` | 없음 | Django 6.0 기본값이 바뀌어도 명시해 두어 영향 없음 | `settings/base.py:91` | — | 설정 파일 | 확인 |
| T1 | 템플릿 | `{% load wagtailfontawesome %}` · `{% fontawesome_css %}` | **막음** | P13 패키지를 없애면 템플릿 태그가 사라져 **모든 화면 렌더가 실패**한다 | `templates/includes/head.html:30-31` (`base.html:4`가 모든 화면에 넣는다) | 전부 ①~⑦ 화면 | 템플릿 · P13 | 확인 |
| T2 | 템플릿 | 페이지 템플릿의 `self` 변수 | 위험 | 8.1에서도 `self`가 페이지로 들어오는지 못 찾음(문서는 `page`만 설명) | `base.html:7,12`(메뉴 `calling_page=self`) · `includes/head.html:16-23` · `blog/blog_page.html:6` · `locations/location_page.html:14` · `base/gallery_page.html:5` · `navigation_tags.py:81` | ① 메뉴 active · breadcrumb(F-MENU-002 · 006) · 화면 제목(F-COMMON-006) · ④ 매장 히어로 | 템플릿 grep · 8.1 노트에 언급 없음 | 추측 |
| T3 | 템플릿 | 문의 양식 렌더 | 위험 | Django 4.1~6.0의 폼 렌더 변화(기본 템플릿 · `label_tag`)로 칸 표시가 달라질 수 있다 | `templates/base/form_page.html:37-50` | ⑥ 양식 다섯 칸 · 필수 표시(F-CONTACT-001 · 003) | Django 노트 직접 안 읽음 | 추측 |
| T4 | 템플릿 | Wagtail 템플릿 태그 · userbar | 낮음 | `wagtailcore_tags`(`pageurl` · `richtext`) · `wagtailimages_tags`(`image`) · `wagtailuserbar` — 이름 유지로 보이나 버전마다 확인 필요 | 거의 모든 템플릿 | 전 화면 | 이번에 노트로 확인 안 함 | 추측 |
| F1 | 프런트 | Font Awesome 아이콘 | **막음**(P13 제거 시 아이콘 소실) | 아이콘 CSS(`wagtailfontawesome/css/fontawesome.css`)가 P13 패키지 안에 있다. 패키지를 없애면 대체 CSS를 정적 파일로 넣어야 아이콘이 남는다 | `includes/footer.html:9-29`(`fa-github` 등) · `tags/breadcrumbs.html:11`(`fa-home`) | ① breadcrumb 홈 아이콘(F-MENU-006) · 푸터 링크 아이콘(F-COMMON-003) | `.venv/.../wagtailfontawesome/templatetags/*.py` | 확인 |
| F2 | 프런트 | jQuery 1.12 · Bootstrap 3 · ☰ 단추 | 없음 | 저장소 안의 정적 파일이라 서버 판 올리기와 무관(교체 대상 아님) | `static/js/jquery-1.12.4.min.js` · `bootstrap.min.js` · `base.html:42-43` · `header.html:8` | ① ☰ 단추(F-MENU-003) — 정적 파일 경로(`STATIC_URL`)가 그대로면 유지 | 파일 · 템플릿 | 확인 |
| F3 | 프런트 | Google 지도 · 외부 스크립트 | 없음 | 외부 스크립트와 설정의 키. 판 올리기와 무관 | `location_page.html:88-109` · `settings/base.py:176` | ④ 지도(F-LOCATION-004) | 템플릿 | 확인 |
| D1 | 데이터 | StreamField 저장 형식 변환 | **막음**(마이그레이션 필수) | 3.0: `use_json_field=True` 추가, **5.0: 필수**. 추가하면 본문 7곳이 TextField → JSONField로 **DB 데이터가 변환**된다 | `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · `base/models.py:124,174,306,350` | ⑧ 페이지 본문 데이터 · ②③④ 상세 본문 · 홈 · About · 문의 본문(F-DATA-001 · F-COMMON-004) | 3.0 노트 · 5.0 노트 「StreamField definitions must include use_json_field=True」 | 확인 |
| D2 | 데이터 | 마이그레이션 파일의 옛 경로 | **막음** | 앱 마이그레이션 10개가 `wagtail.core.fields` · `blocks`를 import → 5.0부터 `migrate` 자체가 실패 | `base` 0001 · 0002, `blog` 0001 · 0003, `breads` 0001 · 0003, `locations` 0001 · 0003 | ⑧ 데이터 전부 | grep · 5.0 노트 | 확인 |
| D3 | 데이터 | 검색 기록 이동 | 위험 | 5.0에서 `Query` 모델이 `search_promotions`로 이동 → 기존 기록 · 일일 조회 수를 옮기는 절차 필요(명령 이름은 추측: `copy_daily_hits_from_wagtailsearch`) | DB `wagtailsearch_query` · `querydailyhits` · `search/views.py:38-41` | ⑤ 검색 기록(F-SEARCH-006) | 5.0 노트(이동 확인) | 이동 확인 · 절차 추측 |
| D4 | 데이터 | 페이지 리비전 · 문의 제출 · 로그 테이블 변경 | 위험 | 3.0~4.0의 JSONField 전환 · 리비전 모델 일반화로 기존 행이 변환된다 | DB(`bakerydemodb`) · 문의 제출 1건 | ⑥ 문의 제출 기록(F-CONTACT-004 · F-DATA-006) · ⑧ | 조사 요약(원문 재확인 안 함) | 추측 |
| D5 | 데이터 | 검색 색인 | 위험 | 7.2 검색 엔진 교체 후 색인을 다시 만들어야 할 수 있다(`update_index`) | DB 검색 색인 | ⑤ 검색 결과(F-SEARCH-001 · 009) | 7.2 노트(엔진 교체 확인) | 재색인 필요 여부 추측 |
| D6 | 데이터 | 예제 데이터 fixture | 위험 | `bakerydemo.json`에 locale이 없고 `wagtailsearch.query` 라벨 · 문자열 StreamField를 쓴다. 7.3에 「fixture 로드 중 locale을 풀려고 하지 않는다」 변경이 있다 → 새 판에서 `load_initial_data`(시험의 기준 데이터)가 실패할 수 있다 | `base/fixtures/bakerydemo.json` · `load_initial_data.py:41` | 기존 DB 데이터는 무관. 시험 기준 데이터와 새 설치(⑧) | 7.3 노트 · fixture 내용 | 변경 확인 · 실패 여부 추측 |
| D7 | 데이터 | 원본 DB 하나뿐 | 위험 | 마이그레이션은 되돌리기 어렵다. 백업 · 복사본 시험 없이 원본에 `migrate`하면 ⑧이 위험하다 | `bakerydemodb`(SQLite, git 무시 대상) | ⑧ 페이지 30 · 이미지 37 · 문의 기록(F-DATA-001~006) | 파일 상태 · `.gitignore` | 확인 |

## 지킬 기능별 위험 요약 (keep.md 번호)

- **① 메뉴:** 막음 C1 · C2 · P6 · T1(기동). 위험 T2(`self` → 메뉴 active · breadcrumb) · F1(breadcrumb 홈 아이콘). ☰ 단추는 정적 파일이라 영향 없음(F2).
- **② 블로그:** 막음 P4 · P5. 위험 C6(`@route` 태그 주소) · C7(태그 정렬) · D1(본문).
- **③ 빵:** 막음 C1 · C2 · P9(이미지). 위험 D1(본문). 원산지 · 종류는 일반 외래키라 별도 위험 없음(추측).
- **④ 매장:** 막음 P4(영업시간 ParentalKey). 위험 T2(히어로 `self.image`) · D1. 영업 상태 계산은 표준 `datetime`이라 영향 없음(추측).
- **⑤ 검색:** 막음 C3. 위험 C5(결과가 같은지) · D3(검색 기록) · D5(재색인).
- **⑥ 문의:** 위험 T3(양식 렌더) · D4(제출 기록 변환) · P10(감사 문구 리치 텍스트).
- **⑦ API:** 막음 P7 · P8. 위험 C8(중간 판의 응답 모양). 8.1에서는 v2가 「변경 없음」으로 확인됐다.
- **⑧ 데이터:** 막음 D1 · D2. 위험 D3 · D4 · D6 · D7.

## 참고 — 이번 확인으로 드러난 로드맵 오류

`notes/ROADMAP.md` 단계 1은 「Wagtail 4.x와 Django 4.2」를 함께 쓰고 있었다. 지원 표로는 **Wagtail 4.x가 지원하는 최고 판이 Django 4.1이고, Django 4.2는 Wagtail 5.0부터**다. 또 Python 3.10 지원은 8.0이 아니라 **8.1에서** 끊긴다. 로드맵의 해당 줄은 이 표의 P2 · P1에 맞춰 고쳐야 한다(사람의 확인 후).
