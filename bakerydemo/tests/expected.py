"""기대값 저장소 — 기대값은 원본(legacy-start · .venv)이 낸 출력에서 한 번만 뜬다.

- 보통 실행: tests/expected/<이름>.json을 읽어 지금 출력과 견준다.
- 기록 실행(한 번만): RECORD_EXPECTED=1 .venv/bin/python manage.py test bakerydemo.tests
  · Wagtail 2.16.3 · Django 4.0.10(원본 판)이 아니면 거부한다.
  · 그 json 파일이 실행 전부터 있으면 거부한다(덮어쓰지 않는다).
"""
import json
import os
from pathlib import Path

DIR = Path(__file__).resolve().parent / 'expected'
RECORD = os.environ.get('RECORD_EXPECTED') == '1'
_PRESENT_AT_START = {p.stem for p in DIR.glob('*.json')}
_cache = {}


def _plain(value):
    return json.loads(json.dumps(value, ensure_ascii=False))


def _check_original_versions():
    import django
    import wagtail
    if wagtail.__version__ != '2.16.3' or django.get_version() != '4.0.10':
        raise RuntimeError(
            f'기록은 원본 판에서만 한다 — 지금 wagtail {wagtail.__version__} · Django {django.get_version()}')


def _record(name, key, value):
    _check_original_versions()
    if name in _PRESENT_AT_START:
        raise RuntimeError(f'expected/{name}.json이 이미 있다 — 기대값은 한 번만 뜬다(덮어쓰지 않음)')
    path = DIR / f'{name}.json'
    data = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    data[key] = _plain(value)
    DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def load(name):
    if name not in _cache:
        path = DIR / f'{name}.json'
        _cache[name] = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    return _cache[name]


class ExpectedMixin:
    expected_file = None  # 하위 클래스가 정한다: 'menu' · 'blog' …

    def expect(self, key, actual):
        """원본이 낸 값과 같아야 한다. 기록 실행이면 값을 적기만 한다."""
        if RECORD:
            _record(self.expected_file, key, actual)
            return
        data = load(self.expected_file)
        if key not in data:
            self.fail(f'tests/expected/{self.expected_file}.json에 「{key}」가 없다 — 원본에서 뜬 값이 없다')
        self.assertEqual(_plain(actual), data[key], f'원본과 다르다: {self.expected_file}.json 「{key}」')
