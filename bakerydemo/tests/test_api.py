"""keep.md 7. 외부 연동 API — 한 줄 = 테스트 하나. 기대값은 tests/expected/api.json(원본 출력)."""
import re
from urllib.parse import urlsplit

from .fixtures import ExampleDataTestCase

TOTAL_KEEP = 30  # keep.md 7-1
ITEM_KEYS_KEEP = ['id', 'meta', 'title']  # keep.md 7-1
META_KEYS_KEEP = ['detail_url', 'first_published_at', 'html_url', 'locale', 'slug', 'type']  # keep.md 7-1
TYPES_KEEP = ['base.HomePage', 'blog.BlogPage']  # keep.md 7-2 「특히 meta.type」의 예
FIELDS_ROWS = [  # keep.md 7-4: fields= 요청은 지금 400
    ('T-API-005-FUNC-001', '/api/v2/pages/?fields=date_published'),
    ('T-API-005-FUNC-002', '/api/v2/pages/?type=blog.BlogPage&fields=date_published'),
    ('T-API-005-FUNC-003', '/api/v2/pages/?fields=body'),
]


class ApiTests(ExampleDataTestCase):
    expected_file = 'api'

    def _all_items(self):
        items, offset = [], 0
        while True:
            status, data = self.api(f'/api/v2/pages/?limit=20&offset={offset}')
            self.assertEqual(status, 200)
            items += data['items']
            offset += 20
            if offset >= data['meta']['total_count']:
                return data['meta']['total_count'], items

    # 기능: /api/v2/pages/가 200이고 total_count 30, 항목은 id · meta(6키) · title · F-API-001 · T-API-001-FUNC-001
    def test_pages_list_shape(self):
        status, data = self.api('/api/v2/pages/')
        self.assertEqual(status, 200)
        self.assertEqual(data['meta']['total_count'], TOTAL_KEEP)
        item_keys = sorted({key for item in data['items'] for key in item})
        meta_keys = sorted({key for item in data['items'] for key in item['meta']})
        self.assertEqual(item_keys, ITEM_KEYS_KEEP)
        self.assertEqual(meta_keys, META_KEYS_KEEP)
        self.expect('list_shape', {'status': status, 'meta': data['meta'], 'item_keys': item_keys,
                                   'meta_keys': meta_keys, 'first_page_count': len(data['items'])})

    # 기능: 항목 이름과 값이 업그레이드 전후에 같다(전체 응답) · F-API-001 · T-API-001-FUNC-002
    def test_pages_full_response_unchanged(self):
        total, items = self._all_items()
        types = {item['meta']['type'] for item in items}
        for name in TYPES_KEEP:
            self.assertIn(name, types)
        self.expect('all_items', {'total_count': total, 'items': items})

    # 기능: /api/v2/pages/<id>/ 상세가 열린다 · F-API-004 · T-API-004-FUNC-001
    def test_page_detail_opens(self):
        _, items = self._all_items()
        details = {}
        for item in items:
            with self.subTest(id=item['id']):
                status, data = self.api(f"/api/v2/pages/{item['id']}/")
                self.assertEqual(status, 200)
                self.assertEqual(data['title'], item['title'])
                details[str(item['id'])] = data
        self.expect('details', details)

    # 기능: api_fields가 없어 fields= 요청은 지금도 400이다 · F-API-005 · T-API-005-FUNC-001~003
    def test_fields_param_is_400(self):
        rows = {}
        for test_id, url in FIELDS_ROWS:
            with self.subTest(test_id=test_id):
                status, data = self.api(url)
                self.assertEqual(status, 400)
                rows[test_id] = {'url': url, 'status': status, 'body': data}
        self.expect('fields_400', rows)


FILTER_ROWS = [  # F-API-002: (시험 ID, 주소, 기대 total_count). search는 원본 Bagel 버그가 섞이는 bread 대신 yeast
    ('T-API-002-FUNC-001', '/api/v2/pages/?type=blog.BlogPage', 6),
    ('T-API-002-FUNC-002', '/api/v2/pages/?slug=anpan', 1),
    ('T-API-002-FUNC-003', '/api/v2/pages/?search=yeast', None),
    ('T-API-002-FUNC-004', '/api/v2/pages/?order=title&limit=2', 30),
    ('T-API-002-FUNC-005', '/api/v2/pages/?type=breads.BreadPage&order=-title&limit=3', 11),
]
LIMIT_ROWS = [  # F-API-003: (시험 ID, 주소, 상태, 항목 수)
    ('T-API-003-FUNC-001', '/api/v2/pages/?limit=20&offset=20', 200, 10),
    ('T-API-003-FUNC-002', '/api/v2/pages/?limit=20', 200, 20),
    ('T-API-003-FUNC-003', '/api/v2/pages/?limit=21', 400, None),
    ('T-API-003-FUNC-004', '/api/v2/pages/?limit=1000', 400, None),
    ('T-API-003-FUNC-005', '/api/v2/pages/?offset=30', 200, 0),
]
BASE_URL_KEEP = 'http://127.0.0.1:8000'  # F-API-006: Site 레코드 127.0.0.1:8000
IMAGES_KEEP = 37  # F-API-007
SITEMAP_URLS_KEEP = 30  # F-API-009


class ApiMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 API 기능. 기대값은 tests/expected/api_more.json(원본 출력)."""
    expected_file = 'api_more'

    # 기능: 거르기 · 정렬 · 검색이 동작한다 · F-API-002 · T-API-002-FUNC-001~005
    def test_filter_order_search(self):
        rows = {}
        for test_id, url, total in FILTER_ROWS:
            with self.subTest(test_id=test_id):
                status, data = self.api(url)
                self.assertEqual(status, 200)
                if total is not None:
                    self.assertEqual(data['meta']['total_count'], total)
                rows[test_id] = {'url': url, 'total': data['meta']['total_count'],
                                 'items': [[item['title'], item['meta']['type']] for item in data['items']]}
        self.assertIn('Tracking Wild Yeast', [title for title, _ in rows['T-API-002-FUNC-003']['items']])
        self.expect('filters', rows)

    # 기능: 쪽 나눔 — 한 번에 20개까지, offset으로 이어 받는다 · F-API-003 · T-API-003-FUNC-001~005
    def test_limit_and_offset(self):
        rows = {}
        for test_id, url, status_keep, count in LIMIT_ROWS:
            with self.subTest(test_id=test_id):
                status, data = self.api(url)
                self.assertEqual(status, status_keep)
                if count is not None:
                    self.assertEqual(len(data['items']), count)
                rows[test_id] = {'url': url, 'status': status, 'body': data if status != 200 else
                                 {'total': data['meta']['total_count'], 'ids': [item['id'] for item in data['items']]}}
        self.expect('limits', rows)

    # 기능: meta.detail_url · html_url의 주소 머리는 Site 레코드(127.0.0.1:8000)를 따른다 · F-API-006 · T-API-006-FUNC-001
    def test_urls_follow_site_record(self):
        _, data = self.api('/api/v2/pages/?limit=20')
        for item in data['items']:
            with self.subTest(id=item['id']):
                self.assertTrue(item['meta']['detail_url'].startswith(f"{BASE_URL_KEEP}/api/v2/pages/{item['id']}/"))
                self.assertTrue(item['meta']['html_url'].startswith(BASE_URL_KEEP))
        self.expect('urls', [[item['meta']['detail_url'], item['meta']['html_url']] for item in data['items']])

    # 기능: /api/v2/images/가 목록(37) · 상세(width · height · download_url)를 돌려준다 · F-API-007 · T-API-007-FUNC-001~002
    def test_images_endpoint(self):
        status, data = self.api('/api/v2/images/?limit=20')
        self.assertEqual(status, 200)
        self.assertEqual(data['meta']['total_count'], IMAGES_KEEP)
        first = data['items'][0]
        status, detail = self.api(f"/api/v2/images/{first['id']}/")
        self.assertEqual(status, 200)
        for key in ('width', 'height'):
            self.assertIn(key, detail)
        self.assertIn('/media/original_images/', detail['meta']['download_url'])
        self.expect('images', {'list_meta': data['meta'], 'list_first_page': data['items'], 'detail': detail})

    # 기능: /api/v2/documents/가 열리고 지금은 비어 있다 · F-API-008 · T-API-008-FUNC-001
    def test_documents_endpoint_empty(self):
        status, data = self.api('/api/v2/documents/')
        self.assertEqual(status, 200)
        self.assertEqual(data['meta']['total_count'], 0)
        self.expect('documents', {'status': status, 'body': data})

    # 기능: /sitemap.xml에 페이지 30개의 주소가 들어 있다 · F-API-009 · T-API-009-FUNC-001
    def test_sitemap(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response['Content-Type'].startswith('application/xml'))
        body = response.content.decode()
        locs = re.findall(r'<loc>([^<]+)</loc>', body)
        self.assertEqual(len(locs), SITEMAP_URLS_KEEP)
        self.expect('sitemap', {'locs': locs, 'lastmods': re.findall(r'<lastmod>([^<]+)</lastmod>', body)})

    # 기능: API ↔ 화면 — 항목의 html_url이 실제 화면(200)으로 열리고, total_count = 공개 페이지 수 · F-API-010 · T-API-010-INT-001
    def test_html_urls_open(self):
        opened, offset = {}, 0
        while True:
            _, data = self.api(f'/api/v2/pages/?limit=20&offset={offset}')
            for item in data['items']:
                path = urlsplit(item['meta']['html_url']).path
                with self.subTest(path=path):
                    self.assertEqual(self.client.get(path).status_code, 200)
                    opened[str(item['id'])] = path
            offset += 20
            if offset >= data['meta']['total_count']:
                break
        self.assertEqual(data['meta']['total_count'], len(self.page_paths()))
        self.assertEqual(sorted(opened.values()), sorted(self.page_paths()))
        self.expect('html_urls', opened)
