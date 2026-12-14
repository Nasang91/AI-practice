"""keep.md 7. 외부 연동 API — 한 줄 = 테스트 하나. 기대값은 tests/expected/api.json(원본 출력)."""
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
