#!/usr/bin/env python3
"""原神怪物（/spawn）列表 -> src/games/gi/data/monsters.json
数据源：yatta 图鉴 https://gi.yatta.moe/api/v2/chs/monster
（旧方案 MonsterDescribeExcelConfigData + TextMap 只覆盖到 6.0，6.x 新怪与环境生物全部缺失，已弃用）
用法：GI_CACHE=/tmp python3 scripts/gi/gen_monsters.py
"""
import json, os, urllib.request

CACHE = os.environ.get('GI_CACHE', '/tmp')
URL = 'https://gi.yatta.moe/api/v2/chs/monster'
SRC = os.path.join(CACHE, 'gi_yatta_mon.json')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'monsters.json')


def load():
    if os.path.exists(SRC) and os.path.getsize(SRC) > 1000:
        return json.load(open(SRC, encoding='utf-8'))
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
    data = json.load(urllib.request.urlopen(req, timeout=60))
    json.dump(data, open(SRC, 'w', encoding='utf-8'), ensure_ascii=False)
    return data


d = load()['data']
items = d['items']
TYPE_ZH = d['types']

ORDER = ['BOSS', 'HILICHURL', 'ABYSS', 'FATUI', 'AUTOMATRON', 'BEAST',
         'ELEMENTAL', 'HUMAN', 'AVIARY', 'ANIMAL', 'FISH', 'CRITTER']
ORDER = [t for t in ORDER if t in TYPE_ZH] + [t for t in TYPE_ZH if t not in ORDER]

# 同名同族群的多个 id 合成一组（多地区/多形态），组名用最短 id
groups = {}
for k, v in items.items():
    g = groups.setdefault((v['name'], v['type']), {'name': v['name'], 'type': v['type'], 'icon': v['icon'], 'ids': []})
    g['ids'].append(int(k))

rows = []
for g in groups.values():
    ids = sorted(g['ids'])
    rows.append([ids[0], g['name'], g['icon'], g['type'], ids])

rows.sort(key=lambda r: (ORDER.index(r[3]), r[1], r[0]))
out = {'types': ORDER, 'typeZh': TYPE_ZH, 'rows': rows}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

from collections import Counter
print('种类', len(rows), '变体', sum(len(r[4]) for r in rows), 'bytes', os.path.getsize(OUT))
print({TYPE_ZH[k]: v for k, v in Counter(r[3] for r in rows).items()})
print([r[:2] for r in rows[:3]], [r[:2] for r in rows[-3:]])
