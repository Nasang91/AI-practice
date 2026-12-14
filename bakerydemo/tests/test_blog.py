"""keep.md 2. 블로그 — 한 줄 = 테스트 하나. 기대값은 tests/expected/blog.json(원본 출력)."""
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
