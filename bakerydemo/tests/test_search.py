"""keep.md 5. 검색 — 한 줄 = 테스트 하나. 기대값은 tests/expected/search.json(원본 출력)."""
from .compat import unpublish
from .fixtures import ExampleDataTestCase
from .page import Screen

QUERIES = ['anpan', 'yeast', 'reykjavik', 'bread', 'BREAD', 'Höfn']  # 정상 · 대소문자 · 악센트
KINDS_KEEP = ['Blog post:', 'Location:', 'Bread']  # keep.md 5-2
NO_RESULTS_KEEP = 'No results found'  # keep.md 5-3
EMPTY_KEEP = 'You didn’t search for anything!'  # keep.md 5-3


class SearchTests(ExampleDataTestCase):
    expected_file = 'search'

    def _results(self, query):
        screen = self.screen('/search/', {'q': query})
        return {'lines': screen.lines('main'), 'links': screen.links('main')}

    # 기능: 위 검색창에 입력해 보내면(/search?q=…) 결과 화면으로 간다 · F-MENU-005 · T-MENU-005-FUNC-001
    def test_header_search_box_goes_to_results(self):
        form = self.screen('/').region('search')  # Given: 머리글의 검색창
        field = [n.attrs.get('name') for n in form.walk() if n.tag == 'input']
        action = form.attrs.get('action')
        # When: 검색창에 yeast를 넣어 보낸다
        response = self.client.get(action, {field[0]: 'yeast'}, follow=True)
        screen = Screen(response.content.decode())
        # Then: 결과 화면에 그 글이 나온다
        self.assertEqual(response.status_code, 200)
        self.assertIn(['Tracking Wild Yeast', '/blog/wild-yeast/'], screen.links('main'))
        self.expect('header_search', {'action': action, 'method': form.attrs.get('method'), 'field': field,
                                      'redirects': [[u, s] for u, s in response.redirect_chain],
                                      'result_lines': screen.lines('main')})

    # 기능: 결과에 맞는 블로그 글 · 빵 · 매장이 나오고 종류 이름(Blog post: / Location: / Bread)과 링크가 붙는다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    # 🔶 원본 동작: 빵 줄만 종류 이름 뒤에 콜론이 없다(「Bread Anpan」 — search_results.html:25).
    def test_results_with_kind_and_link(self):
        rows = {}
        for query in QUERIES:
            with self.subTest(q=query):
                rows[query] = self._results(query)
        all_lines = ' '.join(line for row in rows.values() for line in row['lines'])
        for kind in KINDS_KEEP:
            self.assertIn(kind, all_lines)
        self.assertIn(['Anpan', '/breads/anpan/'], rows['anpan']['links'])
        self.expect('results', rows)

    # 기능: 결과가 없으면 「No results found」, 검색어가 없으면 「You didn’t search for anything!」 · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    def test_no_results_and_empty_query_messages(self):
        rows = {'zzzz': self._results('zzzz'), '(빈 값)': self._results('')}
        self.assertIn(NO_RESULTS_KEEP, rows['zzzz']['lines'])
        self.assertIn(EMPTY_KEEP, rows['(빈 값)']['lines'])
        self.expect('messages', rows)

    # 기능: 라이브(공개) 페이지만 나온다 · F-SEARCH-008 · T-SEARCH-008-FUNC-001
    def test_only_live_pages(self):
        before = self._results('anpan')
        unpublish('/breads/anpan/')  # Given: Anpan을 비공개로 바꾼다(시험 안에서만)
        after = self._results('anpan')  # When: 다시 검색한다
        self.assertNotIn(['Anpan', '/breads/anpan/'], after['links'])  # Then: 나오지 않는다
        self.expect('live_only', {'before': before, 'after_unpublish': after})
