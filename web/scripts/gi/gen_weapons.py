# -*- coding: utf-8 -*-
"""生成原神武器数据
源（缓存在 $GI_CACHE）：
  gi_weapon.json      WeaponExcelConfigData.json   Dimbreath/AnimeGameData ExcelBinOutput/
  gi_tm_medium.json   TextMap_MediumCHS.json       Dimbreath/AnimeGameData TextMap/
产物：src/games/gi/data/weapons.json
格式：{"types":[单手剑...], "rows":[[id, 名称, 星级, 类型, 副属性, 1级基础攻击, 副属性值, 图标, 描述], ...]}
用法：GI_CACHE=/tmp python3 scripts/gi/gen_weapons.py
"""
import json
import os

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'weapons.json')

TYPE_ZH = {
    'WEAPON_SWORD_ONE_HAND': '单手剑',
    'WEAPON_CLAYMORE': '双手剑',
    'WEAPON_POLE': '长柄武器',
    'WEAPON_BOW': '弓',
    'WEAPON_CATALYST': '法器',
}
PROP_ZH = {
    'FIGHT_PROP_CRITICAL': '暴击率',
    'FIGHT_PROP_CRITICAL_HURT': '暴击伤害',
    'FIGHT_PROP_ATTACK_PERCENT': '攻击力',
    'FIGHT_PROP_HP_PERCENT': '生命值',
    'FIGHT_PROP_DEFENSE_PERCENT': '防御力',
    'FIGHT_PROP_ELEMENT_MASTERY': '元素精通',
    'FIGHT_PROP_CHARGE_EFFICIENCY': '元素充能效率',
    'FIGHT_PROP_PHYSICAL_ADD_HURT': '物理伤害加成',
    'FIGHT_PROP_FIRE_ADD_HURT': '火元素伤害加成',
    'FIGHT_PROP_WATER_ADD_HURT': '水元素伤害加成',
    'FIGHT_PROP_WIND_ADD_HURT': '风元素伤害加成',
    'FIGHT_PROP_ELEC_ADD_HURT': '雷元素伤害加成',
    'FIGHT_PROP_ICE_ADD_HURT': '冰元素伤害加成',
    'FIGHT_PROP_ROCK_ADD_HURT': '岩元素伤害加成',
    'FIGHT_PROP_GRASS_ADD_HURT': '草元素伤害加成',
}
TYPES = ['单手剑', '双手剑', '长柄武器', '弓', '法器']
# Excel 还没收录的新专武，用 yatta 单条接口兜底（含 1 级基础攻击与副属性）
EXTRA_IDS = [12517, 15517]


def main():
    w = json.load(open(os.path.join(CACHE, 'gi_weapon.json'), encoding='utf-8'))
    tm = json.load(open(os.path.join(CACHE, 'gi_tm_medium.json'), encoding='utf-8'))

    rows = []
    for x in w:
        if x.get('itemType') != 'ITEM_WEAPON':
            continue
        name = tm.get(str(x.get('nameTextMapHash')), '')
        if not name or not x.get('rankLevel'):
            continue
        base, sub, subv = 0.0, '', 0.0
        for p in (x.get('weaponProp') or []):
            pt = p.get('propType')
            if pt == 'FIGHT_PROP_BASE_ATTACK':
                base = p.get('initValue') or 0
            elif pt and pt != 'FIGHT_PROP_NONE':
                sub = PROP_ZH.get(pt, '')
                subv = p.get('initValue') or 0
        desc = tm.get(str(x.get('descTextMapHash')), '') or ''
        desc = desc.replace('\\r', '').replace('\\n', '\n')
        rows.append([x['id'], name, x['rankLevel'], TYPE_ZH.get(x.get('weaponType'), ''),
                     sub, round(base, 1), round(subv, 4), x.get('icon', ''), desc])

    for wid in EXTRA_IDS:
        if any(r[0] == wid for r in rows):
            continue
        try:
            import urllib.request
            req = urllib.request.Request('https://gi.yatta.moe/api/v2/chs/weapon/%d' % wid,
                                         headers={'User-Agent': 'Mozilla/5.0'})
            d = json.loads(urllib.request.urlopen(req, timeout=20).read().decode('utf-8'))['data']
            if not d.get('name'):
                continue
            base, sub, subv = 0.0, '', 0.0
            for p2 in ((d.get('upgrade') or {}).get('prop') or []):
                pt = p2.get('propType')
                if pt == 'FIGHT_PROP_BASE_ATTACK':
                    base = p2.get('initValue') or 0
                elif pt and pt != 'FIGHT_PROP_NONE':
                    sub = PROP_ZH.get(pt, '')
                    subv = p2.get('initValue') or 0
            rows.append([wid, d['name'], d.get('rank', 0), d.get('type', ''), sub,
                         round(base, 1), round(subv, 4), d.get('icon', ''), d.get('description', '')])
        except Exception as e:
            print('  跳过', wid, e)

    rows.sort(key=lambda r: (-r[2], r[0]))
    data = {'types': TYPES, 'rows': rows}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('武器', len(rows), 'bytes', os.path.getsize(OUT))
    for t in TYPES:
        print('  ', t, sum(1 for r in rows if r[3] == t))


if __name__ == '__main__':
    main()
