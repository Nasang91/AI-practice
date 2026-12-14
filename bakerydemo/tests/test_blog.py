"""keep.md 2. 블로그 — 한 줄 = 테스트 하나. 기대값은 tests/expected/blog.json(원본 출력)."""
from bakerydemo.blog.models import BlogPage

from .compat import unpublish
from .fixtures import ExampleDataTestCase
from .page import Screen

POST = r'^/blog/(?!tags)[\w-]+/$'
TAG = r'/blog/tags/'
ORDER_KEEP = [  # keep.md 2-1 줄 끝의 값
    'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
    'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast']
TAGS_KEEP = ['yeast', 'fermentation', 'grain', 'soda', 'fire', 'sandwich', 'baking', 'dessert']  # keep.md 2-3
YEAST_KEEP = ['Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda']  # keep.md 2-3 예


class BlogTests(ExampleDataTestCase):
    expected_file = 'blog'

    def _cards(self, screen):
        return screen.link_blocks('main', POST)

    def _tag_links(self):
        return [link for link in self.screen('/blog/').links('main') if TAG in link[1]]

    # 기능: 글 목록은 date_published 내림차순이고 6편이 모두 나온다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    def test_posts_newest_first(self):
        titles = [card['lines'][0] for card in self._cards(self.screen('/blog/'))]  # When: 블로그 목록
        self.assertEqual(titles, ORDER_KEEP)  # Then: keep.md의 순서
        self.expect('post_order', titles)

    # 기능: 목록 카드마다 이미지 · 제목 · 소개(15단어) · 날짜 · 저자가 보인다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    def test_post_cards_show_image_title_intro_date_authors(self):
        cards = self._cards(self.screen('/blog/'))
        for card in cards:
            with self.subTest(post=card['href']):
                self.assertTrue(card['has_image'])
                self.assertEqual(len(card['lines']), 3, '제목 · 소개 · 「날짜 by 저자」 세 줄')
                self.assertIn(' by ', card['lines'][2])
        self.expect('post_cards', cards)

    # 기능: 목록 위 태그 목록이 나오고 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-003 · F-BLOG-004 · T-BLOG-004-FUNC-001
    # 🔶 원본 동작: 태그 화면의 글 순서는 정렬이 없어(blog/models.py:206-210) 정해져 있지 않다 → 집합(제목순)으로 지킨다
    def test_tag_list_and_filter(self):
        tag_links = self._tag_links()  # Given: 블로그 목록의 태그 링크
        self.assertEqual(sorted(text for text, _ in tag_links), sorted(TAGS_KEEP))
        result = {}
        for text, href in tag_links:  # When: 태그를 누른다(링크를 따라간다)
            with self.subTest(tag=text):
                response = self.client.get(href, follow=True)
                self.assertEqual(response.status_code, 200)
                screen = Screen(response.content.decode())
                titles = sorted(card['lines'][0] for card in self._cards(screen))
                result[text] = {'redirects': [[u, s] for u, s in response.redirect_chain],
                                'posts': titles}
        self.assertEqual(result['yeast']['posts'], sorted(YEAST_KEEP))  # Then: keep.md의 예
        self.expect('tag_links', tag_links)
        self.expect('posts_by_tag', result)

    # 기능: 태그 화면에 「Viewing all blog posts by …」 문구가 나온다 · F-BLOG-004 · T-BLOG-004-FUNC-002
    def test_tag_page_heading(self):
        headings = {}
        for tag in TAGS_KEEP:
            with self.subTest(tag=tag):
                lines = self.screen(f'/blog/tags/{tag}/').lines('main')
                found = [line for line in lines if line.startswith('Viewing all blog posts by')]
                self.assertEqual(found, [f'Viewing all blog posts by {tag}'])
                headings[tag] = found
        self.expect('tag_headings', headings)

    # 기능: 없는 태그 주소는 안내 문구와 함께 블로그 목록으로 돌려보낸다 · F-BLOG-005 · T-BLOG-005-FUNC-001
    def test_unknown_tag_redirects_with_message(self):
        response = self.client.get('/blog/tags/nope/')  # When: 없는 태그 주소
        self.assertEqual(response.status_code, 302)
        followed = self.client.get(response['Location'])  # 돌아간 화면(메시지는 한 번 보인다)
        alert = Screen(followed.content.decode()).lines('alert')
        self.assertTrue(any('There are no blog posts tagged with' in line for line in alert))
        self.expect('unknown_tag', {'status': response.status_code, 'location': response['Location'],
                                    'alert': alert})

    # 기능: 글 상세 — 큰 이미지 · 제목 · 소개 · 저자(아바타+이름) · 날짜 · 본문 · 태그 링크 · F-BLOG-006 · T-BLOG-006-FUNC-001
    def test_post_detail(self):
        detail = {}
        for card in self._cards(self.screen('/blog/')):  # Given: 목록의 6편
            with self.subTest(post=card['href']):
                screen = self.screen(card['href'])
                self.assertGreaterEqual(screen.image_count('main'), 2, '큰 이미지 + 저자 아바타')
                detail[card['href']] = {'text': screen.text('main'),
                                        'tag_links': [link for link in screen.links('main') if TAG in link[1]],
                                        'images': screen.image_count('main')}
        self.expect('post_detail', detail)


class BlogMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 블로그 기능. 기대값은 tests/expected/blog_more.json(원본 출력)."""
    expected_file = 'blog_more'

    def _state(self):
        screen = self.screen('/blog/')
        return {'titles': [card['lines'][0] for card in screen.link_blocks('main', POST)],
                'tags': [text for text, href in screen.links('main') if TAG in href]}

    def _tag_posts(self, tag):
        response = self.client.get(f'/blog/tags/{tag}/', follow=True)
        return sorted(card['lines'][0] for card in Screen(response.content.decode()).link_blocks('main', POST))

    # 기능: 글이 하나도 없으면 안내 문구가 나온다 · F-BLOG-007 · T-BLOG-007-FUNC-001
    # ❓ 예제 데이터에는 글이 있다. 시험 안에서 6편을 모두 비공개로 바꾼다.
    def test_empty_blog_message(self):
        for page in BlogPage.objects.live():  # Given: 글 6편을 모두 비공개로
            page.unpublish()
        lines = self.screen('/blog/').lines('main')  # When: 블로그 목록
        self.assertTrue(any(line.startswith('Oh, snap.') for line in lines))  # Then: 안내 문구
        self.assertEqual(self._state()['titles'], [])
        self.expect('empty', lines)

    # 기능: 비공개(draft) 글은 목록 · 태그에 안 나온다 · F-BLOG-008 · T-BLOG-008-FUNC-001
    def test_draft_post_hidden(self):
        before = self._state()
        unpublish('/blog/wild-yeast/')  # Given: Tracking Wild Yeast를 비공개로
        after = self._state()
        yeast = self._tag_posts('yeast')
        # Then: 목록 5편, yeast 태그 화면에서도 빠진다
        self.assertEqual(len(after['titles']), 5)
        self.assertNotIn('Tracking Wild Yeast', after['titles'] + yeast)
        self.assertEqual(self.client.get('/blog/wild-yeast/').status_code, 404)
        self.expect('draft', {'before': before, 'after': after, 'yeast_after': yeast})

    # 기능: 글의 태그 ↔ 목록의 태그 칸 ↔ 태그 화면 · F-BLOG-009 · T-BLOG-009-INT-001
    def test_new_tag_flows_to_list_and_tag_page(self):
        post = BlogPage.objects.get(slug='bread-circuses')  # Given: 글에 새 태그 crust를 더한다
        post.tags.add('crust')
        post.save()
        state = self._state()  # When: 목록과 태그 화면을 연다
        crust = self._tag_posts('crust')
        # Then: 목록 위 태그에 crust가 보이고, crust 화면에는 그 글만 나온다
        self.assertIn('crust', state['tags'])
        self.assertEqual(crust, ['Bread and Circuses'])
        self.expect('new_tag', {'tags': state['tags'], 'crust_posts': crust,
                                'detail_tags': [link for link in self.screen('/blog/bread-circuses/').links('main')
                                                if TAG in link[1]]})
