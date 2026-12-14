"""keep.md 5. 검색 — 한 줄 = 테스트 하나. 기대값은 tests/expected/search.json(원본 출력)."""
from bakerydemo.breads.models import BreadPage, BreadsIndexPage

from .compat import query_hits, unpublish
from .factories import publish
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


class SearchMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 검색 기능. 기대값은 tests/expected/search_more.json(원본 출력).

    `bread`는 이미지 · 페이지 번호가 겹치는 원본 버그(Bagel)가 섞여 쓰지 않는다 — search.json의 판단 참고.
    """
    expected_file = 'search_more'

    def _results(self, query, page=None):
        data = {'q': query} if page is None else {'q': query, 'page': page}
        screen = self.screen('/search/', data)
        return {'lines': screen.lines('main'), 'links': screen.links('main')}

    def _titles(self, row):
        return row['lines'][2:]

    # 기능: 대소문자 · 따옴표 · 악센트(Höfn)에 상관없이 찾는다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001~005
    def test_case_quotes_accents(self):
        base = self._titles(self._results('yeast'))
        rows = {}
        for test_id, query in [('T-SEARCH-002-FUNC-001', 'YEAST'), ('T-SEARCH-002-FUNC-002', 'Yeast'),
                               ('T-SEARCH-002-FUNC-003', '"yeast"'), ('T-SEARCH-002-FUNC-004', 'Höfn'),
                               ('T-SEARCH-002-FUNC-005', 'HÖFN')]:
            with self.subTest(test_id=test_id, q=query):
                rows[query] = self._results(query)
        for query in ['YEAST', 'Yeast', '"yeast"']:  # Then: 대소문자 · 따옴표가 달라도 같은 결과
            self.assertEqual(self._titles(rows[query]), base)
        self.assertIn('Location: Höfn', rows['Höfn']['lines'])
        self.expect('case_quotes_accents', rows)

    # 기능: 여러 단어는 모두 들어 있는 글만 찾는다 · F-SEARCH-004 · T-SEARCH-004-FUNC-001~002
    # 🔶 의도인지 불분명(체크리스트) — 지금 동작을 지킨다.
    def test_multiple_words(self):
        rows = {query: self._results(query) for query in ['bread bagel', 'wild yeast']}
        self.assertIn('No results found', rows['bread bagel']['lines'])  # Then: 함께 든 글이 없으면 0건
        self.assertIn(['Tracking Wild Yeast', '/blog/wild-yeast/'], rows['wild yeast']['links'])
        self.expect('multiple_words', rows)

    # 기능: 공백만 넣은 검색어 · F-SEARCH-005 · T-SEARCH-005-REG-001
    # 🔶 버그 의심(체크리스트 🔶1): 원본은 500 서버 오류다. 상태 코드와 화면 글을 그대로 지킨다.
    def test_blank_query(self):
        self.client.raise_request_exception = False
        response = self.client.get('/search/', {'q': '  '})
        lines = Screen(response.content.decode()).lines('main') if response.status_code == 200 else None
        self.expect('blank_query', {'status': response.status_code, 'lines': lines})

    # 기능: 검색할 때마다 검색어와 조회 횟수가 기록된다 · F-SEARCH-006 · T-SEARCH-006-FUNC-001
    def test_search_history_counts_hits(self):
        before = {q: query_hits(q) for q in ['anpan', 'chocolate']}
        for query in ['anpan', 'Anpan', 'chocolate']:  # When: 세 번 검색한다(Anpan은 대문자)
            self.screen('/search/', {'q': query})
        after = {q: query_hits(q) for q in ['anpan', 'chocolate']}
        # Then: anpan은 2(대소문자를 같은 검색어로 센다), chocolate은 1 늘어난다
        self.assertEqual(after['anpan'] - before['anpan'], 2)
        self.assertEqual(after['chocolate'] - before['chocolate'], 1)
        self.expect('history', {'before': before, 'after': after})

    # 기능: 결과가 10개씩 나뉜다. 잘못된 쪽은 1쪽, 범위 밖은 마지막 쪽 · F-SEARCH-007 · T-SEARCH-007-FUNC-001~004
    # 🔶 원본 동작: 화면에 쪽 이동 링크가 없다(search_results.html).
    # ❓ 체크리스트의 예 `q=the`는 예제 데이터에서 6건뿐이라 2쪽이 생기지 않는다. 시험 안에서 빵 12개를 더해 12건을 만든다.
    def test_results_paging(self):
        index = BreadsIndexPage.objects.get()  # Given: 이름에 Sourdoughpaging이 든 빵 12개
        for n in range(1, 13):
            index.add_child(instance=BreadPage(title=f'Sourdoughpaging {n:02d}', slug=f'sourdoughpaging-{n:02d}'))
        rows = {}
        for test_id, page in [('T-SEARCH-007-FUNC-001', None), ('T-SEARCH-007-FUNC-002', '2'),
                              ('T-SEARCH-007-FUNC-003', 'x'), ('T-SEARCH-007-FUNC-004', '99')]:
            with self.subTest(test_id=test_id, page=page):
                row = self._results('sourdoughpaging', page)
                rows[page or '(없음)'] = {'count': len(self._titles(row)), 'titles': sorted(self._titles(row))}
        self.assertEqual(rows['(없음)']['count'], 10)  # Then: 1쪽은 10개, 2쪽은 2개
        self.assertEqual(rows['2']['count'], 2)
        self.assertEqual(rows['x'], rows['(없음)'])  # 숫자 아닌 쪽 = 1쪽
        self.assertEqual(rows['99'], rows['2'])  # 범위 밖 = 마지막 쪽
        self.assertEqual(set(rows['(없음)']['titles']) & set(rows['2']['titles']), set())
        self.expect('paging', rows)

    # 기능: 내용을 고치면 색인이 갱신되어 검색에 반영된다 · F-SEARCH-009 · T-SEARCH-009-FUNC-001
    def test_edit_updates_index(self):
        self.assertIn('No results found', self._results('pumpernickelzebra')['lines'])
        page = BreadPage.objects.get(slug='anpan')  # Given: Anpan 제목을 고쳐 게시한다
        page.title = 'Anpan Pumpernickelzebra'
        publish(page)
        row = self._results('pumpernickelzebra')  # When: 새 낱말로 검색한다
        self.assertIn(['Anpan Pumpernickelzebra', '/breads/anpan/'], row['links'])  # Then: 찾는다
        self.expect('edit_updates_index', row)

    # 기능: 검색 ↔ 공개 상태 · 색인 — 글을 비공개로 바꾸면 검색에서 빠진다 · F-SEARCH-010 · T-SEARCH-010-INT-001
    def test_unpublished_post_leaves_search(self):
        before = self._results('yeast')
        unpublish('/blog/wild-yeast/')  # Given: Tracking Wild Yeast를 비공개로
        after = self._results('yeast')
        self.assertIn(['Tracking Wild Yeast', '/blog/wild-yeast/'], before['links'])
        self.assertNotIn(['Tracking Wild Yeast', '/blog/wild-yeast/'], after['links'])
        self.expect('unpublished_post', {'before': before, 'after': after})
