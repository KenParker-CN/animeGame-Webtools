# -*- coding: utf-8 -*-
"""生成原神角色数据
源（缓存在 $GI_CACHE）：
  gi_yatta_avatar.json  https://gi.yatta.moe/api/v2/chs/avatar  （含元素/武器/星级，正式角色）
产物：src/games/gi/data/avatars.json
格式：{"elements":[...], "types":[...], "rows":[[id, 名称, 星级, 元素, 武器类型, 图标, 地区], ...]}
用法：GI_CACHE=/tmp python3 scripts/gi/gen_avatars.py
"""
import json
import os

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'avatars.json')

ELEM_ZH = {'Fire': '火', 'Water': '水', 'Wind': '风', 'Electric': '雷',
           'Grass': '草', 'Ice': '冰', 'Rock': '岩'}
TYPE_ZH = {
    'WEAPON_SWORD_ONE_HAND': '单手剑',
    'WEAPON_CLAYMORE': '双手剑',
    'WEAPON_POLE': '长柄武器',
    'WEAPON_BOW': '弓',
    'WEAPON_CATALYST': '法器',
}
REGION_ZH = {
    'MONDSTADT': '蒙德', 'LIYUE': '璃月', 'INAZUMA': '稻妻', 'SUMERU': '须弥',
    'FONTAINE': '枫丹', 'NATLAN': '纳塔', 'SNEZHNAYA': '至冬', 'KHAENRIAH': '坎瑞亚',
    'SNEZHNAYA_STAR': '至冬',      # 至冬宫/苍星王廷（6.x 新地区标记）
}
ELEMENTS = ['火', '水', '风', '雷', '草', '冰', '岩', '多']
# 列表接口还没收录的角色，按单条接口补齐
EXTRA_IDS = [10000147, 10000149]
TYPES = ['单手剑', '双手剑', '长柄武器', '弓', '法器']


def main():
    src = json.load(open(os.path.join(CACHE, 'gi_yatta_avatar.json'), encoding='utf-8'))
    items = src['data']['items']

    rows = {}
    for key, v in items.items():
        base = key.split('-')[0]
        iid = int(base)
        if iid in rows:
            rows[iid][3] = '多'          # 旅行者多元素形态合并成一条
            continue
        rows[iid] = [iid, v.get('name', ''), v.get('rank', 0),
                     ELEM_ZH.get(v.get('element'), ''),
                     TYPE_ZH.get(v.get('weaponType'), ''),
                     v.get('icon', ''), REGION_ZH.get(v.get('region'), '')]

    # 列表接口有滞后：新角色（达妮卡 10000147、安娜丝塔夏 10000149）只在单条接口里，
    # 用 EXTRA 兜底，抓不到就跳过，不影响构建
    import urllib.request
    for iid in EXTRA_IDS:
        if iid in rows:
            continue
        try:
            req = urllib.request.Request('https://gi.yatta.moe/api/v2/chs/avatar/%d' % iid,
                                         headers={'User-Agent': 'Mozilla/5.0'})
            v = json.loads(urllib.request.urlopen(req, timeout=20).read().decode('utf-8'))['data']
            if not v.get('name'):
                continue
            rows[iid] = [iid, v.get('name', ''), v.get('rank', 0),
                         ELEM_ZH.get(v.get('element'), ''),
                         TYPE_ZH.get(v.get('weaponType'), ''),
                         v.get('icon', ''), REGION_ZH.get(v.get('region'), '')]
        except Exception as e:
            print('  跳过', iid, e)

    out = sorted(rows.values(), key=lambda r: (-r[2], r[0]))
    data = {'elements': ELEMENTS, 'types': TYPES, 'rows': out}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('角色', len(out), 'bytes', os.path.getsize(OUT))
    for e in ELEMENTS:
        print('  ', e, sum(1 for r in out if r[3] == e))


if __name__ == '__main__':
    main()
