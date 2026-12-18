#!/usr/bin/env python3
"""从 genshin-db 提取各套装 5 个部位的故事长文 -> src/games/gi/data/relic_stories.json"""
import json, os, sys

SRC = os.environ.get('GDB', '/tmp/gdx/package/src/min/data.min.json')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'relic_stories.json')
PARTS = ['flower', 'plume', 'sands', 'goblet', 'circlet']

d = json.load(open(SRC, encoding='utf-8'))['data']['ChineseSimplified']['artifacts']
out = {}
for key, a in d.items():
    sid = a.get('id')
    if not sid:
        continue
    stories = []
    for p in PARTS:
        v = a.get(p) or {}
        stories.append((v.get('story') or '').strip())
    if any(stories):
        out[str(sid)] = stories
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
tot = sum(len(s) for v in out.values() for s in v)
print('套数', len(out), '字数', tot, 'bytes', os.path.getsize(OUT))
