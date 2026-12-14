"""화면을 유저가 보는 것(글 · 순서 · 링크)으로 읽는 도우미.

- HTML의 클래스 · 태그 구조에 기대지 않는다. 영역은 접근성 표지로 찾는다:
  main(<main>) · banner(role=banner) · menu(aria-label="Primary site navigation") ·
  breadcrumb(aria-label="breadcrumb") · footer(<footer>) · search(role=search) ·
  alert(role=alertdialog) · pagination(aria-label="Pagination").
- 글은 블록 단위 줄(lines)이나 한 줄로 이은 글(text)로 읽는다. 공백 차이는 무시한다.
- 예외 하나: 「지금 섹션 강조」(active)는 글로 드러나지 않아 class="active"를 읽는다(active_menu).
"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'}
BLOCK = {'address', 'article', 'aside', 'blockquote', 'br', 'button', 'dd', 'div', 'dl',
         'dt', 'fieldset', 'figcaption', 'figure', 'footer', 'form', 'h1', 'h2', 'h3',
         'h4', 'h5', 'h6', 'header', 'hr', 'label', 'li', 'main', 'nav', 'ol', 'option',
         'p', 'section', 'select', 'table', 'td', 'textarea', 'th', 'time', 'tr', 'ul'}
SKIP = {'script', 'style', 'head', 'title', 'noscript', 'template'}

REGIONS = {
    'main': lambda n: n.tag == 'main',
    'banner': lambda n: n.attrs.get('role') == 'banner',
    'menu': lambda n: n.attrs.get('aria-label') == 'Primary site navigation',
    'breadcrumb': lambda n: n.tag == 'nav' and n.attrs.get('aria-label') == 'breadcrumb',
    'footer': lambda n: n.tag == 'footer',
    'search': lambda n: n.attrs.get('role') == 'search',
    'alert': lambda n: n.attrs.get('role') == 'alertdialog',
    'pagination': lambda n: n.attrs.get('aria-label') == 'Pagination',
}


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def classes(self):
        return (self.attrs.get('class') or '').split()

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root', {}, None)
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, [(k, v or '') for k, v in attrs], self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, [(k, v or '') for k, v in attrs], self.stack[-1]))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def _collect(node, out):
    for c in node.children:
        if isinstance(c, str):
            out.append(re.sub(r'\s+', ' ', c))  # 소스의 줄바꿈은 화면의 줄이 아니다
        elif c.tag not in SKIP:
            block = c.tag in BLOCK
            if block:
                out.append('\n')
            _collect(c, out)
            if block:
                out.append('\n')


def node_lines(node):
    out = []
    _collect(node, out)
    return [norm(line) for line in ''.join(out).split('\n') if norm(line)]


def node_text(node):
    return ' '.join(node_lines(node))


class Screen:
    def __init__(self, html):
        self.html = html
        builder = _Builder()
        builder.feed(html)
        self.root = builder.root

    # 영역 ---------------------------------------------------------------
    def region(self, name='body'):
        if name == 'body':
            return self.root
        for n in self.root.walk():
            if REGIONS[name](n):
                return n
        raise AssertionError(f'화면에 「{name}」 영역이 없다')

    def has_region(self, name):
        return any(REGIONS[name](n) for n in self.root.walk())

    # 보이는 것 -------------------------------------------------------------
    def title(self):
        for n in self.root.walk():
            if n.tag == 'title':
                return norm(''.join(c for c in n.children if isinstance(c, str)))
        return ''

    def lines(self, region='body'):
        return node_lines(self.region(region))

    def text(self, region='body'):
        return node_text(self.region(region))

    def links(self, region='body'):
        """[글, 주소] 목록 — 화면에 나오는 순서."""
        return [[node_text(n), n.attrs['href']] for n in self.region(region).walk()
                if n.tag == 'a' and 'href' in n.attrs]

    def link_blocks(self, region='body', href_pattern=None):
        """링크 하나가 감싼 카드: {href, lines, has_image}."""
        out = []
        for n in self.region(region).walk():
            if n.tag == 'a' and 'href' in n.attrs and (
                    href_pattern is None or re.search(href_pattern, n.attrs['href'])):
                out.append({'href': n.attrs['href'], 'lines': node_lines(n),
                            'has_image': any(m.tag == 'img' for m in n.walk())})
        return out

    def image_count(self, region='body'):
        """보이는 이미지 수: <img> + style의 background-image."""
        node = self.region(region)
        count = 0
        for n in [node] + list(node.walk()):
            if n.tag == 'img' and n.attrs.get('src'):
                count += 1
            if 'url(' in n.attrs.get('style', ''):
                count += 1
        return count

    def active_menu(self):
        """강조된 위 메뉴 항목의 글(예외: class="active")."""
        out = []
        for n in self.region('menu').walk():
            if n.tag == 'li' and 'active' in n.classes():
                link = next((m for m in n.walk() if m.tag == 'a'), None)
                out.append(node_text(link) if link else node_text(n))
        return out

    def nodes(self, tag, region='body'):
        return [n for n in self.region(region).walk() if n.tag == tag]

    def script_srcs(self):
        return [n.attrs['src'] for n in self.root.walk() if n.tag == 'script' and n.attrs.get('src')]

    def inline_scripts(self):
        return [''.join(c for c in n.children if isinstance(c, str))
                for n in self.root.walk() if n.tag == 'script' and not n.attrs.get('src')]
