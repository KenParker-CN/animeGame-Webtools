# -*- coding: utf-8 -*-
"""生成原神（Grasscutter）物品数据
源：
  MaterialExcelConfigData.json  https://gitlab.com/Dimbreath/AnimeGameData  ExcelBinOutput/
  TextMapCHS.json               同名仓库 TextMap/
产物：src/games/gi/data/items.json
格式：{"types":{key:中文}, "items":[[id, 名称, 子类, 星级, 图标, 描述, 堆叠上限], ...]}
用法：GI_CACHE=/tmp python3 scripts/gi/gen_items.py
"""
import json
import os

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'items.json')

# 子类中文名（按 materialType）
TYPE_ZH = {
    'MATERIAL_QUEST': '任务物品',
    'MATERIAL_FOOD': '食物',
    'MATERIAL_SPICE_FOOD': '食物',
    'MATERIAL_CONSUME': '消耗品',
    'MATERIAL_CONSUME_BATCH_USE': '消耗品',
    'MATERIAL_AVATAR_MATERIAL': '角色培养',
    'MATERIAL_AVATAR_TALENT_MATERIAL': '命之座',
    'MATERIAL_TALENT': '命之座',        # 该表里 117 条是「XX的命星」，7 条是「XX的记忆」，下面按名字再分
    'MATERIAL_AVATAR_TRACE': '游迹',     # 角色走动拖尾
    'MATERIAL_AVATAR': '角色相关',
    'MATERIAL_EXCHANGE': '地区特产',
    'MATERIAL_NAMECARD': '名片',
    'MATERIAL_FURNITURE_FORMULA': '家具图纸',
    'MATERIAL_FURNITURE_SUITE_FORMULA': '家具图纸',
    'MATERIAL_GCG_CARD': '七圣召唤',
    'MATERIAL_GCG_CARD_FACE': '七圣召唤',
    'MATERIAL_GCG_CARD_BACK': '七圣召唤',
    'MATERIAL_GCG_FIELD': '七圣召唤',
    'MATERIAL_BGM': '尘歌壶唱片',
    'MATERIAL_WOOD': '木材',
    'MATERIAL_HOME_SEED': '种子',
    'MATERIAL_PHOTOGRAPH_POSE': '拍照姿势',
    'MATERIAL_WEAPON_EXP_STONE': '武器强化',
    'MATERIAL_WEAPON_SKIN': '武器外观',
    'MATERIAL_RELIQUARY_MATERIAL': '圣遗物强化',
    'MATERIAL_ELEM_CRYSTAL': '贵重物品',
    'MATERIAL_FISH_BAIT': '钓鱼相关',
    'MATERIAL_FISH_ROD': '钓鱼相关',
    'MATERIAL_WIDGET': '小道具',
    'MATERIAL_CHEST': '宝箱',
    'MATERIAL_COSTUME': '衣装',
    'MATERIAL_FLYCLOAK': '风之翼',
    'MATERIAL_NOTICE_ADD_HP': '食物',   # 采集类回血食物（苹果、日落果等）
}

# 展示顺序（大的在前）
ORDER = ['虚拟物品', '树脂', '衣装', '武器外观', '风之翼', '圣遗物强化',
         '角色培养', '经验书', '命之座', '游迹', '天赋记忆', '食物', '消耗品', '地区特产',
         '贵重物品', '神瞳', '能量球', '钓鱼相关', '小道具', '武器强化', '木材', '种子', '名片',
         '家具图纸', '七圣召唤', '尘歌壶唱片', '拍照姿势', '任务物品', '宝箱', '其他',
         '角色相关']   # 废弃角色 id，放最后

# 常用物品置顶优先级（组内 & 「全部」视图最前面）
PRIORITY = [202, 201, 203, 204, 221, 222, 106, 101, 102, 105, 107]

# 神瞳 / 地区供奉收集物（原归「元素结晶→贵重物品」，单独成组更常用）
SHENTONG_IDS = {101644, 107001, 107003, 107010, 107011, 107014, 107015, 107016, 107017,
                107023, 107026, 107028, 107030}
# 树脂（刷本核心资源，从虚拟物品/消耗品里单列）
RESIN_IDS = {106, 107009, 107012, 220007}

# 映射成 itemType 层（Grasscutter 的 /give 不看子类，这里只用于 UI 分组）
VIRTUAL_ZH = '虚拟物品'


def main():
    mat = json.load(open(os.path.join(CACHE, 'gi_material.json'), encoding='utf-8'))
    tm = json.load(open(os.path.join(CACHE, 'gi_tm_medium.json'), encoding='utf-8'))

    items = []
    counts = {}
    for it in mat:
        if it.get('isHidden'):
            continue
        iid = it.get('id')
        name = tm.get(str(it.get('nameTextMapHash')), '')
        if not iid or not name:
            continue
        desc = tm.get(str(it.get('descTextMapHash')), '') or ''
        desc = desc.replace('\\r', '').replace('\\n', '\n')
        sub = TYPE_ZH.get(it.get('materialType'), '其他')
        # 命星归「命之座」，天赋记忆单独成组（两者同在 MATERIAL_TALENT 表里）
        if sub == '命之座' and name.endswith('的记忆'):
            sub = '天赋记忆'
        # id 段规则：经验书 / 能量球
        if 104001 <= iid <= 104003:
            sub = '经验书'
        elif 2001 <= iid <= 2034:
            sub = '能量球'
        if it.get('itemType') == 'ITEM_VIRTUAL':
            sub = VIRTUAL_ZH
        if iid in SHENTONG_IDS:
            sub = '神瞳'
        elif iid in RESIN_IDS:
            sub = '树脂'
        counts[sub] = counts.get(sub, 0) + 1
        items.append([iid, name, sub, it.get('rankLevel') or 0, it.get('icon') or '', desc,
                      it.get('stackLimit') or 0])

    items.sort(key=lambda r: (ORDER.index(r[2]) if r[2] in ORDER else 99, r[0]))
    types = [k for k in ORDER if k in counts] + ([VIRTUAL_ZH] if VIRTUAL_ZH in counts else [])
    for k in counts:
        if k not in types:
            types.append(k)

    data = {'types': types, 'counts': counts, 'items': items}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    size = os.path.getsize(OUT)
    print('items', len(items), 'types', len(types), 'bytes', size)
    for k in types:
        print('  ', k, counts.get(k, 0))


if __name__ == '__main__':
    main()
