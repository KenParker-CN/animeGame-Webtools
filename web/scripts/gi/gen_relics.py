# -*- coding: utf-8 -*-
"""生成原神圣遗物数据
源（缓存在 $GI_CACHE）：
  relic_api.json                     https://gi.yatta.moe/api/v2/chs/reliquary  套装名/星级/2件4件效果/图标
  gi_ReliquaryExcelConfigData.json   单件（id/部位/图标/星级/mainPropDepotId）
  gi_ReliquaryMainPropExcelConfigData.json  主词条池
  gi_ReliquaryAffixExcelConfigData.json     副词条池
  gi_ReliquarySetExcelConfigData.json       套装（用于筛掉未上线套装）
产物：src/games/gi/data/relics.json
格式：{"parts":[...], "mainProps":{"花":[[id,名称],...]}, "rows":[[setId,名称,星级,图标,2件,4件,花id,羽id,沙id,杯id,冠id]]}
用法：GI_CACHE=/tmp python3 scripts/gi/gen_relics.py
"""
import json
import os
import re

CACHE = os.environ.get('GI_CACHE', '/tmp')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'games', 'gi', 'data', 'relics.json')

# 图标后缀 → 部位（_1 空之杯 … _5 时之沙）
SUFFIX_PART = {'4': '生之花', '2': '死之羽', '5': '时之沙', '1': '空之杯', '3': '理之冠'}
PARTS = ['生之花', '死之羽', '时之沙', '空之杯', '理之冠']

PROP_ZH = {
    'FIGHT_PROP_HP': '生命值',
    'FIGHT_PROP_HP_PERCENT': '生命值%',
    'FIGHT_PROP_ATTACK': '攻击力',
    'FIGHT_PROP_ATTACK_PERCENT': '攻击力%',
    'FIGHT_PROP_DEFENSE': '防御力',
    'FIGHT_PROP_DEFENSE_PERCENT': '防御力%',
    'FIGHT_PROP_CHARGE_EFFICIENCY': '元素充能效率',
    'FIGHT_PROP_ELEMENT_MASTERY': '元素精通',
    'FIGHT_PROP_CRITICAL': '暴击率',
    'FIGHT_PROP_CRITICAL_HURT': '暴击伤害',
    'FIGHT_PROP_HEAL_ADD': '治疗加成',
    'FIGHT_PROP_PHYSICAL_ADD_HURT': '物理伤害加成',
    'FIGHT_PROP_FIRE_ADD_HURT': '火元素伤害加成',
    'FIGHT_PROP_WATER_ADD_HURT': '水元素伤害加成',
    'FIGHT_PROP_WIND_ADD_HURT': '风元素伤害加成',
    'FIGHT_PROP_ELEC_ADD_HURT': '雷元素伤害加成',
    'FIGHT_PROP_ICE_ADD_HURT': '冰元素伤害加成',
    'FIGHT_PROP_ROCK_ADD_HURT': '岩元素伤害加成',
    'FIGHT_PROP_GRASS_ADD_HURT': '草元素伤害加成',
}
# 各部位实际能出的主词条（固定值只出在花/羽；沙/杯/冠的固定值条目与“受治疗加成”是废数据）
PART_MAIN_IDS = {
    '生之花': [14001],
    '死之羽': [12001],
    '时之沙': [10002, 10004, 10006, 10007, 10008],
    '空之杯': [15002, 15004, 15006, 15007, 15008, 15009, 15010, 15011, 15012, 15013, 15014, 15015],
    '理之冠': [13002, 13004, 13006, 13007, 13008, 13009, 13010],
}

ICON_RE = re.compile(r'UI_RelicIcon_(\d+)_(\d)')

# 套装字段 → 部位
EQUIP_PART = {
    'EQUIP_BRACER': '生之花', 'EQUIP_NECKLACE': '死之羽', 'EQUIP_SHOES': '时之沙',
    'EQUIP_RING': '空之杯', 'EQUIP_DRESS': '理之冠',
}


# 6.x 新套装：Excel 与 yatta 都还没有单件 id，id 段按「每套 10 个，前 5 个 5★」的规律推出
# 后缀映射 1=空之杯 2=死之羽 3=理之冠 4=生之花 5=时之沙
EXTRA_OFFSET = {'空之杯': 0, '死之羽': 1, '理之冠': 2, '生之花': 3, '时之沙': 4}
EXTRA_SETS = {
    15047: ('血红之证',      23841),
    15048: ('炉火融炼之心',  23851),
    15049: ('肇史之遗',      23861),
    15050: ('遥天奉翠华引',  23871),
}


def rank_from_max_level(mx):
    return 5 if (mx or 0) >= 21 else 4


def fetch_suit(sid):
    """Excel 还没收录的新套装：单条接口返回 suit（各部位件 id / maxLevel）"""
    import urllib.request
    req = urllib.request.Request('https://gi.yatta.moe/api/v2/chs/reliquary/%d' % sid,
                                 headers={'User-Agent': 'Mozilla/5.0'})
    return json.loads(urllib.request.urlopen(req, timeout=20).read().decode('utf-8'))['data']


def main():
    sets = json.load(open(os.path.join(CACHE, 'relic_api.json'), encoding='utf-8'))['data']['items']
    items = json.load(open(os.path.join(CACHE, 'gi_ReliquaryExcelConfigData.json'), encoding='utf-8'))
    mains = json.load(open(os.path.join(CACHE, 'gi_ReliquaryMainPropExcelConfigData.json'), encoding='utf-8'))
    affix_tbl = json.load(open(os.path.join(CACHE, 'gi_ReliquaryAffixExcelConfigData.json'), encoding='utf-8'))
    tm = json.load(open(os.path.join(CACHE, 'gi_tm_medium.json'), encoding='utf-8'))
    rec_by_id = {x['id']: x for x in items}

    def text_of(it):
        if not it:
            return ['', '']
        return [tm.get(str(it.get('nameTextMapHash')), ''), tm.get(str(it.get('descTextMapHash')), '')]
    # 以游戏数据里真实存在的套装为准：yatta 有些未上线套装（15047-15050 等）没有单件 id，无法生成指令
    set_ids = {x['setId'] for x in json.load(open(os.path.join(CACHE, 'gi_ReliquarySetExcelConfigData.json'), encoding='utf-8'))}

    # 部位 → 主词条
    mid2prop = {x['id']: x['propType'] for x in mains}
    main_props = {}
    for part, ids in PART_MAIN_IDS.items():
        main_props[part] = [[i, PROP_ZH.get(mid2prop.get(i), str(i))] for i in ids]

    # 副词条：5 星档（depotId 501）共 10 类 × 4 档
    def fmt_val(pt, v):
        return (str(round(v * 100, 1)) + '%') if v < 1 else str(round(v, 1)).rstrip('0').rstrip('.')

    # 每个星级有自己的副词条池：1★101(2档) 2★201(3档) 3★301 4★401 5★501(4档)
    SUB_DEPOT = {5: 501, 4: 401, 3: 301, 2: 201, 1: 101}
    by_type = {}
    for x in affix_tbl:
        if x.get('depotId') != SUB_DEPOT[5]:
            continue
        by_type.setdefault(x['propType'], []).append(x)
    SUB_ORDER = ['FIGHT_PROP_HP', 'FIGHT_PROP_HP_PERCENT', 'FIGHT_PROP_ATTACK', 'FIGHT_PROP_ATTACK_PERCENT',
                 'FIGHT_PROP_DEFENSE', 'FIGHT_PROP_DEFENSE_PERCENT', 'FIGHT_PROP_ELEMENT_MASTERY',
                 'FIGHT_PROP_CHARGE_EFFICIENCY', 'FIGHT_PROP_CRITICAL', 'FIGHT_PROP_CRITICAL_HURT']
    # 按星级分池，池内按词条分组、组内档位从小到大：{星级: [{key,name,tiers:[[id,"值"]]}]}
    sub_props = {}
    for star, depot in SUB_DEPOT.items():
        groups = []
        groups_by_type = {}
        for x in affix_tbl:
            if x.get('depotId') == depot:
                groups_by_type.setdefault(x['propType'], []).append(x)
        for pt, arr in sorted(groups_by_type.items(), key=lambda kv: SUB_ORDER.index(kv[0]) if kv[0] in SUB_ORDER else 99):
            arr.sort(key=lambda a: a['propValue'])
            groups.append({
                'key': pt.replace('FIGHT_PROP_', ''),
                'name': PROP_ZH.get(pt, pt),
                'tiers': [[a['id'], fmt_val(pt, a['propValue'])] for a in arr],
            })
        sub_props[str(star)] = groups


    # 单件：按 (setId, 部位) 收集各星级 id
    # 同星级同部位往往有多个变体（部分是"预置词条"件，depot 为 96x），优先取标准池件
    DEPOT_BY_RANK = {5: 501, 4: 401, 3: 301, 2: 201, 1: 101}
    by_star = {}
    for x in items:
        m = ICON_RE.search(x.get('icon') or '')
        if not m:
            continue
        sid, suf = int(m.group(1)), m.group(2)
        part = SUFFIX_PART.get(suf)
        if not part:
            continue
        rk = x.get('rankLevel') or 0
        if not rk:
            continue
        d = by_star.setdefault((sid, part), {})
        cand = (0 if x.get('appendPropDepotId') == DEPOT_BY_RANK.get(rk) else 1, x['id'])
        if rk not in d or cand < d[rk]:
            d[rk] = cand
    best = {k: (max(v), v[max(v)][1]) for k, v in by_star.items()}

    rows, skipped, not_in_game = [], [], []
    for sid_s, v in sets.items():
        sid = int(sid_s)
        if sid not in set_ids:
            not_in_game.append((sid, v.get('name')))   # 下面走单条接口兜底
        ids = [best.get((sid, p)) for p in PARTS]
        if sid in EXTRA_SETS:
            base = EXTRA_SETS[sid][1]
            ids = [(5, base + EXTRA_OFFSET[p]) for p in PARTS]
        elif not all(ids):
            try:
                suit = fetch_suit(sid).get('suit') or {}
                got = {EQUIP_PART[k]: (rank_from_max_level(x.get('maxLevel')), x['id'])
                       for k, x in suit.items() if k in EQUIP_PART}
                ids = [got.get(p) for p in PARTS]
            except Exception as e:
                print('  单条兜底失败', sid, e)
        if not all(ids):
            skipped.append((sid, v.get('name')))
            continue
        star = max(r[0] for r in ids)
        # 每套各星级的五件 id：{星级: [花,羽,沙,杯,冠]}
        smap = {}
        if sid in EXTRA_SETS:
            base = EXTRA_SETS[sid][1]
            smap[5] = [base + EXTRA_OFFSET[p] for p in PARTS]
            smap[4] = [base + 5 + EXTRA_OFFSET[p] for p in PARTS]
        else:
            rks = sorted({rk for (ssid, _), d in by_star.items() if ssid == sid for rk in d}, reverse=True)
            for rk in rks:
                arr = [(by_star.get((sid, p), {}).get(rk) or (1, None))[1] for p in PARTS]
                if all(arr):
                    smap[rk] = arr
        affix = v.get('affixList') or {}
        # affixList 的 key 是 2100010/2100011 这类，按 key 排序固定为 2 件 / 4 件
        texts = [affix[k].replace('\\n', '\n') for k in sorted(affix)]
        # 每件的单件名 + 描述（套装效果卡片上方显示）
        if sid in EXTRA_SETS:
            try:
                suit = fetch_suit(sid).get('suit') or {}
                ptexts = [[(suit.get(k) or {}).get('name', ''), (suit.get(k) or {}).get('description', '')]
                          for k in ['EQUIP_BRACER', 'EQUIP_NECKLACE', 'EQUIP_SHOES', 'EQUIP_RING', 'EQUIP_DRESS']]
            except Exception:
                ptexts = [['', '']] * 5
        else:
            ptexts = [text_of(rec_by_id.get((best.get((sid, p)) or (0, 0))[1])) for p in PARTS]
        rows.append([sid, v.get('name', ''), star, v.get('icon', ''),
                     texts[0] if len(texts) > 0 else '',
                     texts[1] if len(texts) > 1 else '',
                     *[r[1] for r in ids],
                     {str(k): v for k, v in sorted(smap.items(), reverse=True)},
                     ptexts])

    rows.sort(key=lambda r: -r[0])   # 新套装在前
    data = {'parts': PARTS, 'mainProps': main_props, 'subProps': sub_props, 'rows': rows}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('套装', len(rows), 'bytes', os.path.getsize(OUT))
    if skipped:
        print('缺单件跳过：', skipped)
    if not_in_game:
        print('游戏数据暂未收录：', not_in_game)
    for s in (5, 4, 3):
        print('  ', s, '星', sum(1 for r in rows if r[2] == s))


if __name__ == '__main__':
    main()
