# 테스트 구축 기준 — Fixture · Factory · Parameterized

- **목적:** 5단계 테스트를 같은 꼴로 만들고, 그 테스트가 **올리기 전(Wagtail 2.16)과 올린 뒤(8.1) 양쪽에서 그대로** 돌게 한다.
- **읽는 사람이 할 판단:** ① 아래 폴더 구조 · 이름 ② 버전 차이를 `compat.py` 한 파일에 가두는 방식 ③ 기준 데이터(fixture json)와 최소 데이터(Factory) 중 기본값.
- 상위 규칙은 `CLAUDE.md` 「테스트 설계 표준」 · 「ID 컨벤션」 · 「매핑」. 여기에는 그 규칙을 이 스택에 맞춰 구체화한 것만 적는다.

## 1. 스택과 전제

| 항목 | 결정 | 이유 |
|---|---|---|
| 러너 | Django 테스트 러너(`manage.py test`, `unittest`) | 저장소에 pytest가 없고, 새 패키지 설치는 사람의 승인 사항이다 |
| 기본 클래스 | `django.test.TestCase`(트랜잭션 롤백) | 테스트마다 DB가 되돌아가 서로 영향이 없다 |
| Factory | **직접 만든 함수형 Factory**(`tests/factories.py`) | `wagtail-factories` 최신(4.5.0)은 wagtail>=7을 요구해 2.16에서 쓸 수 없다(`notes/DOCS_MCP.md`). `factory_boy`도 미설치 |
| Parameterized | `self.subTest(**행)` + 행 목록 | 표준 라이브러리만으로 되고 두 판에서 같다 |
| 시각 | `unittest.mock.patch("bakerydemo.locations.models.datetime")`로 `now()` 고정 | 영업 상태가 `datetime.now()`를 읽는다(`locations/models.py:186`) |
| 메일 | Django 시험 환경의 메모리 메일함(`django.core.mail.outbox`) | 시험 중에는 자동으로 locmem 백엔드 |
| 미디어 | 시험마다 임시 폴더로 `MEDIA_ROOT`를 바꾼다(`override_settings`) | `bakerydemo/media/`(원본)에 파일을 쓰지 않는다 |
| 검증 수단 | `self.client`(HTTP) 응답의 상태 · 글자 · JSON, 그리고 저장된 행 수 | 외부에서 보이는 결과만(`CLAUDE.md`) |

## 2. 폴더 · 파일

```
bakerydemo/tests/                ← 프로젝트 전체 기능 테스트 한 곳 (앱 폴더 밖, 앱 코드와 분리)
├─ __init__.py
├─ compat.py       버전 차이를 가두는 유일한 파일 (wagtail.core.models ↔ wagtail.models 등)
├─ factories.py    도메인별 데이터 생성 (Site 트리 · 이미지 · 사람 · 글 · 빵 · 매장 · 문의 폼)
├─ fixtures.py     공통 기본 클래스 (SiteTestCase · BaselineDataTestCase) · 시각 고정 · 미디어 임시 폴더
├─ asserts.py      보이는 결과 검증 도우미 (글자 순서 · 링크 · JSON 키 · 메일)
├─ test_menu.py · test_home.py · test_blog.py · test_bread.py · test_location.py
├─ test_search.py · test_contact.py · test_api.py · test_common.py
└─ test_int.py     화면 · 기능을 가로지르는 연계(INT)
harness/                         ← 5~6단계에 만든다
├─ check_ids.py    ID 중복 · 형식 · 누락 · 끊어진 참조 검사
├─ select_tests.py git diff → FEATURE_MAP → 돌릴 테스트 라벨
└─ snapshot.py     원본 DB · /api/v2/pages/ 응답을 JSON으로 떠서 전후 비교 (읽기 전용, DATA · API)
```

- 테스트 파일 = DOMAIN 하나. 이름은 `test_<domain 소문자>.py`. 한 기능 = 테스트 함수 하나(+ 행 목록). 함수 이름은 `test_<기능 ID 소문자>_<짧은 설명>`(예: `test_f_blog_004_tag_filter`).
- **업그레이드 중 바꿔도 되는 시험 파일은 `compat.py` 하나뿐이다.** 다른 시험 파일 · 행 데이터는 베이스라인 커밋 뒤 고치지 않는다(바꿔야 하면 멈추고 묻는다).

## 3. Fixture — 환경 준비 · 초기화 · 정리

| 이름 | 하는 일 | 쓰는 곳 |
|---|---|---|
| `SiteTestCase` | `setUpTestData`에서 Root 아래 홈 · Site(127.0.0.1:8000, 기본) · 메뉴 목록 페이지 6개를 만든다. `MEDIA_ROOT`를 임시 폴더로 · 끝나면 지운다 | 대부분의 화면 테스트 |
| `BaselineDataTestCase` | `fixtures = [기준 데이터 json]`으로 예제 데이터(페이지 30 · 이미지 37)를 올리고 색인을 갱신한다. 이미지 파일은 fixture의 `media/`를 임시 `MEDIA_ROOT`로 복사 | 실제 순서 · 개수를 확인하는 기능(F-BLOG-001 · F-BREAD-001 · F-API-001 등) |
| `frozen_now(dt)` | 컨텍스트 관리자: 매장 모델의 `datetime.now()`를 `dt`로 고정 | F-LOCATION-003 |

- 독립성: 데이터는 `setUpTestData`(클래스 단위, 롤백으로 복원)에서 만들고, 시험 안에서 바꾼 것은 시험이 끝나면 롤백된다. 전역 상태(설정 · 시각 · 미디어)는 반드시 `override_settings` · `patch`로 범위를 가둔다.
- 재현성: 무작위 값을 쓰지 않는다. 날짜 · 시각은 고정 리터럴.
- 기본값은 **최소 데이터(`SiteTestCase`)**. 기준 데이터는 「실제 데이터의 순서 · 개수」가 기대 결과인 기능에만 쓴다(느리다).

## 4. Factory — 도메인별 데이터 생성

- 함수형: `make_<대상>(parent=None, **재정의) -> 객체`. 기본값으로 바로 쓸 수 있고, 필요한 속성만 키워드로 바꾼다.
- 의존 관계는 Factory가 알아서 만든다: `make_blog_post()`는 블로그 목록이 없으면 `make_blog_index()`를, 저자가 없으면 `make_person()`을 부른다. 이미 있으면 다시 만들지 않는다(slug로 찾기 → 없으면 생성).
- 이미지는 `make_image()` 한 장(1×1 PNG, Pillow로 메모리에서 생성)을 재사용한다.
- 페이지 생성은 `parent.add_child(instance=...)` 후 공개(`live=True`) — 2.16과 8.1 모두 같은 API. 모델 경로가 다른 import는 `compat.py`에서만 한다.

| Factory | 기본값 | 자주 바꾸는 속성 |
|---|---|---|
| `make_site_tree()` | 홈 + Site + 메뉴 목록 6 | 메뉴 노출 여부 |
| `make_person()` | 「Test Person」 | 이름 · 이미지 |
| `make_blog_post()` | 블로그 목록 아래, 날짜 2019-01-01, 저자 1, 태그 없음 | `date_published` · `tags` · `live` |
| `make_bread()` | 빵 목록 아래, 원산지 · 종류 있음 | `origin=None` · `bread_type=None` · 재료 |
| `make_location()` | 매장 목록 아래, `lat_long="64.144018, -21.950953"`, 영업시간 월~토 09–18 · 일 휴무 | `hours=[(요일, 시작, 끝, closed)…]` |
| `make_contact_form()` | 문의 폼 + 필드 5(실제 데이터와 같은 라벨 · 종류 · 선택지) · 메일 주소 3종 | 필드 목록 |

## 5. Parameterized — 행 목록

- 같은 실행 · 검증 흐름이면 함수 하나 + 행 목록 하나. 행은 모듈 위쪽 상수로 둔다.
- 행 형식(고정):

```python
# 기능: 매장 영업 상태 문구 · F-LOCATION-003
OPEN_STATUS_CASES = [
    # (테스트 ID,                  고정 시각(요일 · 시각),       기대 문구)
    ("T-LOCATION-003-FUNC-001", (2026, 12, 14, 9, 0),  "currently open"),    # 경계: 여는 시각 정각
    ("T-LOCATION-003-FUNC-002", (2026, 12, 14, 8, 59), "currently closed"),  # 직전
    ("T-LOCATION-003-FUNC-003", (2026, 12, 14, 18, 0), "currently open"),    # 경계: 닫는 시각 정각
    ("T-LOCATION-003-FUNC-004", (2026, 12, 14, 18, 1), "currently closed"),  # 직후
    ("T-LOCATION-003-FUNC-005", (2026, 12, 20, 12, 0), "currently closed"),  # 일요일 휴무
]

def test_f_location_003_open_status(self):
    for test_id, when, expected in OPEN_STATUS_CASES:
        with self.subTest(test_id=test_id):
            # Given: 월~토 09–18, 일 휴무인 매장
            # When: 시각을 고정하고 상세를 연다
            with frozen_now(datetime(*when)):
                html = self.client.get(self.location.url).content.decode()
            # Then: 그 시각의 영업 상태 문구가 보인다
            self.assertIn(expected, html)
```

- 행 하나 = 테스트 ID 하나. 행을 지우지 않는다(ID 재사용 금지). 기대 결과는 `notes/FEATURE_CHECKLIST.md`의 값이다.
- 확장 = 행 추가. 새 흐름이 필요할 때만 함수를 더한다.

## 6. 재사용 우선 · 리뷰 대상

새 테스트를 쓰기 전에 순서대로 확인한다: ① 이미 있는 행 목록에 행만 더하면 되나 ② 기존 Factory · Fixture · asserts로 되나 ③ 그래도 안 되면 공통 파일에 더한다(시험 파일 안에 도우미를 만들지 않는다).

리뷰 · 하네스가 잡을 위반:

| 위반 | 잡는 곳 |
|---|---|
| 시험 파일 안에서 페이지 · 이미지를 직접 만든다(`add_child` 등) | 리뷰(`review-diff`) — 「Factory를 쓴다」 |
| 같은 일을 하는 도우미가 둘 | 리뷰 |
| `compat.py` 밖에서 `wagtail.core` · `wagtail.models` import | 하네스(`check_ids.py`가 함께 검사 — 5단계에 구현) |
| 테스트 위 주석에 기능 ID · 테스트 ID가 없거나 형식 위반 · 중복 | 하네스 `check_ids.py` |
| 행의 테스트 ID가 `FEATURE_MAP.md`에 없음(끊어진 참조) | 하네스 `check_ids.py` |
| 내부 구현을 검증(모델 메서드 직접 호출 · 쿼리 수) | 리뷰 — 「보이는 결과만」 |
