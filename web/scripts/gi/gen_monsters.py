#!/usr/bin/env python3
"""原神怪物（/spawn）列表 -> src/games/gi/data/monsters.json
数据：Dimbreath AnimeGameData  MonsterExcelConfigData / MonsterDescribeExcelConfigData + TextMap_MediumCHS
用法：GI_CACHE=/tmp python3 scripts/gi/gen_monsters.py
"""
import json, os

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'monsters.json')

mon = json.load(open(os.path.join(CACHE, 'gmon.json'), encoding='utf-8'))
desc = json.load(open(os.path.join(CACHE, 'gdesc.json'), encoding='utf-8'))
tm = json.load(open(os.path.join(CACHE, 'gi_tm_medium.json'), encoding='utf-8'))

DESC = {d['id']: d for d in desc}
TYPE_ZH = {
    'MONSTER_BOSS': '首领',
    'MONSTER_ORDINARY': '普通',
}
TYPE_ORDER = ['MONSTER_BOSS', 'MONSTER_ORDINARY']

def resolve(did):
    """describeId 两种写法：直接是 desc.id（101/10101），或 6 位以上编码的 //100 结果"""
    if not did:
        return None
    if did in DESC:
        return did
    if did // 100 in DESC:
        return did // 100
    return None

groups = {}
for m in mon:
    rid = resolve(m.get('describeId'))
    d = DESC.get(rid) if rid else None
    if not d:
        continue
    name = tm.get(str(d.get('nameTextMapHash')))
    if not name:
        continue
    g = groups.setdefault(d['id'], {
        'did': d['id'], 'name': name, 'icon': d.get('icon') or '',
        'types': set(), 'ids': []
    })
    t = m.get('type')
    if t in TYPE_ZH:
        g['types'].add(t)
    g['ids'].append(m['id'])

rows = []
for g in groups.values():
    ts = [t for t in TYPE_ORDER if t in g['types']] or ['MONSTER_ORDINARY']
    if len(g['ids']) == 0:
        continue
    rows.append([g['did'], g['name'], g['icon'], ts[0], sorted(g['ids'])])

rows.sort(key=lambda r: (TYPE_ORDER.index(r[3]), r[0]))
out = {
    'types': TYPE_ORDER,
    'typeZh': TYPE_ZH,
    'rows': rows,
}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print('种类', len(rows), '变体', sum(len(r[4]) for r in rows), 'bytes', os.path.getsize(OUT))
print(Counter(r[3] for r in rows))
print(rows[:3])
