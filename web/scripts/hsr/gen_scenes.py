#!/usr/bin/env python3
"""崩铁场景（MazePlane）列表 -> src/games/hsr/data/scenes.json
数据：Dimbreath/turnbasedgamedata  ExcelOutput/MazePlane.json + TextMap/TextMapCHS.json
用法：python3 scripts/hsr/gen_scenes.py   （缓存默认 /tmp/mazeplane.json /tmp/sr_tm.json）
"""
import json, os

CACHE = os.environ.get('GI_CACHE', '/tmp')
PLANE = os.path.join(CACHE, 'mazeplane.json')
TM = os.path.join(CACHE, 'sr_tm.json')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'hsr', 'data', 'scenes.json')

mp = json.load(open(PLANE, encoding='utf-8'))
ent = json.load(open(os.path.join(CACHE, 'srx_MapEntrance.json'), encoding='utf-8'))
tm = json.load(open(TM, encoding='utf-8'))

ORDER = ['Town', 'Train', 'Raid', 'Maze', 'Rogue']
# 上游 TextMap 是拼接占位符的场景，按游戏内实际名称修正
NAME_FIX = {10341: '晖长石号'}
rows = []
for p in mp:
    h = (p.get('PlaneName') or {}).get('Hash')
    name = NAME_FIX.get(p['PlaneID']) or (tm.get(str(h)) if h else None)
    if not name or '{' in name:
        continue
    t = p.get('PlaneType')
    if t not in ORDER:
        continue
    floors = p.get('FloorIDList') or []
    rows.append([p['PlaneID'], name, t, p.get('StartFloorID'), floors])

rows.sort(key=lambda r: (ORDER.index(r[2]), r[0]))

# 入口点：MapEntrance -> planeId: [entryId...]（/scene entry <id> 精确落锚点）
entries = {}
for e in ent:
    entries.setdefault(str(e['PlaneID']), []).append(e['ID'])
for k in entries:
    entries[k].sort()

out = {'types': ORDER, 'rows': rows, 'entries': entries}
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('场景', len(rows), 'bytes', os.path.getsize(OUT))
from collections import Counter
print(Counter(r[2] for r in rows))
