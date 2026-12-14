"""FEATURE_CHECKLIST.md 「HOME」 — 홈 화면. 기대값은 tests/expected/home.json(원본 출력)."""
import re

from bakerydemo.base.models import HomePage
from bakerydemo.breads.models import BreadsIndexPage

from .compat import Page
from .factories import publish, stream
from .fixtures import ExampleDataTestCase

HERO_TITLE_KEEP = 'Welcome to the Wagtail Bakery!'  # F-HOME-001
CTA_KEEP = ['Learn more about Wagtail', '/about/']  # F-HOME-001: CTA는 About으로
PROMO_TITLE_KEEP = 'Our most excellent bread'  # F-HOME-002
SECTIONS_KEEP = [('Breads', r'^/breads/[^/]+/$', 4), ('Locations', r'^/locations/[^/]+/$', 3),
                 ('Blog', r'^/blog/[^/]+/$', 6)]  # F-HOME-003: 구역 제목 · 자식 주소 꼴 · 보이는 개수
TRIM_ROWS = [  # F-HOME-003 ③ 경계: 구역 1(빵) 자식 수 → 보이는 수(4개에서 자른다)
    ('T-HOME-003-FUNC-002', 5, 4),
    ('T-HOME-003-FUNC-003', 4, 4),
    ('T-HOME-003-FUNC-004', 3, 3),
]


class HomeTests(ExampleDataTestCase):
    expected_file = 'home'

    def _section_children(self, screen, pattern):
        """구역의 자식 링크 — 같은 자식의 이미지 링크 · 제목 링크는 하나로 센다(화면 순서)."""
        seen = []
        for text, href in screen.links('main'):
            if re.match(pattern, href) and href not in seen:
                seen.append(href)
        return seen

    # 기능: 히어로에 제목 · 소개 문구 · CTA 링크가 나온다. CTA 링크가 없으면 글자만 · F-HOME-001 · T-HOME-001-FUNC-001~002
    def test_hero_title_text_and_cta(self):
        screen = self.screen('/')  # Given: 예제 데이터 · When: 홈을 연다
        lines = screen.lines('main')
        self.assertEqual(lines[0], HERO_TITLE_KEEP)  # Then: 제목이 맨 위, CTA가 About으로
        self.assertIn(CTA_KEEP, screen.links('main'))
        home = HomePage.objects.get()  # Given: CTA 링크를 비운다(T-HOME-001-FUNC-002)
        home.hero_cta_link = None
        home.save()
        no_link = self.screen('/')
        self.assertIn(CTA_KEEP[0], no_link.lines('main'))  # Then: 글자는 남고 링크는 없다
        self.assertNotIn(CTA_KEEP, no_link.links('main'))
        self.expect('hero', {'lines': lines[:3], 'links': screen.links('main')[:1],
                             'without_cta_link': {'lines': no_link.lines('main')[:3],
                                                  'first_link': no_link.links('main')[:1]}})

    # 기능: 소개(promo) 영역에 이미지 · 제목 · 문구가 나온다 · F-HOME-002 · T-HOME-002-FUNC-001
    def test_promo(self):
        screen = self.screen('/')
        lines = screen.lines('main')
        self.assertIn(PROMO_TITLE_KEEP, lines)
        promo = lines[lines.index(PROMO_TITLE_KEEP):lines.index(PROMO_TITLE_KEEP) + 2]
        self.expect('promo', {'lines': promo, 'images_on_home': screen.image_count('main')})

    # 기능: 추천 구역 1 · 2 · 3이 지정한 섹션의 자식을 4 · 3 · 6개까지 보여 준다 · F-HOME-003 · T-HOME-003-FUNC-001~004
    # 🔶 원본 동작: 모델 도움말은 구역 1이 「three child items」라 하지만 화면은 4개다(home_page.html:43).
    def test_featured_sections(self):
        screen = self.screen('/')
        lines = screen.lines('main')
        rows = {}
        for title, pattern, count in SECTIONS_KEEP:
            with self.subTest(section=title):
                children = self._section_children(screen, pattern)
                self.assertIn(title, lines)
                self.assertEqual(len(children), count)
                rows[title] = children
        breads = list(BreadsIndexPage.objects.get().get_children().live().order_by('path'))
        trimmed = {}
        for test_id, live_count, shown in TRIM_ROWS:  # Given: 빵을 live_count개만 남긴다
            with self.subTest(test_id=test_id, live=live_count):
                for page in breads[live_count:]:
                    if page.live:
                        page.unpublish()
                children = self._section_children(self.screen('/'), SECTIONS_KEEP[0][1])
                self.assertEqual(len(children), shown)  # Then: 4개에서 자른다
                trimmed[test_id] = children
        self.expect('sections', {'children': rows, 'trim_rows': trimmed})

    # 기능: 홈 본문(StreamField)이 있으면 나온다 · F-HOME-004 · T-HOME-004-FUNC-001~002
    def test_body(self):
        with_body = self.screen('/').lines('main')
        home = HomePage.objects.get()
        home.body = stream(('paragraph_block', '<p>Fresh body text for the home page.</p>'))
        home.save()
        replaced = self.screen('/').lines('main')
        self.assertIn('Fresh body text for the home page.', replaced)  # Then: 바꾼 본문이 보인다
        home.body = stream()
        home.save()
        empty = self.screen('/').lines('main')
        self.assertNotIn('Fresh body text for the home page.', empty)  # 본문이 비면 그 구역이 없다
        self.expect('body', {'lines': with_body, 'replaced_lines': replaced, 'empty_lines': empty})

    # 기능: 홈 추천 구역 ↔ 대상 섹션의 자식 — 섹션의 자식이 바뀌면 홈도 따라간다 · F-HOME-005 · T-HOME-005-INT-001
    def test_sections_follow_children(self):
        first = BreadsIndexPage.objects.get().get_children().live().order_by('path').first().specific
        first.title = 'Renamed Loaf'  # Given: 빵 구역의 첫 자식 이름을 바꿔 게시한다
        publish(first)
        location = self.screen('/').links('main')
        self.assertIn(['Renamed Loaf', first.url], location)  # Then: 홈의 빵 구역에 새 이름이 보인다
        removed = self._section_children(self.screen('/'), SECTIONS_KEEP[1][1])[0]
        Page.objects.get(url_path__endswith=removed).delete()  # Given: 홈 매장 구역의 첫 매장을 지운다
        after = self._section_children(self.screen('/'), SECTIONS_KEEP[1][1])
        self.assertNotIn(removed, after)  # Then: 홈의 매장 구역에서 빠지고 다음 매장이 채운다
        self.assertEqual(len(after), 3)
        self.expect('follow', {'renamed_links': [link for link in location if link[1] == first.url],
                               'locations_after_delete': after})
