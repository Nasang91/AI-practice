"""FEATURE_CHECKLIST.md 「COMMON」 — About · 갤러리 · 푸터 · 본문 블록 · 404 · 제목. 기대값은 tests/expected/common.json(원본 출력)."""
from wagtail.images.models import Image

from bakerydemo.base.models import GalleryPage, HomePage, StandardPage

from .factories import FAKE_EMBED_HTML, add_page, all_blocks, fake_embeds, stream
from .fixtures import ExampleDataTestCase

ABOUT_URL = '/about/'
GALLERY_COUNT_KEEP = 11  # F-COMMON-002: 컬렉션 Bakeries의 이미지 11장
FOOTER_LINKS_KEEP = ['https://github.com/wagtail/wagtail', 'https://twitter.com/wagtailcms',
                     'https://wagtail.org/']  # F-COMMON-003
NOT_FOUND_KEEP = ['Page not found', 'Sorry, this page could not be found.']  # F-COMMON-005
TITLE_PREFIX_KEEP = 'Wagtail demo bakery'  # F-COMMON-006


class CommonTests(ExampleDataTestCase):
    expected_file = 'common'

    # 기능: About에 이미지 · 제목 · 본문이 나온다 · F-COMMON-001 · T-COMMON-001-FUNC-001
    def test_about_page(self):
        screen = self.screen(ABOUT_URL)  # Given: 예제 데이터 · When: About을 연다
        lines = screen.lines('main')
        self.assertEqual(lines[0], 'About')  # Then: 제목 · 이미지 · 본문
        self.assertGreater(screen.image_count('body'), 0)
        self.assertIn('Welcome to the Wagtail Demo Site!', lines)
        self.expect('about', {'lines': lines, 'images': screen.image_count('body')})

    # 기능: 갤러리에 컬렉션 Bakeries의 이미지 11장이 이미지 · 제목으로 나온다. 컬렉션이 없으면 빈 갤러리 · F-COMMON-002 · T-COMMON-002-FUNC-001~002
    def test_gallery(self):
        screen = self.screen('/gallery/')
        figures = screen.nodes('figure', 'main')
        self.assertEqual(len(figures), GALLERY_COUNT_KEEP)  # Then: 11장, 장마다 이미지가 있다
        titles = []
        for figure in figures:
            self.assertTrue(any(n.tag == 'img' for n in figure.walk()))
            titles.append(' '.join(line for line in self._lines(figure)))
        gallery = GalleryPage.objects.get()  # Given: 컬렉션을 비운다(T-COMMON-002-FUNC-002)
        gallery.collection = None
        gallery.save()
        empty = self.screen('/gallery/')
        self.assertEqual(len(empty.nodes('figure', 'main')), 0)  # Then: 그림이 하나도 없다
        self.expect('gallery', {'titles': titles, 'lines': screen.lines('main'),
                                'without_collection_lines': empty.lines('main')})

    # 기능: 푸터에 아이콘 링크 3개와 푸터 문구가 나온다 · F-COMMON-003 · T-COMMON-003-FUNC-001
    def test_footer(self):
        rows = {}
        for url in self.page_paths() + ['/search/']:  # Given: 모든 공개 페이지 + 검색 화면
            with self.subTest(url=url):
                footer = self._site_footer(self.screen(url))
                links = [[self._text(n), n.attrs['href']] for n in footer.walk() if n.tag == 'a' and 'href' in n.attrs]
                self.assertEqual([href for _, href in links][:3], FOOTER_LINKS_KEEP)  # Then: 아이콘 링크 3개가 이 순서
                rows[url] = {'links': links, 'lines': self._lines(footer)}
        self.assertTrue(rows['/']['lines'], '푸터 문구가 있다')
        self.expect('footer_by_page', rows)

    # 기능: 본문 블록 5종(제목 · 문단 · 이미지 · 인용 · 동영상)이 각자 꼴로 그려진다 · F-COMMON-004 · T-COMMON-004-FUNC-001
    # ❓ 예제 데이터에는 동영상 블록이 없다. 시험 안에서 블록 5종이 든 페이지를 만들고, 동영상은 가짜 finder로 그린다.
    @fake_embeds
    def test_body_blocks(self):
        image = Image.objects.order_by('id').first()  # Given: 블록 5종이 든 표준 페이지
        add_page(HomePage.objects.get(), StandardPage(
            title='Blocks', slug='blocks', introduction='All blocks', body=stream(*all_blocks(image.id))))
        screen = self.screen('/blocks/')  # When: 그 페이지를 연다
        main = screen.region('main')
        tags = {tag: [self._text(n) for n in screen.nodes(tag, 'main')]
                for tag in ('h2', 'h3', 'h4', 'blockquote', 'figcaption')}
        iframes = [n.attrs.get('src') for n in main.walk() if n.tag == 'iframe']
        # Then: 제목은 고른 크기로, 문단 · 그림+캡션 · 인용 · 동영상이 각자 꼴로 나온다
        self.assertIn('Heading Two', tags['h2'])
        self.assertIn('Heading Three', tags['h3'])
        self.assertIn('Heading Four', tags['h4'])
        self.assertIn('A bold paragraph.', screen.lines('main'))
        self.assertIn('Fresh loaf - Test Baker', tags['figcaption'])
        self.assertEqual(len(tags['blockquote']), 1)
        self.assertIn('Bread is life.', tags['blockquote'][0])
        self.assertIn('https://www.youtube.com/embed/SGJFWirQ3ks', iframes)
        self.assertIn('SGJFWirQ3ks', FAKE_EMBED_HTML)
        self.expect('blocks', {'lines': screen.lines('main'), 'tags': tags, 'iframes': iframes,
                               'figure_images': sum(1 for f in screen.nodes('figure', 'main')
                                                    for n in f.walk() if n.tag == 'img')})

    # 기능: 없는 주소는 「Page not found」(404)다 · F-COMMON-005 · T-COMMON-005-FUNC-001
    def test_not_found(self):
        rows = {}
        for url in ['/nope/', '/breads/no-such-bread/', '/blog/no-such-post/']:
            with self.subTest(url=url):
                screen = self.screen(url, status=404)
                lines = screen.lines('body')
                for text in NOT_FOUND_KEEP:
                    self.assertIn(text, lines)
                rows[url] = {'title': screen.title(), 'main_lines': screen.lines('main')
                             if screen.has_region('main') else lines}
        self.expect('not_found', rows)

    # 기능: 화면마다 <title>과 description이 나온다 · F-COMMON-006 · T-COMMON-006-FUNC-001
    def test_title_and_description(self):
        rows = {}
        for url in self.page_paths():
            with self.subTest(url=url):
                screen = self.screen(url)
                metas = [n.attrs.get('content') for n in screen.nodes('meta') if n.attrs.get('name') == 'description']
                self.assertTrue(screen.title().startswith(TITLE_PREFIX_KEEP))
                self.assertEqual(len(metas), 1)
                rows[url] = {'title': screen.title(), 'description': metas[0]}
        self.expect('title_description', rows)

    @staticmethod
    def _site_footer(screen):
        """사이트 푸터 = 본문 밖의 마지막 <footer>. 인용 블록(blockquote) 안의 <footer>는 뺀다."""
        return [n for n in screen.nodes('footer') if not any(
            p.tag == 'blockquote' for p in CommonTests._ancestors(n))][-1]

    @staticmethod
    def _ancestors(node):
        while node.parent is not None:
            node = node.parent
            yield node

    @staticmethod
    def _lines(node):
        from .page import node_lines
        return node_lines(node)

    @classmethod
    def _text(cls, node):
        return ' '.join(cls._lines(node))
