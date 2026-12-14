"""공통 환경: 원본 서버와 같은 예제 데이터 · 임시 미디어 폴더 · 고정 시각."""
import contextlib
import datetime as _dt
import io
import shutil
import tempfile
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

from .compat import live_page_paths
from .expected import ExpectedMixin
from .page import Screen

# 시각에 따라 바뀌는 값(매장 영업 상태)은 이 시각으로 고정한다: 2026-12-14 월요일 10:00
FIXED_NOW = _dt.datetime(2026, 12, 14, 10, 0)


def _frozen_datetime(when):
    class Frozen(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return when if tz is None else when.replace(tzinfo=tz)
    return Frozen


@contextlib.contextmanager
def frozen_now(when):
    """매장 모델이 읽는 지금 시각을 when으로 고정한다(locations/models.py의 datetime.now())."""
    import bakerydemo.locations.models as location_models
    with mock.patch.object(location_models, 'datetime', _frozen_datetime(when)):
        yield


class ExampleDataTestCase(ExpectedMixin, TestCase):
    """테스트 DB에 원본 서버와 같은 예제 데이터를 넣는다.

    원본 서버의 DB를 만든 명령(load_initial_data — 예제 fixture + 미디어 복사 + 색인)을 그대로 돌린다.
    미디어는 클래스마다 새 임시 폴더로 보내 원본 bakerydemo/media/를 건드리지 않는다.
    """

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-test-media-')
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cache.clear()
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data', verbosity=0)
        cache.clear()

    def setUp(self):
        super().setUp()
        clock = frozen_now(FIXED_NOW)
        clock.__enter__()
        self.addCleanup(clock.__exit__, None, None, None)

    # 도우미 ---------------------------------------------------------------
    def screen(self, url, data=None, status=200):
        response = self.client.get(url, data or {})
        self.assertEqual(response.status_code, status, f'{url} 응답 {response.status_code}')
        return Screen(response.content.decode())

    def api(self, url):
        response = self.client.get(url)
        return response.status_code, response.json()

    def page_paths(self):
        return live_page_paths()
