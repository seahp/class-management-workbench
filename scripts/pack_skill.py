#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按平台打技能包：每个平台一份，互不串味。

用法：
  python3 pack_skill.py --platform store --out ~/Desktop/store.zip   # 技能商店
  python3 pack_skill.py --platform open  --out ~/Desktop/open.zip    # 技能开放平台

两个平台**只收 9 个 frontmatter 字段**（name / display_name / display_name_en /
description / description_zh / description_en / category / version / author），
多出的字段（slug / displayName / summary / tags / homepage）会被平台判"解析失败"。

平台差异只在正文那一段「获取方式」：包里不许出现别的平台的地址、安装命令或账号，
所以按平台重写；同时把维护说明里只对某个平台成立的段落整段摘掉。

共同剔除（开发机上跑得起来、别人拿到没用，且会带出平台名）：
  · examples/ docs/ screenshots/      —— 仓库展示用
  · templates/ready-to-use-workbench.html、templates/web-generator.html
    —— 两个大成品，SKILL.md 里写明可现场一行命令重建（省下 2.7MB）
  · scripts/legacy_ids.json、scripts/desensitization.local.json、任何 *_meta.json
    —— 含本机真实路径/校名/禁忌词，**绝不允许进包**
  · scripts/pack_skill.py             —— 打包工具自身
"""
import argparse
import datetime
import io
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SRC = os.path.join(HERE, '..')
ROOT_NAME = 'class-management-workbench'

#: 开放平台：按官方文档只收 9 字段，多一个都可能“解析失败”
OPEN_FIELDS = ['name', 'display_name', 'display_name_en', 'description',
               'description_zh', 'description_en', 'category', 'version', 'author']
#: 技能商店：CLI 校验要求 slug，列表页还要 summary/tags，因此留完整字段
STORE_FIELDS = ['name', 'slug', 'display_name', 'display_name_en',
                'displayName', 'displayNameEn', 'summary', 'tags',
                'description', 'description_zh', 'description_en',
                'category', 'homepage', 'version', 'author']
FIELDS = {'store': STORE_FIELDS, 'open': OPEN_FIELDS}

#: homepage 按平台重写（仓库里写的是仓库地址，直接打进包就串味了）
HOMEPAGE = {'store': 'https://skillhub.cn/skills/class-management-workbench'}

#: 两个平台各自的「从哪里拿」说明 —— 只提自己，不提别人
ACQUIRE = {
    'store': ('> **获取方式**：本技能已在技能商店上架，搜索「班级管理工作台生成器」即可安装。\n'
              '> 安装后直接对 AI 说明班级需求（班级名 / 人数或名单 / 组数），它会生成一份可直接双击使用的 HTML。'),
    'open': ('> **获取方式**：在技能市场的「班级管理工作台生成器」页面安装本技能。\n'
             '> 安装后直接对 AI 说明班级需求（班级名 / 人数或名单 / 组数），它会生成一份可直接双击使用的 HTML。'),
}

#: 仓库版正文里的获取方式段（要整段替换掉）
ACQUIRE_FROM = ('> **获取方式**：本仓库即完整源码与发布页 —— https://github.com/seahp/class-management-workbench\n'
                '> 技能说明见本文件；脚本、脱敏模板、网页版生成器都在仓库里。')

#: 整段剔除：只对某个平台成立的维护说明
DROP_BLOCKS = [('**同步仓库的两条**（本轮踩点）', '**收尾要说清')]

SKIP_DIRS = {'examples', 'docs', 'screenshots', '__pycache__'}
SKIP_FILES = {'ready-to-use-workbench.html', 'web-generator.html',
              'legacy_ids.json', 'desensitization.local.json', 'pack_skill.py',
              'README.md', 'README.en.md',   # README 是仓库首页，不是技能内容
              'LICENSE', '_icon.png'}        # 平台只收文本类型：LICENSE、图标均被拒（图标在平台上传页单独设）
SKIP_SUFFIX = ('_meta.json',)
SKIP_EXT = ('.bak', '.pyc', '.zip')

#: 打包后的最终自检：出现这些词就说明串味了
#: （store＝技能商店；open＝技能开放平台。各自只允许提自己。）
FORBID = {
    'store': ['github', 'workbuddy'],
    'open': ['github', 'skillhub'],
}
#: 允许保留的字面量：脱敏脚本用它识别“隐藏邮箱”，是功能代码不是广告
ALLOW_TOKENS = ('users.noreply.github.com',)
SIZE_LIMIT_ZIP = 3 * 1024 * 1024        # 技能商店按 zip 大小计
SIZE_LIMIT_UNZIP = 3 * 1024 * 1024      # 开放平台按解压后大小计


def parse_frontmatter(text):
    m = re.match(r'^---\n([\s\S]*?)\n---\n', text)
    if not m:
        sys.exit('✗ SKILL.md 缺少规范的 frontmatter（--- 包裹）')
    fm = {}
    for line in m.group(1).split('\n'):
        if not line.strip() or ':' not in line:
            continue
        k, v = line.split(':', 1)
        fm[k.strip()] = v.strip()
    return fm, text[m.end():]


def build_frontmatter(fm, platform):
    keep = FIELDS[platform]
    missing = [k for k in keep if k not in fm or not fm[k]]
    if missing:
        sys.exit('✗ 缺少平台必填字段：%s' % missing)

    def clean(v):
        v = v.replace(' & ', ' and ')
        if re.search(r':\s', v):
            v = re.sub(r':\s', '：', v)
        return v

    out = ['---']
    for k in keep:
        out.append('%s: %s' % (k, clean(fm[k])))
    out.append('---')
    return '\n'.join(out) + '\n'


def scrub_md(text):
    """摘掉只对某个平台成立的段落与残留外链，返回 (新文本, 动了没有)"""
    before = text
    for start, end in DROP_BLOCKS:
        i = text.find(start)
        if i < 0:
            continue
        j = text.find(end, i)
        if j < 0:
            continue
        text = text[:i] + text[j:]
    kept = []
    for line in text.split('\n'):
        if 'github.com' in line or 'open.workbuddy.cn' in line or 'skillhub.cn' in line:
            continue
        kept.append(line)
    text = '\n'.join(kept)
    return text, text != before


def collect(src):
    files = []
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        rel = os.path.relpath(dirpath, src)
        for fn in sorted(filenames):
            if fn.startswith('.') or fn in SKIP_FILES or fn.endswith(SKIP_SUFFIX):
                continue
            if any(fn.endswith(e) for e in SKIP_EXT):
                continue
            relf = fn if rel == '.' else os.path.join(rel, fn).replace(os.sep, '/')
            files.append(relf)
    return sorted(files)


def build_zip(src, out, skill_md, platform):
    n = 0
    dt = datetime.datetime.now().timetuple()[:6]
    scrubbed = []
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        dirs = set()
        for relf in collect(src):
            d = os.path.dirname(relf)
            while d and d not in dirs:
                dirs.add(d)
                d = os.path.dirname(d)
        for d in sorted(dirs):
            zi = zipfile.ZipInfo('%s/%s/' % (ROOT_NAME, d), date_time=dt)
            zi.external_attr = (0o40755 << 16) | 0x10
            z.writestr(zi, b'')
        for relf in collect(src):
            if relf == 'SKILL.md':
                data = skill_md.encode('utf-8')
            else:
                raw = io.open(os.path.join(src, relf), 'rb').read()
                if relf.endswith(('.md', '.py', '.cjs')):
                    txt, changed = scrub_md(raw.decode('utf-8'))
                    if changed:
                        scrubbed.append(relf)
                    data = txt.encode('utf-8')
                else:
                    data = raw
            zi = zipfile.ZipInfo('%s/%s' % (ROOT_NAME, relf), date_time=dt)
            zi.external_attr = 0o644 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
            n += 1
    if scrubbed:
        print('  ⓘ 已摘除外平台段落/外链：%s' % ', '.join(sorted(set(scrubbed))))
    return n


def verify(out, platform):
    z = zipfile.ZipFile(out)
    names = [i.filename for i in z.infolist()]
    if '%s/SKILL.md' % ROOT_NAME not in names:
        sys.exit('✗ 自检失败：包内没有 %s/SKILL.md' % ROOT_NAME)
    bad_extra = [i.filename for i in z.infolist() if len(i.extra or b'')]
    if bad_extra:
        sys.exit('✗ 自检失败：%d 个条目仍含 macOS extra field' % len(bad_extra))
    sk = z.read('%s/SKILL.md' % ROOT_NAME).decode('utf-8')
    fm, _ = parse_frontmatter(sk)
    keep = FIELDS[platform]
    missing = [k for k in keep if k not in fm]
    extra = [k for k in fm if k not in keep]
    if missing:
        sys.exit('✗ 自检失败：缺字段 %s' % missing)
    if extra:
        sys.exit('✗ 自检失败：多余字段会致平台解析失败 %s' % extra)

    hits = []
    for i in z.infolist():
        if i.filename.endswith('/'):
            continue
        try:
            txt = z.read(i.filename).decode('utf-8')
        except UnicodeDecodeError:
            continue
        probe = txt.lower().replace('\\', '')   # 正则里的转义反斜杠先抹掉再比
        for tok in ALLOW_TOKENS:
            probe = probe.replace(tok, '')
        for w in FORBID[platform]:
            if w.lower() in probe:
                hits.append((i.filename, w))
    if hits:
        print('  ✗ 串味命中：')
        for f, w in hits[:10]:
            print('     %s → %s' % (f, w))
        sys.exit('✗ 自检失败：包内出现了其他平台的信息（%d 处）' % len(hits))

    total = sum(i.file_size for i in z.infolist())
    zsize = os.path.getsize(out)
    limit = SIZE_LIMIT_ZIP if platform == 'store' else SIZE_LIMIT_UNZIP
    size = zsize if platform == 'store' else total
    ok = size <= limit
    print('  %s 计量：%s %.2f MB ／ 上限 %.2f MB'
          % ('✓' if ok else '✗', 'zip' if platform == 'store' else '解压后',
             size / 1048576, limit / 1048576))
    if not ok:
        sys.exit('✗ 自检失败：超限')
    print('  ✓ 自检通过：%d 条目 / frontmatter %d 字段 / 跨平台词 0 命中'
          % (len(z.infolist()), len(fm)))


def main():
    ap = argparse.ArgumentParser(description='按平台打技能包（9 字段 frontmatter，互不串味）')
    ap.add_argument('--platform', required=True, choices=['store', 'open'],
                    help='store=技能商店（按 zip 大小计） / open=技能开放平台（按解压后计）')
    ap.add_argument('--src', default=DEFAULT_SRC, help='技能目录（默认脚本上一级）')
    ap.add_argument('--out', required=True, help='输出 zip 路径')
    args = ap.parse_args()

    src = os.path.abspath(os.path.expanduser(args.src))
    skill_path = os.path.join(src, 'SKILL.md')
    if not os.path.isfile(skill_path):
        sys.exit('✗ 找不到 %s' % skill_path)

    fm, body = parse_frontmatter(io.open(skill_path, encoding='utf-8').read())
    if args.platform in HOMEPAGE:
        fm['homepage'] = HOMEPAGE[args.platform]
    if ACQUIRE_FROM not in body:
        sys.exit('✗ SKILL.md 里找不到仓库版「获取方式」段，改过就同步更新本脚本的 ACQUIRE_FROM')
    body = body.replace(ACQUIRE_FROM, ACQUIRE[args.platform], 1)
    skill_md = build_frontmatter(fm, args.platform) + body

    out = os.path.abspath(os.path.expanduser(args.out))
    print('打包【%s】→ %s' % ('技能商店' if args.platform == 'store' else '技能开放平台', out))
    n = build_zip(src, out, skill_md, args.platform)
    verify(out, args.platform)
    z = zipfile.ZipFile(out)
    print('✅ 完成：%d 个文件 ｜ zip %.2f MB ｜ 解压后 %.2f MB'
          % (n, os.path.getsize(out) / 1048576,
             sum(i.file_size for i in z.infolist()) / 1048576))


if __name__ == '__main__':
    main()
