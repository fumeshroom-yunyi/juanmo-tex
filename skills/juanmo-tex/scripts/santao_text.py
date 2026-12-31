"""菁优网 MathJye 富文本 -> 可读纯文本（供 santao.py 使用）。

规则：分数表格 -> a/b，根号图片拼装 -> √(x)，上下标 -> ^x / _x，图片 -> ［图］，
其余标签剥掉。保留中文与 Unicode 数学符号（≤ ≥ ∪ ∩ 等），便于老师直接读。
"""
import html as htmllib
import re

IMG_RE = re.compile(r'<img[^>]*?src="([^"]+)"[^>]*?>', re.I)
TAG_RE = re.compile(r'<[^>]+>')
TABLE_RE = re.compile(r'</?table', re.I)


def wrap(x):
    x = x.strip()
    return f'({x})' if len(x) > 1 else x


def strip(s):
    return htmllib.unescape(TAG_RE.sub('', s or '')).strip()


def _tables(s):
    out, i = [], 0
    while True:
        j = s.lower().find('<table', i)
        if j < 0:
            out.append(s[i:])
            break
        out.append(s[i:j])
        depth, k = 0, j
        while k < len(s):
            m = TABLE_RE.search(s, k)
            if not m:
                k = len(s)
                break
            depth += 1 if m.group(0).lower() == '<table' else -1
            k = m.end()
            if depth == 0:
                break
        if k < len(s) and s[k] == '>':
            k += 1
        block = s[j:k]
        if '8730U.png' in block:                       # 根号
            cells = re.findall(r'<td[^>]*>(.*?)</td>', block, re.S)
            out.append('√(' + plain(cells[-1] if cells else '') + ')')
        else:                                          # 分数
            cells = re.findall(r'<td[^>]*>(.*?)</td>', block, re.S)
            if len(cells) >= 2:
                num, den = plain(cells[0]).strip(), plain(cells[1]).strip()
                num = f'({num})' if len(num) > 1 else num
                den = f'({den})' if len(den) > 1 else den
                out.append(f'{num}/{den}')
            else:
                out.append(htmllib.unescape(TAG_RE.sub(' ', block)))
        i = k
    return ''.join(out)


def plain(s):
    if not s:
        return ''
    s = _tables(s)
    s = re.sub(r'<span[^>]*vertical-align:\s*super[^>]*>(.*?)</span>',
               lambda m: '^' + wrap(plain(m.group(1))), s, flags=re.I | re.S)
    s = re.sub(r'<span[^>]*vertical-align:\s*sub[^>]*>(.*?)</span>',
               lambda m: '_' + wrap(plain(m.group(1))), s, flags=re.I | re.S)
    s = re.sub(r'<sup[^>]*>(.*?)</sup>', lambda m: '^' + wrap(strip(m.group(1))), s, flags=re.I | re.S)
    s = re.sub(r'<sub[^>]*>(.*?)</sub>', lambda m: '_' + wrap(strip(m.group(1))), s, flags=re.I | re.S)
    s = IMG_RE.sub('［图］', s)
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'</p>|</div>', '\n', s, flags=re.I)
    s = TAG_RE.sub('', s)
    s = htmllib.unescape(s).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()


def images(s):
    return IMG_RE.findall(s or '')
