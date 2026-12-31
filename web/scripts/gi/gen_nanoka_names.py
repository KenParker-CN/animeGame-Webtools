# -*- coding: utf-8 -*-
"""用 nanoka 的中文名统一各类目「名称」字段（词条与数值仍由 yatta / Dimbreath 提供）

源（自动探测版本，缓存在 $GI_CACHE）：
  https://gi.nanoka.cc/                        首页里提取当前数据版本号
  https://static.nanoka.cc/gi/<ver>/character.json
  https://static.nanoka.cc/gi/<ver>/weapon.json
  https://static.nanoka.cc/gi/<ver>/artifact.json   套装名取 set 里第一条的 name.zh
  https://static.nanoka.cc/gi/<ver>/monster.json
  https://static.nanoka.cc/gi/<ver>/zh/item.json
  https://static.nanoka.cc/gi/<ver>/zh/beyond/item.json

产物：
  src/games/gi/data/nanoka_names.json        {ver, avatar{}, weapon{}, relic{}, monster{}, item{}}
  avatars.json / weapons.json / relics.json / monsters.json / items.json 的名称字段就地覆盖

覆盖规则：
  - nanoka 有对照 且 与原名的不同 → 改成 nanoka 名
  - 原名以 "(test)" 开头：前缀是占位名（如「武器-长柄」「穿模测试」）且 nanoka 有正式名 → 换成正式名（去掉 test 标记）；
    前缀后面本来就是真名（如「旅行者·男」）→ 保留原样，不丢区分
  - nanoka 无对照 → 保留原名

用法：GI_CACHE=/tmp python3 scripts/gi/gen_nanoka_names.py
注意：本目录其它 gen_*.py 会重写数据文件，跑完之后需要再跑一次本脚本。
"""
import json
import os
import re
import urllib.request

CACHE = os.environ.get('GI_CACHE', '/tmp')
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', '..', 'src', 'games', 'gi', 'data'))
UA = {'User-Agent': 'Mozilla/5.0'}


def get(url, name):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path) or os.path.getsize(path) < 128:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        open(path, 'wb').write(raw)
    return json.load(open(path, encoding='utf-8'))


def detect_version():
    """从 gi.nanoka.cc 首页里抓数据版本号，例如 7.3.52"""
    path = os.path.join(CACHE, 'nk_gi_home.html')
    if not os.path.exists(path) or os.path.getsize(path) < 1024:
        raw = urllib.request.urlopen(urllib.request.Request('https://gi.nanoka.cc/', headers=UA), timeout=60).read()
        open(path, 'wb').write(raw)
    html = open(path, encoding='utf-8', errors='ignore').read()
    m = re.search(r'static\.nanoka\.cc/gi/([0-9.]+)/', html)
    if not m:
        raise SystemExit('未能从 nanoka 首页识别版本号')
    return m.group(1)


def main():
    ver = detect_version()
    base = 'https://static.nanoka.cc/gi/%s/' % ver
    char = get(base + 'character.json', 'nk_%s_character.json' % ver)
    weap = get(base + 'weapon.json', 'nk_%s_weapon.json' % ver)
    arti = get(base + 'artifact.json', 'nk_%s_artifact.json' % ver)
    mons = get(base + 'monster.json', 'nk_%s_monster.json' % ver)
    item1 = get(base + 'zh/item.json', 'nk_%s_zh_item.json' % ver)
    item2 = get(base + 'zh/beyond/item.json', 'nk_%s_zh_beyond_item.json' % ver)

    names = {'ver': ver, 'avatar': {}, 'weapon': {}, 'relic': {}, 'monster': {}, 'item': {}}
    for k, v in char.items():
        if k.split('-')[0].isdigit() and v.get('zh'):
            names['avatar'][k.split('-')[0]] = v['zh']
    for k, v in weap.items():
        if k.isdigit() and v.get('zh'):
            names['weapon'][k] = v['zh']
    for k, v in arti.items():
        s = v.get('set') or {}
        if k.isdigit() and s:
            zh = (s[list(s)[0]].get('name') or {}).get('zh')
            if zh:
                names['relic'][k] = zh
    for k, v in mons.items():
        if k.isdigit() and v.get('zh'):
            names['monster'][k] = v['zh']
    for src in (item1, item2):
        for k, v in src.items():
            if k.isdigit() and isinstance(v, dict) and v.get('name'):
                names['item'][k] = v['name']

    open(os.path.join(DATA, 'nanoka_names.json'), 'w', encoding='utf-8').write(
        json.dumps(names, ensure_ascii=False, separators=(',', ':')))

    log = []

    PLACEHOLDER = re.compile(r'(^(武器|角色|物品|怪物)[-－]|测试|空武器)')

    def apply(filename, table_key, rows, keep_test=True):
        table = names[table_key]
        for r in rows:
            key, cur = str(r[0]), str(r[1])
            new = table.get(key)
            if not new or new == cur:
                continue
            if keep_test and cur.startswith('(test)'):
                base = cur[6:].strip()
                # 占位名（武器-长柄 / 穿模测试 …）有正式名就换掉；真名后缀保留
                if not PLACEHOLDER.search(base) or new == base:
                    continue
            r[1] = new
            log.append((filename, key, cur, new))

    def load(fn):
        return json.load(open(os.path.join(DATA, fn), encoding='utf-8'))

    def save(fn, d):
        open(os.path.join(DATA, fn), 'w', encoding='utf-8').write(
            json.dumps(d, ensure_ascii=False, separators=(',', ':')))

    files = {}
    for fn, key, field in [('avatars.json', 'avatar', 'rows'), ('weapons.json', 'weapon', 'rows'),
                           ('relics.json', 'relic', 'rows'), ('monsters.json', 'monster', 'rows')]:
        d = load(fn)
        apply(fn, key, d[field])
        files[fn] = d

    d = load('items.json')
    apply('items.json', 'item', d['items'])
    files['items.json'] = d

    for fn, d in files.items():
        save(fn, d)

    # 武器被动名：列表 json 里没有，要走单条详情 zh/weapon/<id>.json 的 refinement.name
    sync_effect_names(ver, log)

    print('nanoka 版本 %s；名表 avatar %d / weapon %d / relic %d / monster %d / item %d'
          % (ver, len(names['avatar']), len(names['weapon']), len(names['relic']),
             len(names['monster']), len(names['item'])))
    print('改名 %d 条：' % len(log))
    for row in log:
        print('  %-13s %-8s %s  ->  %s' % row)


def sync_effect_names(ver, log):
    """weapon_effects.json 的被动名同样以 nanoka 为准（占位名如「7.4长柄」也会被正式名替换）"""
    path = os.path.join(DATA, 'weapon_effects.json')
    eff = json.load(open(path, encoding='utf-8'))
    base = 'https://static.nanoka.cc/gi/%s/zh/weapon/%%s.json' % ver
    changed = 0
    for wid in sorted(eff, key=lambda x: int(x) if x.isdigit() else 0):
        try:
            d = get(base % wid, 'nk_%s_eff_%s.json' % (ver, wid))
        except Exception:
            continue
        ref = (d.get('refinement') or {})
        new = ((ref.get('1') or {}).get('name') or '').strip()
        cur = (eff[wid].get('n') or '').strip()
        if new and new != cur:
            eff[wid]['n'] = new
            log.append(('weapon_effects', wid, cur, new))
            changed += 1
    if changed:
        open(path, 'w', encoding='utf-8').write(
            json.dumps(eff, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    main()
