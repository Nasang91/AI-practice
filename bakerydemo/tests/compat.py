"""버전마다 다른 것을 가두는 유일한 파일 (notes/TEST_STANDARD.md 「compat.py」).

업그레이드 중 바꿔도 되는 시험 파일은 이 파일 하나뿐이다. 다른 시험 파일은 여기서만 가져다 쓴다.
"""
import json

try:  # Wagtail 3.0+
    from wagtail.models import Page, Site  # noqa: F401
except ImportError:  # Wagtail 2.16
    from wagtail.core.models import Page, Site  # noqa: F401

from taggit.models import Tag  # noqa: F401
from wagtail.contrib.forms.models import FormSubmission  # noqa: F401


def submission_values(submission):
    """문의 제출 기록의 값 — 2.16은 JSON 문자열, 3.0+는 JSONField(dict)."""
    data = submission.form_data
    return json.loads(data) if isinstance(data, str) else data


def live_page_paths():
    """공개된 모든 페이지의 주소(루트 제외) — 예제 데이터는 사이트가 하나라 상대 주소다."""
    return [p.url for p in Page.objects.live().filter(depth__gt=1).order_by('path')]


def search_query_model():
    """검색 기록(Query) 모델 — 2.16은 wagtail.search, 5.0+는 wagtail.contrib.search_promotions에 있다."""
    try:
        from wagtail.contrib.search_promotions.models import Query
    except ImportError:
        from wagtail.search.models import Query
    return Query


def query_hits(query_string):
    """그 검색어의 조회 수 합계(없으면 0). Query.get이 앱과 같은 방식으로 검색어를 정규화한다."""
    query = search_query_model().get(query_string)
    return sum(day.hits for day in query.daily_hits.all())


def unpublish(url_path_suffix):
    """주소가 이것으로 끝나는 페이지를 비공개로 바꾼다(시험 안에서만, 롤백된다)."""
    page = Page.objects.get(url_path__endswith=url_path_suffix)
    page.unpublish()
