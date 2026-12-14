"""keep.md 4. 매장 — 한 줄 = 테스트 하나. 기대값은 tests/expected/location.json(원본 출력).

시각에 따라 바뀌는 값(영업 상태)은 fixtures.FIXED_NOW(2026-12-14 월 10:00)로 고정하고,
영업 상태 테스트만 행마다 시각을 바꿔 고정한다.
"""
import datetime as dt
import re

from .fixtures import ExampleDataTestCase, frozen_now
from .page import node_lines

LOCATION = r'^/locations/[\w-]+/$'
NAMES_KEEP = ['Akranes', 'Hof', 'Höfn', 'Reykjavik', 'Selfoss', 'Vik']  # keep.md 4-1
MAP_KEEP = 'https://google.com/maps/?q='  # keep.md 4-1
OPEN_KEEP = 'This location is currently open'  # keep.md 4-3
CLOSED_KEEP = 'Sorry, this location is currently closed'  # keep.md 4-3
STATUS_ROWS = [  # (테스트 ID, 매장 주소, 고정 시각) — 경계 · 직전 · 직후 · 휴무일
    ('T-LOCATION-003-FUNC-001', '/locations/reykjavik/', dt.datetime(2026, 12, 14, 10, 0)),   # 월 영업 중
    ('T-LOCATION-003-FUNC-002', '/locations/reykjavik/', dt.datetime(2026, 12, 14, 8, 59)),   # 여는 시각 직전
    ('T-LOCATION-003-FUNC-003', '/locations/reykjavik/', dt.datetime(2026, 12, 14, 9, 0)),    # 여는 시각 정각
    ('T-LOCATION-003-FUNC-004', '/locations/reykjavik/', dt.datetime(2026, 12, 14, 18, 0)),   # 닫는 시각 정각
    ('T-LOCATION-003-FUNC-005', '/locations/reykjavik/', dt.datetime(2026, 12, 14, 18, 1)),   # 닫는 시각 직후
    ('T-LOCATION-003-FUNC-006', '/locations/reykjavik/', dt.datetime(2026, 12, 20, 12, 0)),   # 일요일 휴무
    ('T-LOCATION-003-FUNC-007', '/locations/wellington/', dt.datetime(2026, 12, 15, 12, 0)),  # Selfoss 화요일 휴무
    ('T-LOCATION-003-FUNC-008', '/locations/new-york/', dt.datetime(2026, 12, 19, 12, 0)),    # Hof 토요일 휴무
    ('T-LOCATION-003-FUNC-009', '/locations/london/', dt.datetime(2026, 12, 18, 12, 0)),      # Vik 금요일 휴무
]


def _after(lines, heading, stop=None):
    start = lines.index(heading) + 1
    end = lines.index(stop, start) if stop and stop in lines[start:] else len(lines)
    return lines[start:end]


class LocationTests(ExampleDataTestCase):
    expected_file = 'location'

    def _detail_urls(self):
        return [card['href'] for card in self.screen('/locations/').link_blocks('main', LOCATION)]

    # 기능: 목록은 이름순이고 매장 6곳이 주소와 Map 링크와 함께 나온다 · F-LOCATION-001 · T-LOCATION-001-FUNC-001
    def test_list_by_name_with_address_and_map_link(self):
        screen = self.screen('/locations/')
        names = [card['lines'][0] for card in screen.link_blocks('main', LOCATION)]
        maps = [href for text, href in screen.links('main') if text == 'Map']
        self.assertEqual(names, NAMES_KEEP)
        self.assertEqual(len(maps), len(NAMES_KEEP))
        for href in maps:
            with self.subTest(map=href):
                self.assertTrue(href.startswith(MAP_KEEP))
        self.expect('list_lines', screen.lines('main'))
        self.expect('list_links', screen.links('main'))

    # 기능: 상세 화면에 영업시간(요일 · 여는 시각 – 닫는 시각, 휴무면 Closed)이 보인다 · F-LOCATION-002 · T-LOCATION-002-FUNC-001
    def test_opening_hours(self):
        hours = {}
        for url in self._detail_urls():
            with self.subTest(location=url):
                rows = _after(self.screen(url).lines('main'), 'Opening hours', 'Address')
                self.assertEqual(len(rows), 7, '요일 7줄')
                hours[url] = rows
        self.assertIn('SUN: Closed', hours['/locations/reykjavik/'])
        self.expect('hours', hours)

    # 기능: 영업 상태 문구가 지금 시각 기준으로 나온다 · F-LOCATION-003 · T-LOCATION-003-FUNC-001~009
    def test_open_status_at_fixed_times(self):
        statuses = {}
        for test_id, url, when in STATUS_ROWS:
            with self.subTest(test_id=test_id, at=when.isoformat()):
                with frozen_now(when):  # Given: 시각을 고정한다 · When: 상세를 연다
                    lines = self.screen(url).lines('main')
                found = [line for line in lines if line in (OPEN_KEEP, CLOSED_KEEP)]
                self.assertEqual(len(found), 1)  # Then: 두 문구 중 하나만
                statuses[test_id] = found[0]
        self.expect('status_by_row', statuses)

    # 기능: 주소와 Google 지도(위도 · 경도 · 마커)가 나온다 · F-LOCATION-004 · T-LOCATION-004-FUNC-001
    # ❓ 지도 그림은 외부(Google)가 그린다. 여기서는 주소 글과, 지도에 넘기는 좌표 · 마커 제목 · 스크립트 주소를 본다.
    def test_address_and_map(self):
        result = {}
        for url in self._detail_urls():
            with self.subTest(location=url):
                screen = self.screen(url)
                address = [line for node in screen.nodes('address', 'main') for line in node_lines(node)]
                script = '\n'.join(screen.inline_scripts())
                map_src = [src for src in screen.script_srcs() if 'maps.googleapis.com' in src]
                self.assertTrue(address)
                self.assertEqual(len(map_src), 1)
                result[url] = {'address': address,
                               'lat': re.findall(r'lat:\s*([-\d.]+)', script),
                               'lng': re.findall(r'lng:\s*([-\d.]+)', script),
                               'marker_title': re.findall(r"title:\s*'([^']*)'", script),
                               'map_script': map_src}
        self.expect('address_and_map', result)
