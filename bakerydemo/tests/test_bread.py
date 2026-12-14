"""keep.md 3. 빵 — 한 줄 = 테스트 하나. 기대값은 tests/expected/bread.json(원본 출력).

BreadExtraDataTests는 예제 데이터에 없는 경우(재료 · 12개 경계)를 시험 안에서만 데이터를 더해 본다.
기대값은 tests/expected/bread_extra.json(같은 데이터를 넣은 원본의 출력).
"""
import datetime as dt

from django.utils import timezone

from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadsIndexPage

from .fixtures import ExampleDataTestCase

BREAD = r'^/breads/[\w-]+/$'
LIST_KEEP = {  # keep.md 3-1 줄 끝의 값: 이름 → (원산지, 종류)
    'Anadama': ('United States (New England)', 'Yeast bread'),
    'Anpan': ('Japan', 'Sweet bun'),
}
COUNT_KEEP = 11  # keep.md 3-4
PER_PAGE_KEEP = 12  # keep.md 3-3


class BreadTests(ExampleDataTestCase):
    expected_file = 'bread'

    def _cards(self, query=None):
        return self.screen('/breads/', query).link_blocks('main', BREAD)

    # 기능: 목록에서 빵마다 이미지 · 이름 · 원산지 · 종류가 보인다 · F-BREAD-002 · T-BREAD-002-FUNC-001
    def test_list_shows_origin_and_type(self):
        cards = self._cards()
        by_name = {card['lines'][0]: card['lines'] for card in cards}
        for name, (origin, kind) in LIST_KEEP.items():
            with self.subTest(bread=name):
                self.assertIn(f'Origin {origin}', by_name[name])
                self.assertIn(f'Type {kind}', by_name[name])
        for card in cards:
            with self.subTest(card=card['href']):
                self.assertTrue(card['has_image'])
        self.expect('list_cards', cards)

    # 기능: 상세 화면에 원산지 · 종류 · 재료 목록이 보인다 · F-BREAD-005 · T-BREAD-005-FUNC-001
    def test_detail_shows_origin_type_ingredients(self):
        detail = {}
        for card in self._cards():
            with self.subTest(bread=card['href']):
                screen = self.screen(card['href'])
                detail[card['href']] = {'lines': screen.lines('main'), 'images': screen.image_count('main')}
        anpan = detail['/breads/anpan/']['lines']
        self.assertIn('Japan', anpan)
        self.assertIn('Sweet bun', anpan)
        self.expect('detail', detail)

    # 기능: 목록은 최신 첫 게시순이고 12개씩 쪽으로 나뉜다 · F-BREAD-001 · F-BREAD-004 · T-BREAD-004-FUNC-001
    # 🔶 원본 동작: 빵이 11개(한 쪽)여도 쪽 표시 「previous 1 (current) next」가 링크 없이 나온다
    #    (breads_index_page.html:41 — 조건이 쪽 수가 아니라 빵 수 > 1). 없는 쪽 · 숫자 아닌 쪽도 같은 쪽을 보여 준다.
    #    참고(지금 데이터로는 안 보임): 2쪽 이상이면 쪽 번호 링크가 「?page=&page=N」 꼴이다(pagination.html:19).
    def test_newest_first_and_paging(self):
        rows = {}
        for page in [None, '1', '2', 'x', '99']:  # 경계: 없음 · 첫 쪽 · 범위 밖 · 숫자 아님 · 먼 쪽
            with self.subTest(page=page):
                screen = self.screen('/breads/', {'page': page} if page else None)
                titles = [card['lines'][0] for card in screen.link_blocks('main', BREAD)]
                self.assertLessEqual(len(titles), PER_PAGE_KEEP)
                has_pages = screen.has_region('pagination')
                rows[page or '(없음)'] = {'order': titles,
                                         'pagination_text': screen.lines('pagination') if has_pages else None,
                                         'pagination_links': screen.links('pagination') if has_pages else None}
        self.expect('order_and_paging', rows)

    # 기능: 빵 11개가 모두 나온다(한 쪽 12개 이내) · F-BREAD-001 · T-BREAD-001-FUNC-001
    def test_all_eleven_breads_listed(self):
        names = [card['lines'][0] for card in self._cards()]
        self.assertEqual(len(set(names)), COUNT_KEEP)
        self.expect('all_names', sorted(names))


INGREDIENTS_ADDED = ['Water', 'Flour', 'Yeast']  # 예제 데이터에 있는 재료 행 중 3개(일부러 이름순이 아님)
EXTRA_BREADS = [  # (제목, slug, 첫 게시 시각) — 기존 11개보다 오래돼 목록 끝(2쪽)으로 간다
    ('Test Loaf One', 'test-loaf-one', dt.datetime(2018, 1, 2, 12, 0)),
    ('Test Loaf Two', 'test-loaf-two', dt.datetime(2018, 1, 1, 12, 0)),
]


class BreadExtraDataTests(ExampleDataTestCase):
    expected_file = 'bread_extra'

    # 기능: 상세 화면에 재료 목록이 보인다 · F-BREAD-005 · T-BREAD-005-FUNC-002
    # 🔶 예제 데이터의 빵 11개는 모두 재료가 비어 있어 원본 화면에 재료 목록이 나온 적이 없다.
    #    그래서 시험 안에서만 Anpan에 재료 3개를 붙여 본다.
    def test_detail_shows_ingredient_list(self):
        anpan = BreadPage.objects.get(slug='anpan')  # Given: Anpan에 재료 3개를 붙인다
        anpan.ingredients.set([BreadIngredient.objects.get(name=name) for name in INGREDIENTS_ADDED])
        anpan.save()
        lines = self.screen('/breads/anpan/').lines('main')  # When: 상세를 연다
        # Then: 「Ingredients」 아래에 붙인 재료가 모두 보인다
        self.assertIn('Ingredients', lines)
        shown = lines[lines.index('Ingredients') + 1:][:len(INGREDIENTS_ADDED)]
        self.assertEqual(sorted(shown), sorted(INGREDIENTS_ADDED))
        self.expect('anpan_with_ingredients', lines)

    # 기능: 한 쪽에 12개씩 나뉜다(12개 경계) · F-BREAD-004 · T-BREAD-004-FUNC-002
    # 🔶 원본 동작: 쪽 번호 링크가 「?page=&page=N」 꼴이다(pagination.html:19).
    def test_paging_splits_at_twelve(self):
        index = BreadsIndexPage.objects.get()  # Given: 빵 2개를 더해 13개로 만든다
        for title, slug, published in EXTRA_BREADS:
            index.add_child(instance=BreadPage(
                title=title, slug=slug, live=True,
                first_published_at=timezone.make_aware(published, dt.timezone.utc)))
        rows = {}
        for page in [None, '1', '2', '3']:  # When: 쪽마다 연다(3은 범위 밖 → 마지막 쪽)
            with self.subTest(page=page):
                screen = self.screen('/breads/', {'page': page} if page else None)
                titles = [card['lines'][0] for card in screen.link_blocks('main', BREAD)]
                rows[page or '(없음)'] = {'order': titles,
                                         'pagination_text': screen.lines('pagination'),
                                         'pagination_links': screen.links('pagination')}
        # Then: 1쪽 12개, 2쪽 1개, 두 쪽을 합치면 13개가 모두 한 번씩
        self.assertEqual(len(rows['1']['order']), PER_PAGE_KEEP)
        self.assertEqual(len(rows['2']['order']), 1)
        self.assertEqual(len(set(rows['1']['order'] + rows['2']['order'])), COUNT_KEEP + len(EXTRA_BREADS))
        self.expect('paging_with_13_breads', rows)


class BreadMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 빵 기능. 기대값은 tests/expected/bread_more.json(원본 출력)."""
    expected_file = 'bread_more'

    # 기능: 원산지나 종류가 없으면 그 줄이 숨는다 · F-BREAD-003 · T-BREAD-003-FUNC-001~002
    def test_missing_origin_or_type_hides_line(self):
        rows = {}
        for test_id, slug, field in [('T-BREAD-003-FUNC-001', 'anpan', 'origin'),
                                     ('T-BREAD-003-FUNC-002', 'bagel', 'bread_type')]:
            with self.subTest(test_id=test_id):
                page = BreadPage.objects.get(slug=slug)  # Given: 빵 하나의 원산지(또는 종류)를 비운다
                setattr(page, field, None)
                page.save()
                card = next(c for c in self.screen('/breads/').link_blocks('main', BREAD)
                            if c['href'] == f'/breads/{slug}/')  # When: 목록 · 상세를 연다
                detail = self.screen(f'/breads/{slug}/').lines('main')
                label = 'Origin' if field == 'origin' else 'Type'
                # Then: 그 줄만 사라지고 다른 줄은 남는다
                self.assertFalse(any(line.startswith(label) for line in card['lines']))
                self.assertTrue(any(line.startswith('Type' if label == 'Origin' else 'Origin')
                                    for line in card['lines']))
                rows[test_id] = {'card': card['lines'], 'detail': detail}
        self.expect('missing_fields', rows)
