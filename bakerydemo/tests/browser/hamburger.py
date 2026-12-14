"""keep.md 1-4 ☰ 단추 — 브라우저에서 실제로 눌러 본다.

실행(프로젝트 폴더에서): .venv-browser/bin/python -I bakerydemo/tests/browser/hamburger.py
- .venv-browser: playwright 1.61.0만 든 별도 가상환경(키트 Python 3.12). Chromium은 이 판에 맞는 캐시 빌드(1228)를 쓴다.
- 서버: 앱의 가상환경(.venv)으로 127.0.0.1:8041에 잠깐 띄운다. DB · 미디어는 임시 복사본(settings_browser.py).
- manage.py test 에는 잡히지 않는다(파일 이름이 test*.py가 아니다) — .venv에는 playwright가 없다.
- 업그레이드 뒤에는 APP_PYTHON만 새 가상환경으로 바꿔 같은 시험을 돌린다.
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]  # 프로젝트 폴더(manage.py가 있는 곳)
APP_PYTHON = os.environ.get('APP_PYTHON', str(ROOT / '.venv' / 'bin' / 'python'))
PORT = 8041
BASE = f'http://127.0.0.1:{PORT}'
MENU_KEEP = ['Breads', 'Locations', 'Blog', 'Gallery', 'Contact Us', 'About']  # keep.md 1-2
NARROW = {'width': 375, 'height': 800}  # 좁은 화면(휴대폰 폭)
WIDE = {'width': 1280, 'height': 800}


def _wait_port(port, seconds=30):
    end = time.time() + seconds
    while time.time() < end:
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', port)) == 0:
                return
        time.sleep(0.3)
    raise RuntimeError(f'서버가 {port}에서 뜨지 않았다')


class HamburgerBrowserTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='bakery-browser-')
        shutil.copy2(ROOT / 'bakerydemodb', Path(cls.tmp) / 'db.sqlite3')  # 원본은 읽기만
        shutil.copytree(ROOT / 'bakerydemo' / 'media', Path(cls.tmp) / 'media')
        env = dict(os.environ, BROWSER_DB=str(Path(cls.tmp) / 'db.sqlite3'),
                   BROWSER_MEDIA=str(Path(cls.tmp) / 'media'),
                   DJANGO_SETTINGS_MODULE='bakerydemo.tests.browser.settings_browser')
        cls.server = subprocess.Popen(
            [APP_PYTHON, 'manage.py', 'runserver', f'127.0.0.1:{PORT}', '--noreload'],
            cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            _wait_port(PORT)
            cls.pw = sync_playwright().start()
            cls.browser = cls.pw.chromium.launch()
        except Exception:
            cls._stop()
            raise

    @classmethod
    def _stop(cls):
        cls.server.terminate()
        cls.server.wait(timeout=10)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls._stop()

    def _open(self, viewport):
        page = self.browser.new_page(viewport=viewport)
        self.addCleanup(page.close)
        page.goto(BASE + '/')
        return page

    def _menu_links(self, page):
        # 링크의 role(지금은 menuitem)에 기대지 않고 「메뉴 영역 안의 링크」로 찾는다
        return page.get_by_role('navigation', name='Primary site navigation').locator('a[href]')

    # 기능: 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고 다시 누르면 닫힌다 · F-MENU-003 · T-MENU-003-FUNC-002
    def test_narrow_toggle_opens_and_closes_menu(self):
        page = self._open(NARROW)  # Given: 좁은 화면의 홈
        button = page.get_by_role('button', name='Mobile menu')
        links = self._menu_links(page)
        expect(button).to_be_visible()
        expect(links.first).to_be_hidden()  # 처음에는 메뉴가 접혀 있다
        button.click()  # When: ☰를 누른다
        for name in MENU_KEEP:  # Then: 메뉴 6개가 보인다
            expect(links.filter(has_text=name).first).to_be_visible()
        # 글자 자체로 견준다(화면에는 CSS가 대문자로 보여 준다 — BREADS …)
        self.assertEqual([t.strip() for t in links.all_text_contents()], MENU_KEEP)
        page.wait_for_timeout(600)  # Bootstrap collapse 애니메이션(0.35초)이 끝난 뒤
        button.click()  # When: 다시 누른다
        expect(links.first).to_be_hidden()  # Then: 접힌다

    # 기능: 넓은 화면에서는 ☰ 없이 메뉴가 바로 보인다 · F-MENU-003 · T-MENU-003-FUNC-003
    def test_wide_screen_shows_menu_without_button(self):
        page = self._open(WIDE)
        expect(page.get_by_role('button', name='Mobile menu')).to_be_hidden()
        for name in MENU_KEEP:
            expect(self._menu_links(page).filter(has_text=name).first).to_be_visible()


if __name__ == '__main__':
    unittest.main(verbosity=2)
