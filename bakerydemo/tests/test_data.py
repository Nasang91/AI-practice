"""keep.md 8. 데이터 — 한 줄 = 테스트 하나. 기대값은 tests/expected/data.json(원본 출력).

데이터는 유저 쪽 창구(API · 화면)로 읽는다. 저장된 행 수(문의 기록 · 태그)만 DB에서 센다.
"""
from collections import Counter

from django.conf import settings
from django.core.files.storage import default_storage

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
