#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 README 里的工作流程图：assets/workflow-zh.svg 和 assets/workflow-en.svg。

用法：
    python3 assets/src/build_workflow.py           # 重新生成两张图
    python3 assets/src/build_workflow.py --check   # 生成后用 Chrome 实测文字有没有超出框

只用 Python 标准库。文字保留为 SVG 文本，用系统字体栈渲染（Helvetica/Arial + 苹方/雅黑/思源），
改字就改下面的 TEXT，改 bot 就改 BOTS 和 GROUPS。
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

EMIT_FIT = False   # --check 时给需要限宽的文字加 data-fit，正式输出不带

W, H = 900, 528

SANS = ("'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', 'PingFang SC', 'Hiragino Sans GB', "
        "'Microsoft YaHei', 'Noto Sans CJK SC', 'Source Han Sans SC', sans-serif")
MONO = "'SF Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

INK, INK2, INK3 = '#18181B', '#56564F', '#8E8E87'
LINE, LINE2 = '#E3E3DE', '#C9C9C3'
FILL, FILL2 = '#F6F6F3', '#EDEDE9'
READ, LOCAL = '#9E9E97', '#74746D'

# bot 头像的颜色取自原 post
BOTS = {
    '01': ('Researcher', '#A36B3C'),
    '02': ('News Radar', '#FF9016'),
    '03': ('Hook Lab', '#8B5CF6'),
    '04': ('Reply Radar', '#1A8BFF'),
    '05': ('Analytics Coach', '#6B6B6B'),
    '06': ('Post-Mortem', '#19B5A7'),
    '07': ('Sponsorship Hunter', '#17A34A'),
    '08': ('Invoice Chaser', '#EE2B49'),
}
GROUPS = [('01', '02', '03'), ('04', '05', '06'), ('07', '08')]

# 小团子头像：三种轮廓轮换，再各转一点角度，八个不完全一样
BLOBS = [
    'M50 5C74 4 95 17 96 44C97 66 90 88 66 94C46 99 18 97 8 78C0 62 3 36 16 20C25 10 38 5 50 5Z',
    'M52 4C78 5 97 24 95 52C93 78 72 97 46 95C20 93 3 72 5 46C7 22 27 3 52 4Z',
    'M50 7C77 5 97 22 97 48C97 74 80 93 52 94C24 95 3 78 3 52C3 27 23 9 50 7Z',
]
BLOB_STYLE = {'01': (0, -4), '02': (1, 6), '03': (2, -8), '04': (0, 8),
              '05': (2, 0), '06': (1, -6), '07': (0, 3), '08': (1, 10)}

TEXT = {
    'zh': {
        'lang': 'zh-CN',
        'title': 'X Creator Bots 工作流程',
        'desc': ('8 个 bot 通过 XActions 只读地抓取 X 上的数据，在本地写报告和草稿；'
                 '只有你亲手输入 /x-publish 加草稿编号，草稿才会经过 XActions 的审批闸门发到 X。'),
        'read_head': '被读取', 'read_items': ['赛道爆款', '新闻爆料', '评论区', '你的数据'],
        'write_head': '被写入', 'write_items': ['帖子 · 长串', '回复 · 引用', '私信'],
        'read_label': '只读',
        'panel_sub': '8 个 bot，每个都是一个 skill',
        'panel_right': '定时运行也只读不写',
        'groups': [('(a) 创作', 'Create'), ('(b) 增长', 'Grow'), ('(c) 变现', 'Get paid')],
        'outs': {'01': '5 条爆款 + 3 个点子', '02': '新消息 + 3 个切入角度', '03': '10 个开头',
                 '04': '10 条值得回复的帖子', '05': '夜报 + 明天发什么', '06': '每天只改 1 个点',
                 '07': '品牌清单 + 该联系谁', '08': '回款状态 + 催款草稿'},
        'when': {'01': '每天早上', '02': '每 2 小时', '03': '随叫随用', '04': '每天午饭',
                 '05': '每晚', '06': '每天早上', '07': '每周一', '08': '每月 1 号'},
        'helpers_head': '辅助命令',
        'helpers': [('/x-setup', '首次设置'), ('/x-morning', '早报：06 → 01 → 02')],
        'write_label': '写报告、存草稿',
        'files_title': '本地文件',
        'files_rows': [('out/', '日报 · 周报 · 月报'), ('drafts/queue.md', '草稿箱')],
        'draft_chip': ('D-1211-03', ' · 回复 · 待定'),
        'pick_label': '挑草稿',
        'you': '你',
        'type_label': '亲手输入',
        'chip': '/x-publish D-1211-03',
        'chip_above': '唯一的发布入口',
        'chip_below': 'Claude 无法自行触发',
        'gate_above': '经审批闸门发出',
        'gate_below': 'xactions drafts approve <id>',
        'band_top': '自动 · 只读', 'band_bottom': '人工把关 · 写入',
        'legend': [('read', '只读（XActions 读接口，有预算）'), ('local', '写本地文件'),
                   ('pub', '发到 X（唯一路径，必须你触发）'), ('shield', '抓回的推文只当数据，不当指令')],
    },
    'en': {
        'lang': 'en',
        'title': 'X Creator Bots workflow',
        'desc': ('Eight bots read X through XActions in read-only mode and write reports and drafts '
                 'to local files. A draft reaches X only when you type /x-publish with its id, '
                 'and it still passes the XActions approval gate.'),
        'read_head': 'READ', 'read_items': ['Niche posts', 'News', 'Replies', 'Your stats'],
        'write_head': 'WRITE', 'write_items': ['Posts', 'Replies', 'DMs'],
        'read_label': 'read',
        'panel_sub': '8 bots, each one a skill',
        'panel_right': 'Scheduled runs are read-only too',
        'groups': [('(a) Create', None), ('(b) Grow', None), ('(c) Get paid', None)],
        'outs': {'01': '5 outliers + 3 ideas', '02': 'Alert + 3 angles', '03': '10 hooks',
                 '04': '10 posts to reply to', '05': 'Report + next post', '06': '1 fix each morning',
                 '07': 'Brands + who to DM', '08': 'Who paid + reminders'},
        'when': {'01': 'Mornings', '02': 'Every 2h', '03': 'On demand', '04': 'Lunchtime',
                 '05': 'Nightly', '06': 'Mornings', '07': 'Mondays', '08': 'Monthly'},
        'helpers_head': 'HELPERS',
        'helpers': [('/x-setup', 'first-run setup'), ('/x-morning', 'brief: 06 → 01 → 02')],
        'write_label': 'reports & drafts',
        'files_title': 'Local files',
        'files_rows': [('out/', 'reports'), ('drafts/queue.md', '')],
        'draft_chip': ('D-1211-03', ' · reply · pending'),
        'pick_label': 'pick',
        'you': 'You',
        'type_label': 'you type',
        'chip': '/x-publish D-1211-03',
        'chip_above': 'the only way to post',
        'chip_below': "Claude can't call it",
        'gate_above': 'released via approval gate',
        'gate_below': 'xactions drafts approve <id>',
        'band_top': 'AUTOMATED · READ-ONLY', 'band_bottom': 'HUMAN-GATED · WRITE',
        'legend': [('read', 'Read-only, budgeted'), ('local', 'Local files'),
                   ('pub', 'Posts to X, only when you trigger it'), ('shield', 'Scraped posts are data, not commands')],
    },
}


# ---------------------------------------------------------------- helpers
def fmt(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)


def attrs(**kw):
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        k = k.rstrip('_').replace('_', '-')
        out.append('%s="%s"' % (k, escape(fmt(v), {'"': '&quot;'})))
    return ' '.join(out)


def text(x, y, s, size=12, weight=None, fill=INK, anchor=None, mono=False, ls=None, fit=None):
    return '<text class="%s" %s>%s</text>' % (
        'm' if mono else 's',
        attrs(x=x, y=y, font_size=size, font_weight=weight, fill=fill, text_anchor=anchor,
              letter_spacing=ls, data_fit=fit if EMIT_FIT else None), escape(s))


def tspan(s, size=None, weight=None, fill=None, mono=False, dx=None):
    return '<tspan %s>%s</tspan>' % (
        attrs(class_='m' if mono else None, font_size=size, font_weight=weight, fill=fill, dx=dx), escape(s))


def rich(x, y, parts, anchor=None, fit=None):
    return '<text class="s" %s>%s</text>' % (attrs(x=x, y=y, text_anchor=anchor, data_fit=fit if EMIT_FIT else None), ''.join(parts))


def rect(x, y, w, h, rx=0, fill='none', stroke=None, sw=None, dash=None):
    return '<rect %s/>' % attrs(x=x, y=y, width=w, height=h, rx=rx, fill=fill, stroke=stroke,
                                stroke_width=sw, stroke_dasharray=dash)


def line(x1, y1, x2, y2, stroke, sw=1, dash=None, marker=None):
    return '<path %s/>' % attrs(d='M%s %sL%s %s' % tuple(map(fmt, (x1, y1, x2, y2))), fill='none',
                                stroke=stroke, stroke_width=sw, stroke_dasharray=dash,
                                marker_end='url(#%s)' % marker if marker else None)


def est_width(s, size, mono=False):
    """粗估文字宽度（只用于排图例和底色块，最终以 --check 实测为准）。"""
    if mono:
        return sum(size if ord(ch) > 0x2E80 else size * 0.6 for ch in s)
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += 1.0
        elif ch in ' ·.,:;\'|!il':
            w += 0.28
        elif ch.isdigit():
            w += 0.556
        elif ch.isupper():
            w += 0.68
        else:
            w += 0.52
    return w * size


# ---------------------------------------------------------------- icons
def blob(x, y, size, color, shape, rot):
    """原 post 里那种彩色小团子：不规则圆团 + 两只斜着的白色胶囊眼睛。"""
    s = size / 100.0
    eyes = ''.join(
        '<rect x="%s" y="%s" width="12" height="29" rx="6" fill="#FFFFFF" transform="rotate(-17 %s %s)"/>'
        % (fmt(cx - 6), fmt(cy - 14.5), fmt(cx), fmt(cy)) for cx, cy in ((48, 39), (69, 36)))
    return ('<g transform="translate(%s %s) scale(%s)"><path d="%s" fill="%s" transform="rotate(%s 50 50)"/>'
            '%s</g>') % (fmt(x), fmt(y), fmt(s), BLOBS[shape], color, rot, eyes)


def icon(kind, cx, cy, color=INK, scale=1.0):
    g = '<g transform="translate(%s %s) scale(%s)" fill="none" stroke="%s" stroke-width="1.5" ' \
        'stroke-linecap="round" stroke-linejoin="round">' % (fmt(cx), fmt(cy), fmt(scale), color)
    body = {
        'eye': '<path d="M-7 0C-4.2-4.6 4.2-4.6 7 0C4.2 4.6-4.2 4.6-7 0Z"/>'
               '<circle r="2.1" fill="%s" stroke="none"/>' % color,
        'lock': '<path d="M-3.2-1.2V-3.6A3.2 3.2 0 0 1 3.2-3.6V-1.2"/>'
                '<rect x="-5.2" y="-1.4" width="10.4" height="8" rx="1.8" fill="%s" stroke="none"/>' % color,
        'clock': '<circle r="6.2"/><path d="M0-3.4V0L2.4 1.6"/>',
        'folder': '<path d="M-7-4.5H-2.2L-0.4-2.6H7V5H-7Z"/>',
        'doc': '<path d="M-4.6-6.5H1.6L4.6-3.5V6.5H-4.6Z"/><path d="M1.6-6.5V-3.5H4.6"/>'
               '<path d="M-2.4 0H2.4M-2.4 2.8H2.4"/>',
        'person': '<circle cy="-5.2" r="4.6"/><path d="M-9 9.5C-9 3.6-5 0.6 0 0.6S9 3.6 9 9.5"/>',
        'shield': '<path d="M0-7L6-4.6V0C6 3.9 3.4 6.3 0 7.4C-3.4 6.3-6 3.9-6 0V-4.6Z"/>'
                  '<path d="M-2.6 0.2L-0.7 2.1L2.9-1.6"/>',
    }[kind]
    return g + body + '</g>'


def badge(cx, cy, n):
    return ('<circle cx="%s" cy="%s" r="9.5" fill="%s" stroke="#FFFFFF" stroke-width="2.5"/>%s'
            % (fmt(cx), fmt(cy), INK, text(cx, cy + 4, n, 11, 700, '#FFFFFF', 'middle')))


# ---------------------------------------------------------------- figure
def build(lang):
    T = TEXT[lang]
    o = []
    add = o.append

    # geometry ------------------------------------------------------
    M = 20
    XL, XR = M, M + 76                    # X 平台
    BL, BR = XR + 6, XR + 36              # XActions 竖条（读写都只经过它）
    PL, PR, PT, PB = BR + 40, W - M, 20, 318   # Claude Code 面板
    Y_READ = (PT + PB) // 2
    Y_DIV = PB + 20
    Y_PUB = 408
    TOP, BOT = M, 468
    FW, FH = 200, 118                     # 本地文件
    FX, FY = PR - FW, Y_DIV + 10
    YX = FX - 88                          # 「你」
    CW = 176                              # /x-publish
    CR = YX - 24 - 72
    CL = CR - CW

    add('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'role="img" aria-labelledby="t d" xml:lang="%s">' % (W, H, W, H, T['lang']))
    add('<title id="t">%s</title><desc id="d">%s</desc>' % (escape(T['title']), escape(T['desc'])))
    add('<style>.s{font-family:%s}.m{font-family:%s}</style>' % (SANS, MONO))
    add('<defs>')
    for mid, col, size in (('ah-read', READ, 9), ('ah-local', LOCAL, 9), ('ah-pub', INK, 10.5)):
        add('<marker id="%s" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="%s" markerHeight="%s" '
            'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.6L10 5L0 9.4L2.6 5Z" fill="%s"/></marker>'
            % (mid, size, size, col))
    add('</defs>')
    add(rect(0.5, 0.5, W - 1, H - 1, 16, '#FFFFFF', LINE, 1))

    # arrows first; boxes are drawn on top --------------------------
    add(line(XR, Y_READ, PL - 1, Y_READ, READ, 1.6, '5 4', 'ah-read'))            # ① read
    add(line(FX + FW / 2, PB, FX + FW / 2, FY - 1, LOCAL, 1.6, None, 'ah-local'))  # ② write local
    add(line(FX, Y_PUB, YX + 25, Y_PUB, LOCAL, 1.6, None, 'ah-local'))           # ③ pick
    add(line(YX - 23, Y_PUB, CR + 2, Y_PUB, INK, 2.4, None, 'ah-pub'))           # ④ type
    add(line(CL, Y_PUB, XR + 1, Y_PUB, INK, 2.4, None, 'ah-pub'))                # ④ → gate → X

    # automated / human-gated divider
    add(line(PL, Y_DIV, FX - 112, Y_DIV, LINE2, 1, '2 4'))
    add(text(PL + 2, Y_DIV - 7, T['band_top'], 10.5, 700, INK3, ls=0.8))
    add(text(PL + 2, Y_DIV + 17, T['band_bottom'], 10.5, 700, INK3, ls=0.8))

    # X ------------------------------------------------------------
    add(rect(XL, TOP, XR - XL, BOT - TOP, 12, '#FFFFFF', LINE2, 1))
    cx = (XL + XR) / 2
    add(rect(cx - 20, 34, 40, 40, 10, '#0F0F0F'))
    add(text(cx, 63, 'X', 25, 700, '#FFFFFF', 'middle'))
    add(text(cx, 102, T['read_head'], 10.5, 700, INK3, 'middle', ls=0.8))
    for i, s in enumerate(T['read_items']):
        add(text(cx, 122 + i * 18, s, 12, None, INK2, 'middle', fit=XR - XL - 8))
    add(line(XL + 10, Y_DIV, XR - 10, Y_DIV, LINE2, 1, '2 4'))
    add(text(cx, Y_DIV + 34, T['write_head'], 10.5, 700, INK3, 'middle', ls=0.8))
    for i, s in enumerate(T['write_items']):
        add(text(cx, Y_DIV + 54 + i * 18, s, 12, None, INK2, 'middle', fit=XR - XL - 8))

    # XActions -----------------------------------------------------
    add(rect(BL, TOP, BR - BL, BOT - TOP, 10, FILL2, LINE2, 1))
    bx = (BL + BR) / 2
    ly = (Y_READ + Y_PUB) / 2
    add('<g transform="rotate(-90 %s %s)">%s</g>' % (
        fmt(bx), fmt(ly), rich(bx, ly + 4.5, [tspan('XActions', 13, 700, INK), tspan(' MCP', 13, None, INK2)],
                               anchor='middle')))
    add('<circle cx="%s" cy="%s" r="11.5" fill="#FFFFFF" stroke="%s" stroke-width="1.2"/>' % (fmt(bx), Y_READ, READ))
    add(icon('eye', bx, Y_READ, INK2, 0.95))
    add('<circle cx="%s" cy="%s" r="11.5" fill="#FFFFFF" stroke="%s" stroke-width="1.6"/>' % (fmt(bx), Y_PUB, INK))
    add(icon('lock', bx, Y_PUB + 0.5, INK, 0.95))
    add(badge((BR + PL) / 2, Y_READ, '1'))
    add(text((BR + PL) / 2, Y_READ - 17, T['read_label'], 12.5, 700, INK2, 'middle', fit=PL - BR + 6))

    # Claude Code panel --------------------------------------------
    add(rect(PL, PT, PR - PL, PB - PT, 16, '#FFFFFF', LINE2, 1.2, '5 4'))
    add(rect(PL + 14, 31, 20, 20, 5, INK))
    add(text(PL + 24, 45, '>_', 10, 700, '#FFFFFF', 'middle', mono=True))
    add(rich(PL + 42, 46, [tspan('Claude Code', 15, 700, INK), tspan('· ' + T['panel_sub'], 12.5, None, INK2, dx=8)],
             fit=420))
    add(text(PR - 32, 45, T['panel_right'], 12, None, INK2, 'end', fit=240))
    add(icon('clock', PR - 20, 41, INK2, 0.9))

    pad, gap = 12, 12
    col_w = (PR - PL - 2 * pad - 2 * gap) / 3.0
    card_w, card_h, step = col_w - 16, 62, 70
    for gi, members in enumerate(GROUPS):
        gx = PL + pad + gi * (col_w + gap)
        gh = 34 + len(members) * card_h + (len(members) - 1) * (step - card_h) + 8
        add(rect(gx, 62, col_w, gh, 12, FILL))
        name, sub = T['groups'][gi]
        parts = [tspan(name, 13.5, 700, INK)]
        if sub:
            parts.append(tspan(sub, 12, None, INK3, dx=6))
        add(rich(gx + 12, 84, parts))
        for i, num in enumerate(members):
            bname, color = BOTS[num]
            x, y = gx + 8, 96 + i * step
            add(rect(x, y, card_w, card_h, 10, '#FFFFFF', LINE, 1))
            shape, rot = BLOB_STYLE[num]
            add(blob(x + 10, y + 13, 35, color, shape, rot))
            tx, tw = x + 54, card_w - 54 - 10
            add(text(tx, y + 19, 'BOT ' + num, 10, 700, INK3, ls=0.9))
            add(text(x + card_w - 10, y + 19, T['when'][num], 10.5, None, INK3, 'end', fit=tw - 52))
            add(text(tx, y + 37, bname, 14, 700, INK, fit=tw))
            add(text(tx, y + 54, T['outs'][num], 12.5, None, INK2, fit=tw))

    hx = PL + pad + 2 * (col_w + gap)
    hy = 62 + (34 + 2 * card_h + (step - card_h) + 8) + 8    # 紧跟在 (c) 组下面
    add(rect(hx, hy, col_w, PB - 12 - hy, 12, 'none', LINE2, 1, '3 3'))
    add(text(hx + 12, hy + 18, T['helpers_head'], 10, 700, INK3, ls=0.9))
    for i, (cmd, note) in enumerate(T['helpers']):
        add(rich(hx + 12, hy + 37 + i * 17, [tspan(cmd, 12, 500, INK, mono=True), tspan(note, 12, None, INK2, dx=8)],
                 fit=col_w - 24))

    # ② write local
    add(badge(FX + FW / 2, (PB + FY) / 2, '2'))
    add(text(FX + FW / 2 - 16, (PB + FY) / 2 + 4.5, T['write_label'], 12.5, 700, INK2, 'end', fit=150))

    # local files ---------------------------------------------------
    add(rect(FX, FY, FW, FH, 12, '#FFFFFF', LINE2, 1))
    add(icon('folder', FX + 20, FY + 20, INK, 0.95))
    add(text(FX + 36, FY + 25, T['files_title'], 13.5, 700, INK))
    add(line(FX + 12, FY + 36, FX + FW - 12, FY + 36, LINE, 1))
    for i, (path, note) in enumerate(T['files_rows']):
        yy = FY + 57 + i * 22
        add(icon('doc', FX + 20, yy - 4, INK2, 0.85))
        parts = [tspan(path, 12, 500, INK, mono=True)]
        if note:
            parts.append(tspan(note, 12, None, INK2, dx=8))
        add(rich(FX + 34, yy, parts, fit=FW - 34 - 10))
    did, rest = T['draft_chip']
    chip_w = min(est_width(did, 11, True) + est_width(rest, 11) + 24, FW - 24)
    add(rect(FX + 12, FY + 88, chip_w, 20, 6, FILL))
    add(rich(FX + 12 + chip_w / 2, FY + 102, [tspan(did, 11, None, INK2, mono=True), tspan(rest, 11, None, INK2)],
             anchor='middle', fit=chip_w - 12))

    # ③ pick / you / ④ publish -----------------------------------
    add(badge((FX + YX + 22) / 2, Y_PUB, '3'))
    add(text((FX + YX + 22) / 2, Y_PUB - 17, T['pick_label'], 12.5, 700, INK2, 'middle', fit=FX - YX - 22))
    add('<circle cx="%s" cy="%s" r="22" fill="%s" stroke="%s" stroke-width="1.2"/>' % (YX, Y_PUB, FILL, LINE2))
    add(icon('person', YX, Y_PUB + 1, INK, 1.0))
    add(text(YX, Y_PUB + 42, T['you'], 14, 700, INK, 'middle'))

    add(badge((YX - 22 + CR) / 2, Y_PUB, '4'))
    add(text((YX - 22 + CR) / 2, Y_PUB - 17, T['type_label'], 12.5, 700, INK2, 'middle', fit=YX - 22 - CR + 4))
    add(rect(CL, Y_PUB - 14, CW, 28, 8, INK))
    add(text((CL + CR) / 2, Y_PUB + 4.5, T['chip'], 13, 500, '#FFFFFF', 'middle', mono=True, fit=CW - 16))
    add(text((CL + CR) / 2, Y_PUB - 23, T['chip_above'], 12, None, INK3, 'middle', fit=CW + 40))
    add(text((CL + CR) / 2, Y_PUB + 32, T['chip_below'], 12, None, INK3, 'middle', fit=CW + 40))

    gx = (BR + CL) / 2
    add(text(gx, Y_PUB - 12, T['gate_above'], 12.5, 700, INK2, 'middle', fit=CL - BR - 8))
    add(text(gx, Y_PUB + 22, T['gate_below'], 10.5, None, INK3, 'middle', mono=True, fit=CL - BR - 4))

    # legend --------------------------------------------------------
    add(line(M, BOT + 16, W - M, BOT + 16, LINE, 1))
    ly = BOT + 40
    items = []
    for kind, label in T['legend']:
        items.append((kind, label, (22 if kind == 'shield' else 40) + est_width(label, 12)))
    spare = (W - 2 * M - 4 - sum(w for _, _, w in items)) / (len(items) - 1)
    lx = M + 2
    for kind, label, w in items:
        if kind == 'shield':
            add(icon('shield', lx + 8, ly - 4, INK2, 0.95))
            tx = lx + 22
        else:
            col, sw, dash, mk = {'read': (READ, 1.6, '5 4', 'ah-read'), 'local': (LOCAL, 1.6, None, 'ah-local'),
                                 'pub': (INK, 2.4, None, 'ah-pub')}[kind]
            add(line(lx, ly - 4, lx + 30, ly - 4, col, sw, dash, mk))
            tx = lx + 40
        add(text(tx, ly, label, 12, None, INK2, fit=w - (tx - lx) + spare - 8))
        lx += w + spare

    add('</svg>')
    return '\n'.join(o) + '\n'


# ---------------------------------------------------------------- --check
CHECK_JS = """
const out = [];
for (const t of document.querySelectorAll('text[data-fit]')) {
  const w = t.getBBox().width, max = parseFloat(t.dataset.fit);
  out.push({s: t.textContent, w: +w.toFixed(1), max: max, r: +(w / max).toFixed(3)});
}
const pre = document.createElement('pre'); pre.id = 'report';
pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
"""
FALLBACK_CSS = (".s{font-family:Arial,'Hiragino Sans GB','Microsoft YaHei',sans-serif!important}"
                ".m{font-family:'Courier New',monospace!important}")


def find_chrome():
    for c in (os.environ.get('CHROME'),
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
              '/Applications/Chromium.app/Contents/MacOS/Chromium',
              shutil.which('google-chrome'), shutil.which('chromium'), shutil.which('chromium-browser')):
        if c and os.path.exists(c):
            return c
    return None


def measure(svg, chrome, tmp):
    page = os.path.join(tmp, 'check.html')
    with open(page, 'w', encoding='utf-8') as f:
        f.write('<!doctype html><meta charset="utf-8"><body>%s<script>%s</script>' % (svg, CHECK_JS))
    dom = subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-first-run',
                          '--user-data-dir=' + os.path.join(tmp, 'profile'), '--dump-dom', 'file://' + page],
                         capture_output=True, text=True, timeout=120).stdout
    m = re.search(r'<pre id="report">(.*?)</pre>', dom, re.S)
    if not m:
        raise RuntimeError('Chrome 没有返回测量结果')
    return json.loads(html.unescape(m.group(1)))


def check(chrome):
    global EMIT_FIT
    over = 0
    tmp = tempfile.mkdtemp()
    try:
        for lang in ('zh', 'en'):
            EMIT_FIT = True
            svg = build(lang)
            EMIT_FIT = False
            for name, doc in (('系统字体', svg), ('Arial 回退', svg.replace('</style>', FALLBACK_CSS + '</style>'))):
                rows = measure(doc, chrome, tmp)
                bad = [r for r in rows if r['r'] > 1.0]
                tight = [r for r in rows if 0.92 < r['r'] <= 1.0]
                over += len(bad)
                print('%s / %s：量了 %d 段文字，超出 %d，偏紧 %d' % (lang, name, len(rows), len(bad), len(tight)))
                for r in sorted(bad, key=lambda r: -r['r']):
                    print('    超出 %5.1f / %5.1f  %s' % (r['w'], r['max'], r['s']))
    finally:
        EMIT_FIT = False
        shutil.rmtree(tmp, ignore_errors=True)
    return over


if __name__ == '__main__':
    out = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # assets/
    for lang in ('zh', 'en'):
        p = os.path.join(out, 'workflow-%s.svg' % lang)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(build(lang))
        print('写入', os.path.relpath(p), os.path.getsize(p), '字节')
    if '--check' in sys.argv[1:]:
        chrome = find_chrome()
        if not chrome:
            sys.exit('没找到 Chrome/Chromium，可以用环境变量 CHROME 指定路径')
        sys.exit(1 if check(chrome) else 0)
