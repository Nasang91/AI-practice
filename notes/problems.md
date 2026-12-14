# 문제 기록 (초안) — 2022 판 → Wagtail 8.1 · Django 6 · Python 3.12

- **목적:** `notes/gap.md`의 차이 분석을 「풀어야 할 문제」 단위로 묶는다. **초안이다. 무엇을 올릴지는 사람이 고른다.**
- **올린 기준:** gap.md에서 ① 올리기를 **막는** 줄, ② `notes/keep.md`의 기능(① 메뉴 ② 블로그 ③ 빵 ④ 매장 ⑤ 검색 ⑥ 문의 ⑦ API ⑧ 데이터)을 **깨뜨릴 수 있는** 줄만. 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께.
- **표기:** 근거의 `P1` · `C3` 등은 gap.md의 줄 번호다. 「추측」은 gap.md에서 직접 확인하지 못한 것이다.
- **확인 명령(macOS):** 가상환경 Python은 `.venv/bin/python`(Windows는 `.\.venv\Scripts\python.exe`), 설치 목록은 `../.tools/python/cpython-3.12.16-macos-aarch64-none/bin/python3 ../setup/kituv.py pip list -p .venv`(Windows는 `py -3.12 ..\setup\kituv.py pip list -p .venv`). 아래에서는 `<pip list>`로 줄여 쓴다.
- 코드는 고치지 않았다. 이 파일만 썼다.

## 한눈에 보기

| 번호 | 문제 | 종류 | 깨질 수 있는 지킬 기능 | 함께 풀어야 하는 문제 |
|---|---|---|---|---|
| PB-01 | Python 3.10에 묶여 있다 | 막음 | 전부 | PB-02 · PB-03 |
| PB-02 | Django 4.0 · Wagtail 2.16에서 한 번에 못 간다 | 막음 | 전부 | PB-01 · PB-03 · 그리고 모든 문제(경유 순서) |
| PB-03 | 의존 패키지가 목표 판의 하한에 못 미친다 | 막음 | ② ④ ⑥ ⑦ · 이미지 화면 | PB-02 · PB-11 · PB-12 |
| PB-04 | 옛 경로 `wagtail.core`를 앱 코드와 마이그레이션이 쓴다 | 막음 | 전부 · ⑧ | PB-05 · PB-06 · PB-07 |
| PB-05 | 5.0에서 지워진 전용 패널을 쓴다 | 막음 | 전부(기동) | PB-04 · PB-06 |
| PB-06 | StreamField 저장 형식을 바꾸면 DB 본문이 변환된다 | 막음 | ②③④ 본문 · ⑧ | PB-04 · PB-05 · PB-16 |
| PB-07 | 아이콘 패키지 `wagtailfontawesome`이 새 Wagtail에서 깨진다 | 막음 | 전 화면 · ① breadcrumb 아이콘 | PB-04 |
| PB-08 | 검색 기록 모델 `Query`가 옮겨졌다 | 막음 | ⑤ 검색 전체 · 검색 기록 | PB-10 · PB-16 |
| PB-09 | 관리자 앱 `modeladmin`이 6.0에서 지워졌다 | 막음 | 기동(유저 기능 자체는 무관) | PB-02 |
| PB-10 | 7.2부터 검색 엔진이 바뀌어 결과가 달라질 수 있다 | 위험 | ⑤ 검색 결과 | PB-08 · PB-16 |
| PB-11 | 블로그 태그 주소 · 태그 정렬이 새 판에서 달라질 수 있다 | 위험 | ② 태그 | PB-03(taggit) |
| PB-12 | `/api/v2/pages/` 응답 모양이 중간 판에서 바뀔 수 있다 | 위험 | ⑦ API | PB-03(DRF · django-filter) |
| PB-13 | 페이지 템플릿이 `self` 변수에 기대고 있다 | 위험 | ① 메뉴 active · breadcrumb · ④ 매장 히어로 | — |
| PB-14 | 개발 도구 `debug_toolbar`가 조건 없이 켜져 있고 상한이 걸려 있다 | 막음 | 기동(유저 기능 자체는 무관) | PB-02 |
| PB-15 | 문의 양식 렌더와 제출 기록이 바뀔 수 있다 | 위험 | ⑥ 문의 | PB-03(리치 텍스트 패키지) · PB-16 |
| PB-16 | 원본 DB가 하나뿐인데 여러 번 변환된다 | 위험 | ⑧ 데이터 · ⑤ 검색 기록 · ⑥ 제출 기록 | PB-06 · PB-08 · PB-10 · PB-15 |

---

### PB-01 Python 3.10에 묶여 있다 — 막음

- **근거:** gap.md P1 · P12. Wagtail 8.1.1은 `requires_python >=3.11`, Django 6.0.11은 `>=3.12`이다(PyPI). 지원 표상 Python 3.10은 Wagtail 8.1에서 끊긴다(8.1 노트 「Removed support for Python 3.10」). `runtime.txt:1`은 `python-3.10.2`. Pillow 9.5.0은 분류자가 3.11까지라 3.12에서 설치되는지는 추측이다.
- **지킬 기능:** 전부 ①~⑧(설치 · 기동).
- **완료 상태:** 앱이 Python 3.12.x 가상환경에서 돈다. 이미지가 나오는 화면(빵 목록 · 갤러리 · 홈)이 그대로 나온다.
- **직접 확인:** `.venv/bin/python --version` → 3.12.x · `<pip list>`의 pillow가 3.12용 판 · 서버를 띄워 `/breads/` · `/gallery/`의 이미지가 보이는지.
- **얽힘:** PB-02(Django 6은 3.12 이상, Wagtail 2.16은 3.10까지라 Python만 먼저 올릴 수 없다) · PB-03(Pillow).

### PB-02 Django 4.0 · Wagtail 2.16에서 한 번에 못 간다 — 막음

- **근거:** gap.md P2 · P3. 「Upgrading Wagtail」 지원 표: Django 4.0은 Wagtail 2.16~4.2까지, Django 4.2는 5.0부터, Django 6.0은 7.2부터. 공식 권고 「feature release를 하나씩」. `requirements/base.txt:1,3`이 `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17`로 막아 두었다.
- **지킬 기능:** 전부 ①~⑧.
- **완료 상태:** `<pip list>`에 wagtail 8.1.x · Django 6.0.x. 경유한 판마다 지킬 기능이 그대로였다는 기록이 남아 있다.
- **직접 확인:** `<pip list>` · `.venv/bin/python manage.py check` 오류 0 · 서버를 띄워 `notes/keep.md` 8가지를 화면에서 차례로.
- **얽힘:** 다른 모든 문제의 순서를 이 문제가 정한다. 예를 들어 PB-04 · PB-05 · PB-06은 5.0 전에, PB-09는 6.0 전에 풀어야 한다. PB-01과도 함께 간다.

### PB-03 의존 패키지가 목표 판의 하한에 못 미친다 — 막음

- **근거:** gap.md P4~P11(wagtail 8.1.1 requires_dist, PyPI).

  | 패키지 | 설치된 판 → 필요한 범위 | 깨질 수 있는 지킬 기능 |
  |---|---|---|
  | django-modelcluster | 5.3 → `>=6.5,<7` | ② 저자 · 태그 · ④ 영업시간 · ⑥ 문의 칸 |
  | django-taggit | 2.1.0 → `>=5.0,<7` | ② 태그 |
  | django-treebeard | 4.7.1 → `>=4.8,<6` | ① 메뉴 · breadcrumb(페이지 트리) |
  | djangorestframework | 3.15.1 → `>=3.18,<4` | ⑦ API |
  | django-filter | 21.1 → `>=23.3` | ⑦ API 거르기 |
  | Willow | 1.4.1 → `Willow[heif]>=1.11,<2` | 이미지 화면 |
  | draftjs-exporter · beautifulsoup4 | 2.1.7 → `>=7.3,<8` · 4.9.3 → `>=4.13.3,<5` | ⑥ 감사 문구 · 본문 리치 텍스트(출력 영향은 추측) |
  | 새 의존성 | 없음 → django-permissionedforms · django-ninja · pydantic · laces · django-tasks · modelsearch · swapper | 기동 |

- **완료 상태:** `<pip list>`의 모든 판이 wagtail 8.1.1 · Django 6.0의 요구 범위 안에 있다. `pip check` 이상 없음.
- **직접 확인:** `<pip list>` · `../.tools/python/cpython-3.12.16-macos-aarch64-none/bin/python3 ../setup/kituv.py pip check -p .venv` → 「All installed packages are compatible」.
- **얽힘:** PB-02(판마다 하한이 달라 경유 단계마다 함께 올린다) · PB-11(taggit) · PB-12(DRF · django-filter).

### PB-04 옛 경로 `wagtail.core`를 앱 코드와 마이그레이션이 쓴다 — 막음

- **근거:** gap.md C1 · D2. 5.0 노트 「The modules wagtail.core … are removed」. 50줄 · 18개 파일이다. `urls.py:9` · `search/views.py:5` · 각 앱 `models.py` · `navigation_tags.py:3` · `base/blocks.py:3` · `load_initial_data.py:8` · `settings/base.py:60`, 그리고 앱 마이그레이션 10개(`base` 0001 · 0002, `blog` · `breads` · `locations` 각 0001 · 0003).
- **지킬 기능:** 전부 ①~⑦(기동) · ⑧(`migrate`가 실패하면 데이터 단계로 못 간다).
- **완료 상태:** 앱 코드 · 마이그레이션 · 설정에 `wagtail.core`가 없다. 마이그레이션이 새 판에서 끝까지 적용된다.
- **직접 확인:** `grep -rn "wagtail\.core" bakerydemo --include=*.py` → 0줄 · `.venv/bin/python manage.py check` · DB 복사본에 `migrate` 후 `showmigrations`에 빠진 것이 없는지.
- **얽힘:** PB-05 · PB-06과 같은 파일(각 앱 `models.py`)을 고친다. 셋 다 5.0 전에 끝내야 한다. PB-07도 `wagtail.core` 때문에 깨진다.

### PB-05 5.0에서 지워진 전용 패널을 쓴다 — 막음

- **근거:** gap.md C2. 5.0 노트 「The field panel classes StreamFieldPanel, … ImageChooserPanel, … SnippetChooserPanel are removed」. `wagtail.admin.edit_handlers`도 제거됐다. 위치는 `blog/models.py:13,16,18,38,82-83,156` · `breads/models.py:7-9,14,127-128,174` · `locations/models.py:10,13,123,169-170` · `base/models.py:8-19` 외.
- **지킬 기능:** 패널은 관리자 편집 화면용이다. 다만 모델 모듈의 import가 실패하면 유저 화면 전부(①~⑦)가 뜨지 않는다.
- **완료 상태:** 지워진 패널 · 모듈을 쓰지 않는다. 관리자 편집 화면의 입력 칸이 전과 같다.
- **직접 확인:** `grep -rn "StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel\|edit_handlers" bakerydemo --include=*.py` → 0줄 · `/admin/`에서 블로그 글 · 빵 · 매장 편집 화면을 열어 칸이 그대로인지.
- **얽힘:** PB-04(같은 파일, 같은 시점) · PB-06.

### PB-06 StreamField 저장 형식을 바꾸면 DB 본문이 변환된다 — 막음

- **근거:** gap.md D1. 3.0 노트에서 `use_json_field=True`가 추가됐고, 5.0 노트 「StreamField definitions must include use_json_field=True」로 필수가 됐다. 본문 7곳(`blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · `base/models.py:124,174,306,350`)이 TextField에서 JSONField로 바뀌어 **저장된 데이터가 변환**된다.
- **지킬 기능:** ②③④ 상세 본문 · 홈 본문 · About · 문의 화면 본문 · ⑧ 페이지 데이터.
- **완료 상태:** 7곳 모두 JSON 형식으로 저장되고, 변환 전후에 모든 페이지의 본문 화면 출력이 같다.
- **직접 확인:** 변환 전후 `/blog/wild-yeast/` · `/breads/anpan/` · `/locations/reykjavik/` · `/about/` · `/` 화면을 나란히 비교 · `.venv/bin/python manage.py makemigrations --check --dry-run` → 변경 없음.
- **얽힘:** PB-04(마이그레이션 파일) · PB-05(같은 모델 파일) · PB-16(DB 변환이므로 백업 · 복사본 시험이 먼저).

### PB-07 아이콘 패키지 `wagtailfontawesome`이 새 Wagtail에서 깨진다 — 막음

- **근거:** gap.md P13 · P14 · T1 · F1. 설치된 소스(`wagtailfontawesome/wagtail_hooks.py:2,11`)가 `pkg_resources`와 `wagtail.core`를 import한다. 최신 1.2.1도 2020년 이후 갱신이 없다. 이 패키지는 다음 세 곳에 걸려 있다.
  - 템플릿 태그 `{% fontawesome_css %}`가 모든 화면에 들어간다(`includes/head.html:30-31`).
  - 아이콘 CSS가 패키지 안에 있다.
  - setuptools 81.0.0이 이 패키지 때문에 남아 있다(lock 주석).
- **지킬 기능:**
  - 패키지만 빼면 → 모든 화면 렌더가 실패한다(①~⑦).
  - 태그만 지우면 → breadcrumb 홈 아이콘(① F-MENU-006)과 푸터 아이콘이 사라진다.
- **완료 상태:** 패키지 · `pkg_resources` 없이 모든 화면이 뜨고, breadcrumb 홈 아이콘 · 푸터 아이콘이 전과 같이 보인다.
- **직접 확인:** `<pip list>`에 wagtailfontawesome · setuptools가 없다 · 서버를 띄워 `/breads/anpan/`의 breadcrumb 집 모양 아이콘과 화면 아래 GitHub · Twitter · 링크 아이콘이 보이는지.
- **얽힘:** PB-04(같은 원인 `wagtail.core`, 5.0에서 함께 터진다).

### PB-08 검색 기록 모델 `Query`가 옮겨졌다 — 막음

- **근거:** gap.md C3 · D3. 5.0 노트 「Move models and forms for wagtailsearch.Query to wagtail.contrib.search_promotions」. `search/views.py:6,38,41`이 옛 위치를 import하는데, `urls.py:12`가 이 파일을 import하므로 실패하면 사이트 전체가 뜨지 않는다. 기존 기록을 옮기는 절차(명령 이름)는 추측이다.
- **지킬 기능:** ⑤ 검색 화면 전체 · 검색 기록(F-SEARCH-006) · 기동 실패 시 전부.
- **완료 상태:** `/search/?q=bread`가 결과를 보여 주고, 검색할 때마다 기록이 쌓이며, 옮기기 전의 기록 수가 그대로다.
- **직접 확인:** `/search/?q=bread`를 두 번 연 뒤 관리자 「Promoted search results」 쪽에서 `bread`의 조회 수가 2 늘었는지 · 옮기기 전후 검색어 수 비교.
- **얽힘:** PB-10(같은 검색 화면) · PB-16(기록 데이터 이동).

### PB-09 관리자 앱 `modeladmin`이 6.0에서 지워졌다 — 막음

- **근거:** gap.md C4. 6.0 노트 「The wagtail.contrib.modeladmin app has been removed」. 대체 패키지 `wagtail-modeladmin` 최신 2.5.0은 `Wagtail>=7.0`이다. 6.x에 맞는 판은 추측이다. 위치는 `settings/base.py:57` · `base/wagtail_hooks.py`.
- **지킬 기능:** 유저 화면 기능은 아니다. 다만 훅은 시작할 때 읽히므로 실패하면 전부 기동이 안 된다. 푸터 문구 · 저자(People)를 편집하는 관리자 메뉴가 여기에 있다.
- **완료 상태:** 사이트가 뜨고, 관리자 메뉴 「Bread Categories」 · 「Bakery Misc」에서 재료 · 종류 · 원산지 · People · 푸터 문구를 그대로 열 수 있다.
- **직접 확인:** `.venv/bin/python manage.py check` · `/admin/`에서 두 메뉴를 열어 목록이 보이는지.
- **얽힘:** PB-02(6.0을 지나기 전에 대체를 정해야 한다).

### PB-10 7.2부터 검색 엔진이 바뀌어 결과가 달라질 수 있다 — 위험

- **근거:** gap.md C5 · D5. 7.2 노트 「Wagtail's search mechanism is now handled by the external Django Modelsearch library」(자동 적용). 결과가 같은지와 재색인이 필요한지는 추측이다.
- **지킬 기능:** ⑤ 「검색하면 맞는 글 · 빵 · 매장이 나온다」.
- **완료 상태:** 지금 판과 같은 검색어에 같은 결과가 나온다. 2022 판의 실행값은 다음과 같다.
  - `anpan` → 빵 Anpan 1건
  - `yeast` → 글 1건
  - `reykjavik` → 매장 1건
  - `bread` → 6건
  - `BREAD` · `"bread"` → `bread`와 같다
  - `Höfn` → 매장 1건
  - `zzzz` → 「No results found」
  - 빈 검색어 → 「You didn’t search for anything!」
- **직접 확인:** 위 검색어를 `/search/?q=…`로 열어 개수와 제목을 위 값과 비교한다(값의 출처: `notes/FEATURE_CHECKLIST.md` F-SEARCH-001~003).
- **얽힘:** PB-08(같은 화면) · PB-16(색인은 DB에서 만든다).

### PB-11 블로그 태그 주소 · 태그 정렬이 새 판에서 달라질 수 있다 — 위험

- **근거:** gap.md C6 · C7.
  - 태그 주소: `blog/models.py:181-182`가 `@route`를 쓰는데, 8.1 노트와 문서에 `route` 언급이 없다(추측).
  - 태그 정렬: `blog/models.py:218`의 `sorted(set(tags))`가 Tag 객체 비교(taggit 2.1의 `__lt__`)에 기대고 있다. taggit 5에도 이 비교가 있는지는 추측이다.
- **지킬 기능:** ② 「태그를 누르면 그 태그의 글만 남는다」 · 태그 목록 · 없는 태그 안내.
- **완료 상태:**
  - `/blog/` 위의 태그 8개가 같은 순서로 나온다(baking · dessert · fermentation · fire · grain · sandwich · soda · yeast).
  - `/blog/tags/yeast/` → Bread and Circuses · The Joy of (Baking) Soda · Tracking Wild Yeast 3편.
  - `/blog/tags/nope/` → `/blog/`로 돌아가며 안내 문구가 나온다.
- **직접 확인:** 위 세 주소를 열어 비교.
- **얽힘:** PB-03(taggit 5로 올려야 생기는 위험이다).

### PB-12 `/api/v2/pages/` 응답 모양이 중간 판에서 바뀔 수 있다 — 위험

- **근거:** gap.md C8. 8.1 노트에는 v2가 「변경 없이 지원」된다고 적혀 있다. 다만 3.0~8.0 사이에 응답 `meta`가 바뀌었는지는 못 봤고(추측), 8.0에서 v2에 리치 텍스트 HTML 직렬화가 추가됐다. 이 앱은 `api_fields`가 없어 본문이 응답에 없다. 그래서 영향은 작을 것(추측).
- **지킬 기능:** ⑦ 「`/api/v2/pages/` 응답의 항목 이름과 값이 그대로다」.
- **완료 상태:** 올리기 전에 저장한 응답과 올린 뒤의 응답이 같다. 2022 판 기준은 다음과 같다.
  - `total_count` 30
  - 항목 키 `id` · `meta` · `title`
  - `meta` 키 6개: `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`
  - `?limit=21` 이상 → 400
- **직접 확인:** 올리기 전 `curl -s "http://127.0.0.1:8040/api/v2/pages/?limit=20" > before1.json`, `curl -s "http://127.0.0.1:8040/api/v2/pages/?limit=20&offset=20" > before2.json`. 올린 뒤 같은 명령으로 `after*.json`을 저장하고 `diff before1.json after1.json`.
- **얽힘:** PB-03(DRF · django-filter를 함께 올린다).

### PB-13 페이지 템플릿이 `self` 변수에 기대고 있다 — 위험

- **근거:** gap.md T2. 새 판에서도 `self`가 페이지로 들어오는지 못 찾았다(추측). 위치는 다음과 같다.
  - `base.html:7,12` — 메뉴에 `calling_page=self`를 넘긴다
  - `includes/head.html:16-23` — 제목
  - `blog/blog_page.html:6` · `locations/location_page.html:14` · `base/gallery_page.html:5` — 히어로 이미지
  - `navigation_tags.py:81` — breadcrumb
- **지킬 기능:**
  - ① 지금 섹션의 메뉴 표시 · breadcrumb
  - ④ 매장 화면 위쪽 그림
  - 화면 제목
- **완료 상태:**
  - `/blog/wild-yeast/`에서 메뉴의 Blog가 강조된다.
  - breadcrumb이 「홈 > Blog > Tracking Wild Yeast」로 나온다.
  - 브라우저 탭 제목이 「Wagtail demo bakery Tracking Wild Yeast」다.
  - `/locations/reykjavik/` 위쪽 그림이 보인다.
- **직접 확인:** 위 두 화면을 열어 메뉴 강조 · breadcrumb · 탭 제목 · 그림을 비교.
- **얽힘:** 없음(템플릿만의 문제). 단, 깨진다면 8.1 단계에서 드러난다.

### PB-14 개발 도구 `debug_toolbar`가 조건 없이 켜져 있고 상한이 걸려 있다 — 막음

- **근거:** gap.md P15.
  - `requirements/base.txt:5`가 `<4`로 묶어 두었다. Django 6을 지원하는 판(9.0.0)은 `django>=5.2`다(PyPI).
  - 설치된 3.8.1의 분류자는 Django 4.1까지다. Django 6에서 실제로 실패하는지는 추측이다.
  - 앱 목록 · 미들웨어 · 주소에 조건 없이 들어 있다: `settings/base.py:66,78` · `urls.py:5,24`.
- **지킬 기능:** 유저 기능은 아니다. 다만 import에 실패하면 전부 기동이 안 된다.
- **완료 상태:** 목표 판에서 사이트가 뜬다. 유저 화면에 개발 도구가 끼어들지 않는다.
- **직접 확인:** `.venv/bin/python manage.py check` · 서버를 띄워 `/`가 200.
- **얽힘:** PB-02(Django 판을 올릴 때마다 함께).

### PB-15 문의 양식 렌더와 제출 기록이 바뀔 수 있다 — 위험

- **근거:** gap.md T3 · D4 · P10. 셋 다 추측이다.
  - 양식 렌더(`templates/base/form_page.html:37-50`)가 Django 4.1~6.0의 폼 렌더 변화를 받을 수 있다.
  - 제출 기록 테이블은 3.0~4.0에서 JSONField로 전환된다.
  - 감사 문구는 리치 텍스트다.
- **지킬 기능:** ⑥ 「문의를 보내면 감사 화면이 뜬다」 · 제출 기록 · 메일.
- **완료 상태:**
  - `/contact-us/`에 Subject · Your Name · Your Email · Purpose(Comment/Question/Feedback) · Body 다섯 칸과 필수 표시가 있다.
  - 올바르게 보내면 「Thanks! We've received your message and will get back to you shortly.」가 뜬다.
  - 관리자 「Forms」에서 기존 제출 1건 + 새 제출이 보이고, 서버 창에 메일(받는 us@example.com)이 찍힌다.
  - 빈 칸으로 보내면 감사 화면이 뜨지 않는다.
- **직접 확인:** 서버를 띄워 위 순서로 직접 보내 본다(개발 설정은 메일을 서버 창에 출력한다 — `settings/dev.py:5`). 원본 DB에 기록이 남으니 복사본 DB로 할지 먼저 정한다.
- **얽힘:** PB-03(리치 텍스트 패키지) · PB-16(제출 기록 변환).

### PB-16 원본 DB가 하나뿐인데 여러 번 변환된다 — 위험

- **근거:** gap.md D7 · D1 · D3 · D4 · D5. `bakerydemodb`(SQLite)는 git이 무시하는 파일이라 되돌릴 사본이 없다. 경유하는 판마다 마이그레이션이 데이터를 바꾼다(본문 형식 · 리비전 · 제출 기록 · 검색 기록 · 색인).
- **지킬 기능:** ⑧ 「DB의 페이지와 이미지가 그대로다」 · ⑤ 검색 기록 · ⑥ 제출 기록.
- **완료 상태:** 변환할 때마다 백업이 있고, 복사본에서 먼저 시험했다. 최종 DB의 페이지 30개 · 이미지 37개 · 제출 기록 · 태그 13개 · 영업시간이 올리기 전과 같다.
- **직접 확인:** 올리기 전 `cp bakerydemodb bakerydemodb.bak-before`. 올린 뒤 관리자 「Pages」 · 「Images」의 개수, `/api/v2/pages/`의 `total_count` 30, `/api/v2/images/`의 `total_count` 37을 확인한다.
- **얽힘:** PB-06 · PB-08 · PB-10 · PB-15(모두 DB를 바꾼다 — 이 문제가 그 앞에 있어야 한다).

---

## 올리지 않은 줄

| gap.md | 항목 | 올리지 않은 이유 |
|---|---|---|
| P16 | 운영 전용 고정 판(`requirements/production.txt`) | 운영 배포에만 쓰여 개발 화면 · 체크리스트 기능과 무관하다 |
| P17 | 그대로 써도 되는 패키지(sqlparse · asgiref 등) | 확인 결과 이미 요구 범위 안이다(문제 없음) |
| C9 | sitemap 항목 변화(8.1) | keep.md 체크리스트에 sitemap이 없다(FEATURE_CHECKLIST F-API-009에만 있음) |
| C10 | `BASE_URL` 개명 | 관리자 알림 메일 링크만 바뀌고 문의 메일 · 화면에는 영향이 없다(추측) |
| C11 | `USE_L10N` · 검색 `INDEX` 설정 | 설정이 무시될 뿐 막지 않는다. `INDEX` 변경은 Elasticsearch · OpenSearch에만 해당하고 이 앱은 DB 검색이다 |
| C12 | 운영 설정(저장소 · Elasticsearch5) | 운영 배포 전용이고 근거가 추측이다 |
| C13 | `DEFAULT_AUTO_FIELD` | 명시해 두어 Django 6에서도 바뀌지 않는다(문제 없음) |
| T4 | Wagtail 템플릿 태그 · userbar 이름 | 막는다는 근거가 없다(추측). userbar는 편집자에게만 보인다. 각 문제의 화면 확인에서 함께 드러난다 |
| F2 | jQuery 1.12 · Bootstrap 3 · ☰ 단추 | 저장소 안의 정적 파일이라 판 올리기와 무관하다 |
| F3 | Google 지도 | 외부 스크립트라 판 올리기와 무관하다 |
| D6 | 예제 데이터 fixture의 locale · 옛 라벨 | 기존 DB와 화면에는 영향이 없고, 새 설치 · 시험 데이터에만 해당한다(실패 여부도 추측). 테스트를 만들 때 다룬다 |
