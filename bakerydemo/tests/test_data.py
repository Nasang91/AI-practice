"""keep.md 8. 데이터 — 한 줄 = 테스트 하나. 기대값은 tests/expected/data.json(원본 출력).

데이터는 유저 쪽 창구(API · 화면)로 읽는다. 저장된 행 수(문의 기록 · 태그)만 DB에서 센다.
"""
from collections import Counter

from django.conf import settings
from django.core.files.storage import default_storage

from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage
from bakerydemo.locations.models import LocationPage

from .compat import FormSubmission, Tag
from .fixtures import ExampleDataTestCase

COMPOSITION_KEEP = {  # keep.md 8-1: 홈 1 · 빵 목록 1 + 빵 11 · 매장 목록 1 + 매장 6 · 블로그 목록 1 + 글 6 · 갤러리 · 문의 · About 각 1
    'base.HomePage': 1, 'breads.BreadsIndexPage': 1, 'breads.BreadPage': 11,
    'locations.LocationsIndexPage': 1, 'locations.LocationPage': 6, 'blog.BlogIndexPage': 1,
    'blog.BlogPage': 6, 'base.GalleryPage': 1, 'base.FormPage': 1, 'base.StandardPage': 1}
PAGES_KEEP = 30  # keep.md 8-1
IMAGES_KEEP = 37  # keep.md 8-2
URLS_KEEP = ['/blog/wild-yeast/', '/breads/anpan/', '/locations/reykjavik/']  # keep.md 8-3 예
SUBMISSIONS_KEEP, TAGS_KEEP = 1, 13  # keep.md 8-4


class DataTests(ExampleDataTestCase):
    expected_file = 'data'

    def _all(self, endpoint):
        items, offset = [], 0
        while True:
            status, data = self.api(f'/api/v2/{endpoint}/?limit=20&offset={offset}')
            self.assertEqual(status, 200)
            items += data['items']
            offset += 20
            if offset >= data['meta']['total_count']:
                return data['meta']['total_count'], items

    # 기능: 페이지 30개(루트 제외)가 그대로다 — 종류별 구성 · F-DATA-001 · T-DATA-001-FUNC-001
    def test_thirty_pages_by_type(self):
        total, items = self._all('pages')
        composition = dict(sorted(Counter(item['meta']['type'] for item in items).items()))
        self.assertEqual(total, PAGES_KEEP)
        self.assertEqual(composition, dict(sorted(COMPOSITION_KEEP.items())))
        self.expect('composition', {'total': total, 'by_type': composition,
                                    'titles': sorted([item['meta']['type'], item['title']] for item in items)})

    # 기능: 이미지 37개가 그대로다(파일 포함) · F-DATA-002 · T-DATA-002-FUNC-001
    def test_thirty_seven_images_with_files(self):
        total, items = self._all('images')
        self.assertEqual(total, IMAGES_KEEP)
        images = []
        for item in items:
            url = item['meta']['download_url']
            with self.subTest(image=item['title']):
                self.assertTrue(default_storage.exists(url.replace(settings.MEDIA_URL, '', 1)), f'{url} 파일이 없다')
            images.append([item['id'], item['title'], url])
        self.expect('images', {'total': total, 'items': sorted(images)})

    # 기능: 페이지 주소(url_path)와 slug가 바뀌지 않는다 · F-DATA-001 · T-DATA-001-FUNC-002
    def test_page_urls_and_slugs_unchanged(self):
        _, items = self._all('pages')
        paths = sorted([item['meta']['slug'], '/' + item['meta']['html_url'].split('/', 3)[3]] for item in items)
        for url in URLS_KEEP:
            self.assertIn(url, [path for _, path in paths])
            self.assertEqual(self.client.get(url).status_code, 200)
        self.expect('slugs_and_paths', paths)

    # 기능: 문의 제출 기록 1건, 태그 13개, 푸터 문구가 남아 있다 · F-DATA-006 · T-DATA-006-FUNC-001
    def test_submission_tags_footer(self):
        submissions, tags = FormSubmission.objects.count(), Tag.objects.count()
        footer = self.screen('/').lines('footer')
        self.assertEqual(submissions, SUBMISSIONS_KEEP)
        self.assertEqual(tags, TAGS_KEEP)
        self.assertTrue(footer, '푸터 문구')
        self.expect('counts_and_footer', {'submissions': submissions, 'tags': tags,
                                          'tag_names': sorted(Tag.objects.values_list('name', flat=True)),
                                          'footer_lines': footer})


POSTS_KEEP = {  # F-DATA-003 · 체크리스트 0절: 제목 → (날짜, 태그, 저자)
    'The Great Icelandic Baking Show': ('2019-03-21', ['fermentation', 'grain'], ["Lightnin' Hopkins"]),
    'Tracking Wild Yeast': ('2019-01-12', ['fermentation', 'yeast'], ['Roberta Johnson']),
}
ANPAN_KEEP = ('Japan', 'Sweet bun')  # F-DATA-004 · 체크리스트 0절 예
LOCATIONS_KEEP, HOURS_PER_LOCATION_KEEP = 6, 7  # F-DATA-005: 매장 6 × 7행
REYKJAVIK_SUNDAY_KEEP = ('SUN', None, None, True)  # F-DATA-005 · 체크리스트 0절: 일요일 휴무, 시각 없음


class DataMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 데이터 기능 — 저장된 행을 읽는다. 기대값은 tests/expected/data_more.json(원본 출력)."""
    expected_file = 'data_more'

    # 기능: 블로그 글의 태그 · 저자 · 날짜가 그대로다 · F-DATA-003 · T-DATA-003-FUNC-001
    def test_blog_tags_authors_dates(self):
        rows = {}
        for post in BlogPage.objects.order_by('path'):
            rows[post.title] = (str(post.date_published), sorted(post.tags.names()),
                                [f'{r.people.first_name} {r.people.last_name}'
                                 for r in post.blog_person_relationship.order_by('sort_order')])
        for title, keep in POSTS_KEEP.items():
            with self.subTest(post=title):
                self.assertEqual((rows[title][0], rows[title][1]), keep[:2])
                self.assertEqual(sorted(rows[title][2]), keep[2])
        self.assertEqual(len(rows), 6)
        self.expect('posts', rows)

    # 기능: 빵의 원산지 · 종류 · 재료가 그대로다 · F-DATA-004 · T-DATA-004-FUNC-001
    def test_bread_origin_type_ingredients(self):
        rows = {bread.title: (bread.origin.title if bread.origin else None,
                              bread.bread_type.title if bread.bread_type else None,
                              sorted(bread.ingredients.values_list('name', flat=True)))
                for bread in BreadPage.objects.order_by('path')}
        self.assertEqual(rows['Anpan'][:2], ANPAN_KEEP)
        self.assertEqual(len(rows), 11)
        self.expect('breads', rows)

    # 기능: 매장의 주소 · 좌표 · 영업시간이 그대로다 · F-DATA-005 · T-DATA-005-FUNC-001
    def test_location_address_coords_hours(self):
        rows = {}
        for location in LocationPage.objects.order_by('path'):
            hours = [(h.day, h.opening_time.strftime('%H:%M') if h.opening_time else None,
                      h.closing_time.strftime('%H:%M') if h.closing_time else None, h.closed)
                     for h in location.hours_of_operation.order_by('sort_order')]
            with self.subTest(location=location.title):
                self.assertEqual(len(hours), HOURS_PER_LOCATION_KEEP)
            rows[location.title] = {'address': location.address, 'lat_long': location.lat_long, 'hours': hours}
        self.assertEqual(len(rows), LOCATIONS_KEEP)
        self.assertIn(REYKJAVIK_SUNDAY_KEEP, [tuple(h) for h in rows['Reykjavik']['hours']])
        self.expect('locations', rows)
