#!/usr/bin/env python3
"""原神怪物（/spawn）列表 -> src/games/gi/data/monsters.json

数据源（三合一）：
  1. MonsterExcelConfigData        —— Grasscutter 认的 monsterId（spawn 唯一有效 id）
  2. MonsterDescribeExcelConfigData + TextMap_MediumCHS —— 老怪中文名（含「地方传奇」「历经百战」，覆盖到 6.0）
  3. yatta 图鉴 /api/v2/chs/monster —— 6.x 新怪 + 环境生物的名字、图标、族群分类

名字解析顺序（按 monsterId）：yatta[id] → desc 名(describeId) → yatta[describeId] → desc 名(id) → yatta[describeId//100]
用法：GI_CACHE=/tmp python3 scripts/gi/gen_monsters.py
缓存文件：gmon.json / gdesc.json / gi_tm_medium.json / gi_yatta_mon.json
"""
import json, os, urllib.request

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'monsters.json')

GL = 'https://gitlab.com/api/v4/projects/53216109/repository/files/'
FILES = {
    'gmon.json': GL + 'ExcelBinOutput%2FMonsterExcelConfigData.json/raw?ref=master',
    'gdesc.json': GL + 'ExcelBinOutput%2FMonsterDescribeExcelConfigData.json/raw?ref=master',
    'gi_tm_medium.json': GL + 'TextMap%2FTextMap_MediumCHS.json/raw?ref=master',
    'gi_yatta_mon.json': 'https://gi.yatta.moe/api/v2/chs/monster',
}


def load(name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return json.load(open(p, encoding='utf-8'))
    req = urllib.request.Request(FILES[name], headers={'User-Agent': 'Mozilla/5.0'})
    data = json.load(urllib.request.urlopen(req, timeout=300))
    json.dump(data, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return data


mon = load('gmon.json')
desc = load('gdesc.json')
tm = load('gi_tm_medium.json')
yatta = load('gi_yatta_mon.json')

DESC = {d['id']: d for d in desc}
YT = yatta['data']['items']
YTYPE_ZH = dict(yatta['data']['types'])
YTYPE_ZH.update({'LEGEND': '地方传奇', 'HUNDRED': '历经百战'})

ORDER = ['BOSS', 'LEGEND', 'HUNDRED', 'HILICHURL', 'ABYSS', 'FATUI', 'AUTOMATRON', 'BEAST',
         'ELEMENTAL', 'HUMAN', 'AVIARY', 'ANIMAL', 'FISH', 'CRITTER']
ORDER = [t for t in ORDER if t in YTYPE_ZH] + [t for t in YTYPE_ZH if t not in ORDER]

MON_TYPE = {'MONSTER_BOSS': 'BOSS', 'MONSTER_ENV_ANIMAL': 'CRITTER', 'MONSTER_FISH': 'FISH'}
SKIP_MON_TYPE = {'MONSTER_PARTNER'}


def resolve(did):
    """describeId 两种写法：直接是 desc.id，或 6 位以上编码的 //100 结果"""
    if not did:
        return None
    if did in DESC:
        return did
    if did // 100 in DESC:
        return did // 100
    return None


def desc_name(did):
    rid = resolve(did)
    d = DESC.get(rid) if rid else None
    if not d:
        return None
    return tm.get(str(d.get('nameTextMapHash')))


def tag(name):
    if name.startswith('地方传奇'):
        return 'LEGEND'
    if name.startswith('历经百战'):
        return 'HUNDRED'
    return None


entries = {}   # monsterId -> (name, icon, typeKey)
for m in mon:
    t = m.get('type')
    if t in SKIP_MON_TYPE:
        continue
    mid = m['id']
    did = m.get('describeId') or 0
    yt = YT.get(str(mid)) or YT.get(str(did))

    rid = resolve(did)
    old = desc_name(did)
    old_icon = (DESC.get(rid) or {}).get('icon') if rid else None
    name = icon = None
    # 「地方传奇」「历经百战」这类活动前缀只在 desc 名里有，优先保留
    if old and tag(old):
        name, icon = old, old_icon
    elif yt:
        name, icon = yt['name'], yt['icon']
    elif old:
        name, icon = old, old_icon
    if not name:
        yt2 = YT.get(str(did // 100))
        if yt2:
            name, icon = yt2['name'], yt2['icon']
    if not name or 'test' in name.lower() or set(name) <= {'？', '?'}:
        continue

    tk = tag(name) or (yt['type'] if yt and yt['type'] in YTYPE_ZH else MON_TYPE.get(t, 'CRITTER'))
    entries[mid] = (name, icon or '', tk)

# yatta 有、Monster 表没有的 id（新版本未出 / 部分 id 偏移的老怪）：同名的跳过，避免重复
known = {e[0] for e in entries.values()}
for k, v in YT.items():
    if int(k) in entries or v['name'] in known:
        continue
    entries[int(k)] = (v['name'], v['icon'], tag(v['name']) or v['type'])

groups = {}
for mid, (name, icon, tk) in entries.items():
    g = groups.setdefault((name, tk), {'name': name, 'icon': icon, 'tk': tk, 'ids': []})
    if not g['icon']:
        g['icon'] = icon
    g['ids'].append(mid)

rows = []
for g in groups.values():
    ids = sorted(g['ids'])
    rows.append([ids[0], g['name'], g['icon'], g['tk'], ids])

rows.sort(key=lambda r: (ORDER.index(r[3]), r[1], r[0]))
out = {'types': ORDER, 'typeZh': YTYPE_ZH, 'rows': rows}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

from collections import Counter
print('种类', len(rows), '变体', sum(len(r[4]) for r in rows), 'bytes', os.path.getsize(OUT))
print({YTYPE_ZH[k]: v for k, v in Counter(r[3] for r in rows).items()})
print('地方传奇', [r[1] for r in rows if r[3] == 'LEGEND'])
print('历经百战', sum(1 for r in rows if r[3] == 'HUNDRED'))
