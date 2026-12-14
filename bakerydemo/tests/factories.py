"""시험 데이터 Factory — 예제 데이터에 없는 상태(빈 블로그 · 본문 블록 5종 · 드롭다운 등)를 만든다.

모두 시험 안에서만 만들고 TestCase가 롤백한다. 판마다 다른 것은 compat.py에서 가져온다.
"""
import json

from django.test import override_settings

from .compat import Page

# 동영상(embed) 블록은 원래 외부(oEmbed)에 묻는다. 시험은 네트워크를 쓰지 않도록 이 finder로 바꾼다.
FAKE_EMBED_URL = 'https://www.youtube.com/watch?v=SGJFWirQ3ks'
FAKE_EMBED_HTML = '<iframe title="Fake video" src="https://www.youtube.com/embed/SGJFWirQ3ks"></iframe>'


class FakeEmbedFinder:
    """wagtail.embeds의 finder 꼴(accept · find_embed)만 갖춘 가짜. 어느 판이든 같은 값을 돌려준다."""

    def __init__(self, **options):
        pass

    def accept(self, url):
        return url == FAKE_EMBED_URL

    def find_embed(self, url, max_width=None, max_height=None, **kwargs):
        return {'title': 'Fake video', 'author_name': '', 'provider_name': 'YouTube', 'type': 'video',
                'thumbnail_url': '', 'width': 480, 'height': 270, 'html': FAKE_EMBED_HTML}


fake_embeds = override_settings(
    WAGTAILEMBEDS_FINDERS=[{'class': 'bakerydemo.tests.factories.FakeEmbedFinder'}])


def stream(*blocks):
    """StreamField 값(JSON 문자열) — 두 판이 모두 읽는 꼴. blocks: (type, value) 쌍."""
    return json.dumps([{'type': kind, 'value': value} for kind, value in blocks])


ALL_BLOCKS = [  # 본문 블록 5종(base/blocks.py BaseStreamBlock) — 제목 크기 3가지 포함
    ('heading_block', {'heading_text': 'Heading Two', 'size': 'h2'}),
    ('heading_block', {'heading_text': 'Heading Three', 'size': 'h3'}),
    ('heading_block', {'heading_text': 'Heading Four', 'size': 'h4'}),
    ('paragraph_block', '<p>A <b>bold</b> paragraph.</p>'),
    ('image_block', {'image': None, 'caption': 'Fresh loaf', 'attribution': 'Test Baker'}),  # image는 부를 때 채운다
    ('block_quote', {'text': 'Bread is life.', 'attribute_name': 'Mary Berry'}),
    ('embed_block', FAKE_EMBED_URL),
]


def all_blocks(image_id):
    return [(kind, dict(value, image=image_id) if kind == 'image_block' else value) for kind, value in ALL_BLOCKS]


def add_page(parent, page):
    """parent 아래에 page를 공개 상태로 붙인다."""
    parent = Page.objects.get(pk=parent.pk).specific
    parent.add_child(instance=page)
    return page


def publish(page):
    """편집자가 고쳐서 「게시」한 것과 같게 리비전을 만들고 게시한다(색인도 이때 갱신된다)."""
    page.save_revision().publish()
    return type(page).objects.get(pk=page.pk)
