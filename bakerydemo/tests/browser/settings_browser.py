"""브라우저 시험용 설정 — 개발 설정 그대로, DB와 미디어만 임시 복사본을 가리킨다.

원본 bakerydemodb · bakerydemo/media/에 쓰지 않기 위해서다(썸네일이 새로 만들어져도 복사본에 생긴다).
BROWSER_DB · BROWSER_MEDIA 환경 변수는 hamburger.py가 정한다.
"""
import os

from bakerydemo.settings.dev import *  # noqa: F401,F403
from bakerydemo.settings.dev import DATABASES

DATABASES['default']['NAME'] = os.environ['BROWSER_DB']
MEDIA_ROOT = os.environ['BROWSER_MEDIA']
DEBUG_TOOLBAR_CONFIG = {'SHOW_TOOLBAR_CALLBACK': lambda request: False}  # 화면 위에 개발 도구가 끼지 않게
