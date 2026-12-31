#!/usr/bin/env python3
"""三陶AI题库取题脚本（供 tex 技能出卷时调用）。

用法:
  python santao.py check
  python santao.py books   --subject math
  python santao.py chapters --subject math --book 必修第一册
  python santao.py list    --subject math --book 必修第一册 [--chapter "第一章"|sid]
                            [--type 选择题] [--level 中档] [--limit 20] [--out q.json]

凭证查找顺序: 环境变量 SANTAO_USER/SANTAO_PASS → 本目录 .santao.json
→ ~/.workbuddy/.santao.json。文件格式 {"username": "...", "password": "..."}。
密码只用于换 token，不写入任何文件、不回显。
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://sapi.52santao.com/agency'
HERE = os.path.dirname(os.path.abspath(__file__))
SCHOOL = '三陶一中校区'          # 默认校区；可用 --school 覆盖

LEVEL = {'易': (0, 0.35), '较易': (0.35, 0.55), '中档': (0.55, 0.75),
         '较难': (0.75, 0.85), '难': (0.85, 1.01)}
LEVEL_NAME = [(0.85, '难'), (0.75, '较难'), (0.55, '中档'), (0.35, '较易'), (0, '易')]
TYPE_CODE = {'选择题': 1, '填空题': 2, '多选题': 3, '判断题': 4, '作图题': 5,
             '实验题': 6, '解答题': 9}
SUBJECT = {'math': ('数学', 30, 9), 'phys': ('物理', 31, 14)}


def _read_creds():
    u, p = os.environ.get('SANTAO_USER'), os.environ.get('SANTAO_PASS')
    if u and p:
        return u, p
    for path in (os.path.join(HERE, '.santao.json'),
                 os.path.expanduser('~/.workbuddy/.santao.json')):
        if os.path.exists(path):
            try:
                d = json.load(open(path, encoding='utf-8'))
                if d.get('username') and d.get('password'):
                    return d['username'], d['password']
            except Exception:
                pass
    sys.exit('未找到三陶题库凭证：请设置环境变量 SANTAO_USER/SANTAO_PASS，'
             '或创建 ~/.workbuddy/.santao.json（{"username":"...","password":"..."}）')


def _post(path, payload=None, params=None, headers=None):
    url = BASE + path
    if params:
        url += '?' + urllib.parse.urlencode(params)
    data = json.dumps(payload).encode() if payload is not None else b''
    req = urllib.request.Request(url, data=data, method='POST', headers=headers or {
        'Content-Type': 'application/json', 'Origin': 'https://ai.52santao.com',
        'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8', 'ignore'))


def login():
    user, pwd = _read_creds()
    qs = urllib.parse.urlencode({'grant_type': 'password', 'scope': 'all', 'graphicCode': '',
                                 'captchaToken': '', 'type': 1, 'loginClient': '',
                                 'username': user, 'password': pwd})
    d = _post('/oauth/token?' + qs, headers={'Authorization': 'Basic YWRtaW46MTIzNDU2'})
    if not d.get('access_token'):
        sys.exit('登录失败：' + str(d.get('msg') or d)[:120])
    return d['access_token']


class Bank:
    def __init__(self, school=None):
        self.token = login()
        self.h = {'Authorization': 'bearer' + self.token, 'Content-Type': 'application/json',
                  'Origin': 'https://ai.52santao.com', 'User-Agent': 'Mozilla/5.0'}
        schools = self.call('/questionbank/school/getList').get('data') or []
        target = None
        for s in schools:
            if (school and school in s['title']) or (not school and s['title'] == SCHOOL):
                target = s
                break
        target = target or (schools[0] if schools else None)
        if not target:
            sys.exit('该账号没有可用校区')
        self.school = target
        self.h['Agencyid'] = target['agencyId']

    def call(self, path, payload=None, params=None, tries=4):
        for i in range(tries):
            try:
                d = _post(path, payload, params, self.h)
            except urllib.error.HTTPError as e:
                raise SystemExit(f'接口 {path} 返回 {e.code}')
            if d.get('success'):
                return d
            msg = d.get('msg') or ''
            if '重复' in msg or '系统异常' in msg:
                time.sleep(2.5 + i)
                continue
            raise SystemExit(f'{path} 失败：{msg}')
        raise SystemExit(f'{path} 连续失败')

    def books(self, subject):
        _, sid, edition = SUBJECT[subject]
        data = self.call(f'/questionbank/base/bookList?subjectId={sid}').get('data') or []
        for b in data:
            if b['editionId'] == edition:
                return b['editionName'], b['gradeList']
        return '', []

    def chapters(self, subject, book):
        _, sid, _ = SUBJECT[subject]
        _, grades = self.books(subject)
        gid = next((g['gradeId'] for g in grades if g['gradeName'] == book), None)
        if not gid:
            raise SystemExit('找不到分册：' + book)
        return self.call('/questionbank/base/categoryList?sid=' + gid).get('data') or []

    def questions(self, subject, book, chapter=None, qtype=None, level=None,
                  keyword=None, limit=20):
        _, sid, _ = SUBJECT[subject]
        _, grades = self.books(subject)
        gid = next((g['gradeId'] for g in grades if g['gradeName'] == book), None)
        if not gid:
            raise SystemExit('找不到分册：' + book)
        cat = ''
        if chapter:
            for c in self.chapters(subject, book):
                if chapter == c['sid'] or chapter in c['name']:
                    cat = c['sid']
                    break
            if not cat:
                raise SystemExit('找不到章节：' + chapter)
        payload = {"pageIndex": 1, "pageSize": 10, "subjectSid": sid, "bookSid": gid,
                   "categorySid": cat, "pointNos": [], "questionType": TYPE_CODE.get(qtype, 0),
                   "degree": 0, "sourceCode": 0, "abilityCode": "", "year": "",
                   "regionSid": "", "queryFrom": 1, "only": 0, "questionClass": 0, "type": 1}
        out, page = [], 1
        while len(out) < limit and page <= 20:
            payload['pageIndex'] = page
            recs = (self.call('/questionbank/question/list', payload).get('data') or {}).get('records') or []
            if not recs:
                break
            for r in recs:
                if keyword and keyword not in (r.get('content') or ''):
                    continue
                if level:
                    lo, hi = LEVEL[level]
                    d = r.get('degree') or 0
                    if not (lo <= d < hi):
                        continue
                out.append(r)
                if len(out) >= limit:
                    break
            page += 1
            time.sleep(0.9)
        return out


def plain_from(rec):
    sys.path.insert(0, HERE)
    from santao_text import plain as to_plain   # 与题库入库同一个转换器
    opts = rec.get('options') or []
    ans = (rec.get('displayAnswer') or '').strip()
    if not ans and rec.get('answers'):
        a = rec['answers']
        ans = 'ABCDEFGH'[int(a[0]) - 1] if len(a) == 1 and str(a[0]).isdigit() and len(opts) >= int(a[0]) \
            else '、'.join(str(x) for x in a)
    return {
        'id': rec['id'],
        '题型': rec.get('cateName') or '',
        '难度': next((n for th, n in LEVEL_NAME if (rec.get('degree') or 0) >= th), '易'),
        '题干': to_plain(rec.get('content') or ''),
        '选项': ['ABCDEFGH'[i] + '. ' + to_plain(o) for i, o in enumerate(opts)],
        '答案': ans,
        '来源': '；'.join(rec.get('source') or []),
        '图片': __import__('re').findall(r'<img[^>]*?src="([^"]+)"', (rec.get('content') or '')),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['check', 'books', 'chapters', 'list'])
    ap.add_argument('--subject', default='math', choices=['math', 'phys'])
    ap.add_argument('--book', default='')
    ap.add_argument('--chapter', default='')
    ap.add_argument('--type', default='')
    ap.add_argument('--level', default='')
    ap.add_argument('--keyword', default='')
    ap.add_argument('--limit', type=int, default=20)
    ap.add_argument('--school', default='')
    ap.add_argument('--out', default='')
    a = ap.parse_args()

    bank = Bank(a.school or None)
    if a.cmd == 'check':
        print(json.dumps({'ok': True, 'school': bank.school['title'],
                          'schoolId': bank.school['schoolId']}, ensure_ascii=False))
        return
    if a.cmd == 'books':
        name, grades = bank.books(a.subject)
        print(json.dumps({'教材': name, '分册': [g['gradeName'] for g in grades]}, ensure_ascii=False))
        return
    if a.cmd == 'chapters':
        data = bank.chapters(a.subject, a.book)
        print(json.dumps([{'name': c['name'], 'sid': c['sid'],
                           'children': [x['name'] for x in (c.get('children') or [])]}
                          for c in data], ensure_ascii=False, indent=1))
        return

    recs = bank.questions(a.subject, a.book, a.chapter or None, a.type or None,
                          a.level or None, a.keyword or None, a.limit)
    items = [plain_from(r) for r in recs]
    text = json.dumps(items, ensure_ascii=False, indent=1)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(text)
        print(f'{len(items)} 题已写入 {a.out}')
    else:
        print(text)


if __name__ == '__main__':
    main()
