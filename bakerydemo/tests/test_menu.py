"""keep.md 1. 메뉴 — 한 줄 = 테스트 하나. 기대값은 tests/expected/menu.json(원본 출력)."""
from collections import deque

from django.contrib.staticfiles import finders

from .fixtures import ExampleDataTestCase

MENU_KEEP = [  # keep.md 1-2 줄 끝의 값
    'Breads', 'Locations', 'Blog', 'Gallery', 'Contact Us', 'About']


class MenuTests(ExampleDataTestCase):
    expected_file = 'menu'

    # 기능: 모든 화면 위에 로고(The Wagtail Bakery, / 링크)와 위 메뉴가 있다 · F-MENU-004 · F-MENU-001 · T-MENU-004-FUNC-001
    def test_logo_and_menu_on_every_page(self):
        seen = {}
        for url in self.page_paths() + ['/search/']:  # Given: 예제 데이터의 공개 페이지 30개 + 검색 화면
            with self.subTest(url=url):
                screen = self.screen(url)  # When: 화면을 연다
                banner = screen.links('banner')
                # Then: 머리글에 로고 링크(/)와 위 메뉴가 있다
                self.assertIn(['The Wagtail Bakery', '/'], banner)
                seen[url] = {'logo': [link for link in banner if link[0] == 'The Wagtail Bakery'],
                             'menu': screen.links('menu')}
        self.expect('logo_and_menu_by_page', seen)

    # 기능: 위 메뉴 항목 6개가 이 순서로 나온다 · F-MENU-001 · T-MENU-001-FUNC-001
    def test_menu_six_items_in_order(self):
        menu = self.screen('/').links('menu')  # Given: 예제 데이터 · When: 홈을 연다
        # Then: 메뉴 글이 keep.md의 6개 · 순서와 같고, 링크도 원본과 같다
        self.assertEqual([text for text, _ in menu], MENU_KEEP)
        self.expect('home_menu_links', menu)

    # 기능: 지금 보는 섹션의 메뉴 항목이 active로 표시된다 · F-MENU-002 · T-MENU-002-FUNC-001
    def test_current_section_is_active(self):
        active = {}
        for url in self.page_paths():  # Given: 공개 페이지 30개
            with self.subTest(url=url):
                active[url] = self.screen(url).active_menu()  # When: 화면을 연다 · Then: 강조된 항목
        self.assertEqual(active['/blog/wild-yeast/'], ['Blog'])  # keep.md: 섹션 안의 글이면 그 섹션
        self.expect('active_by_page', active)

    # 기능: 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고 닫힌다 · F-MENU-003 · T-MENU-003-FUNC-001
    # ❓ 부분 검증: 실제 클릭(열림 · 닫힘)은 브라우저가 필요하다. 여기서는 단추가 메뉴를 가리키는지와
    #    그 동작을 맡은 jQuery · Bootstrap 파일이 실리고 존재하는지만 본다.
    def test_hamburger_button_targets_menu(self):
        screen = self.screen('/')  # Given · When: 홈을 연다
        buttons = [b for b in screen.nodes('button', 'banner') if 'Toggle navigation' in b.attrs.get('aria-label', '') + ' '.join(
            c for c in self._texts(b))]
        self.assertEqual(len(buttons), 1, '☰ 단추가 하나 있어야 한다')
        target = buttons[0].attrs.get('data-target', '').lstrip('#')
        menu_id = screen.region('menu').attrs.get('id')
        scripts = screen.script_srcs()
        # Then: 단추가 가리키는 곳 = 위 메뉴, 스크립트 파일이 실제로 있다
        self.assertEqual(target, menu_id)
        for src in scripts:
            with self.subTest(script=src):
                self.assertTrue(finders.find(src.replace('/static/', '', 1)), f'{src} 파일이 없다')
        self.expect('hamburger', {'button_label': buttons[0].attrs.get('aria-label'),
                                  'targets_menu': target == menu_id, 'scripts': scripts})

    # 기능: 모든 페이지로 갈 수 있다(메뉴 + 홈 링크), 각 페이지에서 홈으로 돌아가는 breadcrumb · F-MENU-001 · F-MENU-006 · T-MENU-006-FUNC-001
    def test_every_page_reachable_and_breadcrumb_home(self):
        pages = set(self.page_paths())  # Given: 공개 페이지 30개
        # When: 홈에서 화면 안의 링크만 따라간다
        reached, queue = set(), deque(['/'])
        while queue:
            url = queue.popleft()
            if url in reached:
                continue
            reached.add(url)
            for _, href in self.screen(url).links():
                path = href.split('#')[0].split('?')[0]
                if path in pages and path not in reached:
                    queue.append(path)
        # Then: 모든 페이지에 닿고, 홈이 아닌 페이지의 breadcrumb 첫 링크는 홈(/)이다
        self.assertEqual(sorted(pages - reached), [], '링크로 닿지 않는 페이지')
        home = self.screen('/')  # 홈에는 breadcrumb이 보이지 않는다(F-MENU-006) — 빈 틀은 있어도 글 · 링크가 없다
        self.assertEqual(home.lines('breadcrumb') if home.has_region('breadcrumb') else [], [])
        crumbs = {}
        for url in sorted(pages - {'/'}):
            with self.subTest(url=url):
                links = self.screen(url).links('breadcrumb')
                self.assertEqual(links[0][1], '/')
                crumbs[url] = links
        self.expect('reachable_pages', sorted(reached))
        self.expect('breadcrumb_by_page', crumbs)

    @staticmethod
    def _texts(node):
        for c in node.children:
            if isinstance(c, str):
                yield c
            else:
                yield from MenuTests._texts(c)
