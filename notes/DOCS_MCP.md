# 단계별 참고 공식 문서 & MCP (조사 결과)

조사일 2026-12-14. 모든 URL은 실제로 열어 200 응답/내용을 확인했다. 적용 여부는 사람이 판단한다.

**요약 2줄**
- 목표(Wagtail 8.1·Django 6·Python 3.12)는 실존하며 서로 호환된다. 다만 Wagtail 2.16→8.1은 한 번에 못 가고 feature release를 하나씩 거쳐야 한다(공식 권고).
- MCP는 "라이브러리 최신 문서 조회 + 브라우저 화면 검증 + git diff 조회"만 효용이 있다. 나머지는 Bash/gh로 충분하다.

## 목표 버전 확인 결과 (PyPI·공식 릴리스 노트)
| 항목 | 확인 값 | 근거 |
|---|---|---|
| Wagtail 8.1 | 존재. 최신 **8.1.1** (8.1 릴리스 2026-11-02) | https://pypi.org/project/wagtail/ , https://docs.wagtail.org/en/stable/releases/8.1.html |
| Django 6 | 6.0 최신 **6.0.11**, 현재 최신 6.1.x는 **6.1.4** (Python>=3.12) | https://pypi.org/project/Django/ |
| Wagtail 8.1 지원 | Django 5.2/6.0/6.1, **Python 3.11~3.15** (Python 3.10 제거) | https://docs.wagtail.org/en/stable/releases/upgrading.html |
| 현재 앱 | Wagtail 2.16.3, Django 4.0.10 (Django 4.0은 Wagtail 5.0에서 지원 종료) | requirements/base.txt, 5.0 릴리스 노트 |
| 참고 | 8.1 릴리스 노트는 Django 6.1을 언급하지만 8.1이 LTS인지는 노트에 없음. LTS 표기는 7.4/7.0/6.3/5.2 | upgrading 페이지 |

- 주의 1: 목표의 "Django 6"는 6.0.11 또는 6.1.4 둘 다 8.1.1과 호환. 어느 쪽인지는 사람이 정한다.
- 주의 2: `/api/v2/`는 8.1에서 변경 없음, **8.2부터 deprecation 경고, 9.0에서 제거 예정**(8.1 노트). "응답 그대로" 목표는 8.1까지는 유효.
- 주의 3: wagtail-factories 최신 4.5.0은 `wagtail>=7.0` 요구 -> 2.16 시점에는 못 쓴다(아래 3단계 참조).
- 주의 4: 코드에서 `wagtail.core` 50줄 · 18개 파일(마이그레이션 포함, grep 재확인), `wagtail.contrib.modeladmin` 사용 확인. modeladmin은 Wagtail 6.0에서 제거되어 외부 패키지 `wagtail-modeladmin`이 필요(6.0 노트).

**사람이 판단할 것**: 아래 각 항목 중 (a) 어떤 URL을 CLAUDE.md "참조 문서" 절에 고정할지, (b) 어떤 MCP를 쓸지, (c) 경유 순서(예: 2.16→…→5.2 LTS→…→8.1)와 Django 6.0/6.1 선택을 결정한다.

---

### 체크리스트 설계
참고 공식 docs & MCP: Wagtail Upgrading, Wagtail 8.1 노트, Wagtail API v2 usage
- Wagtail Upgrading (https://docs.wagtail.org/en/stable/releases/upgrading.html): 버전별 Django/Python 호환표와 "1) deprecation 해소 2) 노트 읽기 3) 호환 확인 4) 백업…" 절차가 체크리스트 골격 그대로다. 항목을 여기서 가져오면 근거가 공식이다.
- Wagtail 8.1 릴리스 노트 (https://docs.wagtail.org/en/stable/releases/8.1.html): 목표 도달 시 확인할 변경(Python 3.10 제거, 드래프트 페이지 redirect 자동 생성 중단, ajax_template Vary 헤더)을 "유저 기능 불변" 체크 항목으로 바꿀 수 있다.
- Wagtail API v2 usage (https://docs.wagtail.org/en/stable/advanced_topics/api/v2/usage.html): `fields`·필터·`search` 파라미터 계약이 정리돼 있어 `/api/v2/pages/` 응답 불변 체크 항목의 기준이 된다. v2는 향후 deprecation 예정이라고 명시.
- MCP: 없음(문서 읽기 단계는 WebFetch로 충분).

### 테스트 구축 기준 설계 (Fixture·Factory·Parameterized)
참고 공식 docs & MCP: Django testing tools, Wagtail testing, factory_boy, wagtail-factories
- Django Testing tools (https://docs.djangoproject.com/en/6.0/topics/testing/tools/): TestCase/Client/fixtures/`assertQuerySet` 계열의 공식 기준. 6.0 문서이며 Django 4.0과 달라진 점이 있어 버전 URL을 고정해 읽는다.
- Wagtail Testing (https://docs.wagtail.org/en/stable/advanced_topics/testing.html): `WagtailPageTestCase`, `assertCanCreateAt`, 페이지 트리 fixture(`dumpdata`) 방식이 문서화됨. 이 문서는 factory를 다루지 않는다(확인함).
- factory_boy (https://factoryboy.readthedocs.io/en/stable/): 모델 팩토리 기본. Fixture JSON은 Wagtail 마이그레이션마다 깨지기 쉬워 Factory를 우선 검토할 근거가 된다.
- wagtail-factories (https://wagtail-factories.readthedocs.io/en/latest/): Page 트리·StreamField 팩토리. 단 PyPI 최신 4.5.0은 wagtail>=7.0이라 2.16 베이스라인에서는 구버전 핀 또는 직접 팩토리가 필요 -> 사람이 판단.
- Parameterized: Django 러너 기본은 표준 `unittest.TestCase.subTest` (https://docs.python.org/3/library/unittest.html). 외부 패키지 없이 가능.

### 실제 테스트 구축
참고 공식 docs & MCP: Django testing overview, Django-admin test, Wagtail developing(테스트 실행), Playwright MCP
- Django Testing overview (https://docs.djangoproject.com/en/6.0/topics/testing/overview/): `manage.py test`, `--parallel`, `--keepdb` 등 러너 옵션과 테스트 DB 규칙. 이 프로젝트의 러너가 Django 러너이므로 1차 근거다.
- Django upgrade-version (https://docs.djangoproject.com/en/6.0/howto/upgrade-version/): `python -Wa manage.py test`로 deprecation 경고를 드러내라는 공식 권고. 테스트 0개 상태에서 "특성화 테스트 + 경고 로그"를 같이 만드는 근거.
- coverage.py (https://coverage.readthedocs.io/en/latest/): 기능 매핑 시 "어떤 코드가 테스트로 덮였는지" 측정. 단계 4에도 재사용.
- Playwright MCP (https://github.com/microsoft/playwright-mcp): 메뉴/블로그 태그/검색/문의 폼의 렌더 결과를 실제 브라우저로 확인해 특성화 테스트의 기대값을 뽑는 용도.
  - 설치: `claude mcp add playwright npx @playwright/mcp@latest --headless` (Node 20+ 필요)
  - 위험: 공식이 "not a security boundary"라 명시. 임의 JS 실행 도구 존재, 로컬 서버(localhost)에만 쓸 것. 외부 전송은 없음(브라우저는 로컬).

### 기능-코드-테스트 매핑 (git diff 기반 영향 테스트 선별 포함)
참고 공식 docs & MCP: Django testing advanced, coverage.py, git MCP
- Django `manage.py test` 문서 (https://docs.djangoproject.com/en/6.0/ref/django-admin/): `--tag`/`--exclude-tag`와 라벨 지정(`app.tests.Class`)으로 영향 테스트만 실행. 매핑표에 "기능 -> 태그"를 넣는 방식의 근거.
- Django 고급 테스트 (https://docs.djangoproject.com/en/6.0/topics/testing/advanced/): 러너/태그 커스터마이즈 방법. diff 파일 목록을 태그로 변환하는 스크립트를 쓸 때의 확장점.
- coverage.py (https://coverage.readthedocs.io/en/latest/): contexts 기능으로 "테스트별로 어떤 라인을 실행했는지"를 기록해 역매핑(코드->테스트)을 자동 생성할 수 있다.
- git MCP (https://github.com/modelcontextprotocol/servers/tree/main/src/git): `git_diff`, `git_log`, `git_show` 도구 제공. 다만 Claude Code는 Bash `git diff --name-only`로 동일 작업이 가능해 **효용은 낮음, 추천 안 함**(참고용).
  - 설치: `claude mcp add git -- uvx mcp-server-git --repository /Users/noyeah_bot/AI_1214/lab/modernize/bakerydemo`
  - 위험: `git_commit/reset/checkout/merge` 쓰기 도구 포함, `--repository` 미지정 시 접근 가능한 모든 저장소에 동작.

### 하네스 구축 완료 후 안전한 이관을 위한 단계별 수정 워크플로우 (Wagtail·Django·Python 업그레이드 경로)
참고 공식 docs & MCP: Wagtail Upgrading, 단계별 Wagtail 노트(3.0/5.0/6.0/7.0/8.0/8.1), Django upgrade-version·릴리스 노트, context7 MCP
- Wagtail Upgrading (https://docs.wagtail.org/en/stable/releases/upgrading.html): "feature release를 하나씩, 매번 최신 패치, Django/Python 업그레이드는 Wagtail과 분리" 라고 명시. 이관 순서의 1순위 근거.
- Wagtail 단계별 노트에서 이 프로젝트에 직접 걸리는 항목(전부 열어 확인):
  - 3.0 (https://docs.wagtail.org/en/stable/releases/3.0.html): `wagtail.core` -> `wagtail` 경로 변경, `wagtail updatemodulepaths` 제공, `*Panel` 통합. 코드에 50줄 · 18개 파일.
  - 5.0 (https://docs.wagtail.org/en/stable/releases/5.0.html): Django 4.0 지원 종료, `wagtailsearch.Query` -> `search_promotions` 이동.
  - 6.0 (https://docs.wagtail.org/en/stable/releases/6.0.html): `contrib.modeladmin` 제거(-> `wagtail-modeladmin`). 이 앱이 사용 중이라 가장 큰 분기점.
  - 8.0 (https://docs.wagtail.org/en/stable/releases/8.0.html) / 8.1 (https://docs.wagtail.org/en/stable/releases/8.1.html): 마지막 제거 항목과 Python 3.10 제거. 7.0 (https://docs.wagtail.org/en/stable/releases/7.0.html)도 설정명 제거 다수.
- Django 업그레이드 가이드 (https://docs.djangoproject.com/en/6.0/howto/upgrade-version/) + 6.0 노트 (https://docs.djangoproject.com/en/6.0/releases/6.0/): 건너뛰지 말고 각 버전을 거치며 최신 패치 사용. 6.0은 Python 3.12+만 지원, `DEFAULT_AUTO_FIELD` 기본값이 BigAutoField로 변경(마이그레이션 영향). 4.2 LTS/5.2 LTS 노트도 거칠 때 사용: https://docs.djangoproject.com/en/6.0/releases/4.2/ , https://docs.djangoproject.com/en/6.0/releases/5.2/
- context7 MCP (https://github.com/upstash/context7): 버전별 라이브러리 문서를 에이전트가 직접 조회. 학습 데이터에 없는 Wagtail 7~8 API를 추측하지 않게 한다.
  - 설치: `claude mcp add --transport http context7 https://mcp.context7.com/mcp` (README는 이 URL을 안내. `claude mcp add` 형식 자체는 README에 없음, 무료 API 키 권장)
  - 위험: 질의(라이브러리명·질문)가 외부 서버 mcp.context7.com으로 전송됨. 코드 전체는 보내지 않지만 질문에 내부 정보를 넣지 말 것. 서버 측 코드는 비공개.
- django-upgrade (https://github.com/adamchainz/django-upgrade, PyPI 1.33.0): 목표 Django 버전별 구문 자동 변환 도구. README에는 사용법이 없고 문서 사이트(django-upgrade.readthedocs.io)로 안내만 함. 본 조사에서 사용법은 미확인.

### 코드 리뷰 설계
참고 공식 docs & MCP: Django deprecation timeline, Wagtail CHANGELOG, GitHub 리뷰 도구
- Django deprecation timeline (https://docs.djangoproject.com/en/6.0/internals/deprecation/): 어떤 API가 어느 버전에서 제거되는지 한 표로 제공. 리뷰 체크리스트의 "제거 예정 API 사용 금지" 항목 근거.
- Wagtail CHANGELOG (https://github.com/wagtail/wagtail/blob/main/CHANGELOG.txt): 릴리스 노트에 없는 세부 변경을 grep으로 찾을 때 사용. 리뷰어가 diff와 대조.
- Wagtail Release schedule (https://github.com/wagtail/wagtail/wiki/Release-schedule): LTS/지원 기간 확인용. 어느 버전에서 멈춰도 되는지 판단 근거.
- GitHub MCP (https://github.com/github/github-mcp-server): PR 리뷰 코멘트 작업에 쓰는 공식 서버. 저장소는 git이고 원격(GitHub)도 있지만 PR 흐름을 아직 쓰지 않으므로 **지금은 추천 안 함**. 원격 PR을 쓰게 되면 `gh` CLI로도 충분.

---

## 공통 권장 조합 (3개 이내)
1. **문서 조회 조합**: context7 + WebFetch(공식 URL 고정). 전 단계, 특히 이관 워크플로우.
2. **화면 검증 조합**: Playwright MCP(headless) + `manage.py test`. 테스트 구축 단계의 기대값 확보.
3. **최소 조합**: MCP 없이 공식 URL만 CLAUDE.md에 고정 + `python -Wa manage.py test` + `git diff` Bash. 가장 안전하고 비용 0.

## 추천하지 않는 것 + 이유
| 대상 | 이유 |
|---|---|
| git MCP | Bash `git`로 동일 기능, 쓰기 도구(commit/reset)가 있어 권한만 늘어남 |
| GitHub MCP | 원격 PR 흐름이 생기기 전엔 불필요(`gh` CLI로 충분). (옛 reference 버전은 archived, github/github-mcp-server는 별개 활성 저장소) |
| Filesystem MCP | Claude Code 기본 Read/Edit가 이미 있음 |
| Fetch MCP | 기본 WebFetch가 있음 |
| Chrome DevTools MCP (https://github.com/ChromeDevTools/chrome-devtools-mcp) | 기능은 유효하나 기본 사용 통계 수집(Google)·CrUX 전송이 켜져 있음(`--no-usage-statistics` 필요). Playwright로 충분 |
| 블로그/비공식 업그레이드 가이드 | 버전 불일치 위험. 공식 노트만 사용 |
| wagtail-factories 최신 버전 그대로 | wagtail>=7.0 요구(PyPI 4.5.0). 2.16 시점에 설치 불가 |

## 확인하지 못한 것
- django-upgrade의 사용법/지원 버전(README가 문서 사이트로 안내만 함).
- Wagtail 8.1이 LTS인지(노트에 없음).
- wagtail-factories가 2.16~6.x 구간에서 어느 버전이 맞는지.
- context7의 `claude mcp add` 정확한 플래그(README에는 서버 URL만 있음).
