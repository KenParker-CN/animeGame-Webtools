#!/usr/bin/env python3
"""原神任务（/quest add|finish）列表 -> src/games/gi/data/quests.json

数据源（Dimbreath/animegamedata2，main 分支）：
  1. MainQuestExcelConfigData —— 主任务（mainId）与任务名 hash、类型（WQ/LQ/EQ/IQ）
  2. QuestExcelConfigData     —— 子任务（subId）+ 步骤描述，Grasscutter 的 /quest 只认 subId
  3. QuestCodexExcelConfigData —— 主任务 ↔ 章节映射，用于把无 type 的主线任务归到「主线」
  4. TextMapCHS               —— 官方中文名与步骤描述

产物：
  { "types": [...], "rows": [[mainId, 标题, typeIdx, 首个subId, 子任务数]],
    "steps": { "<mainId>": [[subId, 步骤描述], ...] } }

用法：GI_CACHE=/tmp python3 scripts/gi/gen_quests.py
缓存：gmainq73.json / gquest73.json / gcodex73.json / gi_tm_chs73.json
"""
import collections
import json
import os
import re
import urllib.request

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'quests.json')

GL = 'https://gitlab.com/api/v4/projects/83871005/repository/files/'   # Dimbreath/animegamedata2
FILES = {
    'gmainq73.json': GL + 'ExcelBinOutput%2FMainQuestExcelConfigData.json/raw?ref=main',
    'gquest73.json': GL + 'ExcelBinOutput%2FQuestExcelConfigData.json/raw?ref=main',
    'gcodex73.json': GL + 'ExcelBinOutput%2FQuestCodexExcelConfigData.json/raw?ref=main',
    'gi_tm_chs73.json': GL + 'TextMap%2FTextMapCHS.json/raw?ref=main',
}

TYPES = ['主线', '世界任务', '传说任务', '活动', '邀约', '其他']
# 上游任务名尾部会带 $HIDDEN / $UNRELEASED 这类内部标记，翻译成中文标注
MARK = {'$HIDDEN': '（隐藏）', '$UNRELEASED': '（未上线）'}
MARK_RE = re.compile(r'\$(HIDDEN|UNRELEASED)')
TYPE_OF = {'WQ': '世界任务', 'LQ': '传说任务', 'EQ': '活动', 'IQ': '邀约'}


def load(name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return json.load(open(p, encoding='utf-8'))
    req = urllib.request.Request(FILES[name], headers={'User-Agent': 'Mozilla/5.0'})
    data = json.load(urllib.request.urlopen(req, timeout=600))
    json.dump(data, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return data


main_q = load('gmainq73.json')
sub_q = load('gquest73.json')
codex = load('gcodex73.json')
tm = load('gi_tm_chs73.json')


def tx(h):
    return tm.get(str(h), '') if h else ''


# 主任务 -> 子任务（按 order 排序）
subs = collections.defaultdict(list)
for x in sub_q:
    subs[x['mainId']].append((x.get('order') or 0, x['subId'], x.get('stepDescTextMapHash')))
for k in subs:
    subs[k].sort()

# 主任务在任务图鉴里出现过的，视为主线（主线这条数据表不带 type）
codex_mains = {x['parentQuestId'] for x in codex if x.get('parentQuestId') and not x.get('isDisuse')}

rows = []
steps = {}
for m in main_q:
    title = MARK_RE.sub(lambda g: MARK.get('$' + g.group(1), ''), tx(m.get('titleTextMapHash'))).strip()
    if not title:          # 已被上游删掉 / 无中文本地化的条目直接跳过
        continue
    mid = m['id']
    t = m.get('type')
    if t:
        typ = TYPE_OF.get(t, '其他')
    else:
        typ = '主线' if mid in codex_mains else '其他'
    ss = subs.get(mid, [])
    rows.append([mid, title, TYPES.index(typ), ss[0][1] if ss else 0, len(ss)])
    if ss:
        steps[str(mid)] = [[s[1], (tx(s[2]) or '')[:60]] for s in ss]

rows.sort(key=lambda r: (r[2], -len(r[4]) if False else r[0]))
data = {'types': TYPES, 'rows': rows, 'steps': steps}
json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

cnt = collections.Counter(TYPES[r[2]] for r in rows)
print('rows %d / 可接取 %d / %s' % (len(rows), len(steps), dict(cnt)))
