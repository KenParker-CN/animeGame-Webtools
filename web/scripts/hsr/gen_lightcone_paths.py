#!/usr/bin/env python3
"""崩铁光锥命途表 -> src/games/hsr/data/lightcone_paths.json
数据：nanoka static.nanoka.cc/hsr/<version>/lightcone.json 的 baseType
说明：nanoka 的 baseType 是游戏内部职业枚举（Warrior/Rogue/...），
      按本仓库 chars.json 的 paths 顺序转成命途索引，供光锥筛选使用。
用法：python3 scripts/hsr/gen_lightcone_paths.py
"""
import json, os, re, urllib.request

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
DATA = os.path.join(ROOT, 'src', 'games', 'hsr', 'data')
OUT = os.path.join(DATA, 'lightcone_paths.json')

# 内部枚举 -> 官方中文命途名（与 chars.json 的 paths 一致）
PATH_ZH = {
    'Warrior': '毁灭',
    'Rogue': '巡猎',
    'Mage': '智识',
    'Shaman': '同谐',
    'Warlock': '虚无',
    'Knight': '存护',
    'Priest': '丰饶',
    'Memory': '记忆',
    'Elation': '欢愉',
    'Finality': '终末',
}


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=40).read()


def detect_version():
    html = fetch('https://hsr.nanoka.cc/').decode('utf-8', 'ignore')
    m = re.search(r'static\.nanoka\.cc/hsr/([0-9.]+)/', html)
    if not m:
        raise SystemExit('未探测到 nanoka 崩铁数据版本')
    return m.group(1)


def main():
    ver = detect_version()
    lc = json.loads(fetch('https://static.nanoka.cc/hsr/%s/lightcone.json' % ver))
    paths = json.load(open(os.path.join(DATA, 'chars.json'), encoding='utf-8'))['paths']
    idx = {name: i for i, name in enumerate(paths)}

    out, unknown = {}, set()
    for cid, v in lc.items():
        zh = PATH_ZH.get(v.get('baseType'))
        if zh is None or zh not in idx:
            unknown.add(v.get('baseType'))
            continue
        out[cid] = idx[zh]

    if unknown:
        print('未映射的 baseType（已跳过）:', sorted(unknown))
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print('版本 %s，写入 %d 条命途 -> %s' % (ver, len(out), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()
