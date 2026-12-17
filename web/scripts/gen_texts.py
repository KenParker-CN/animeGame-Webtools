"""从 Dimbreath/turnbasedgamedata 生成物品描述与遗器套装效果数据。
TextMap 的 key = xxh64(内部字符串 key)，RelicSetSkillConfig.SkillDesc 就是这种字符串 key。
"""
import json, os, re, urllib.parse, urllib.request
from xxhash import xxh64

CACHE = os.environ.get("TMD_CACHE", "/tmp")

BASE = "https://gitlab.com/api/v4/projects/Dimbreath%2Fturnbasedgamedata/repository/files"
def fetch(path):
    """优先读本地缓存（离线可重复跑），缓存缺失时才拉 GitLab。"""
    local = os.path.join(CACHE, os.path.basename(path))
    if os.path.exists(local):
        return json.load(open(local, encoding="utf-8"))
    url = f"{BASE}/{urllib.parse.quote(path, safe='')}/raw?ref=main"
    data = json.load(urllib.request.urlopen(url, timeout=120))
    json.dump(data, open(local, "w", encoding="utf-8"), ensure_ascii=False)
    return data

tm = fetch("TextMap/TextMapCHS.json")
H = {}

def by_key(s):
    return tm.get(str(xxh64(s.encode()).intdigest()))

def by_hash(h):
    return tm.get(str(h))

TAG = re.compile(r"<[^>]+>")
def clean(t):
    if not t: return ""
    t = TAG.sub("", t)
    t = t.replace("\\n", " ").replace("\n", " ").replace("\r", " ")
    return re.sub(r"\s+", " ", t).strip()

def fmt_params(text, params):
    def rep(m):
        n = int(m.group(1))
        kind = m.group(2)          # i / f1 / f2 / p
        pct = m.group(3) == "%"
        v = params[n - 1] if n - 1 < len(params) else None
        if v is None: return m.group(0)
        if kind.startswith("f"):
            d = int(kind[1]) if len(kind) > 1 and kind[1].isdigit() else 1
            return f"{v:.{d}f}"
        if pct: return str(round(v * 100)) + "%"
        return str(round(v))
    return re.sub(r"#(\d+)\[(i|f\d*|p)\](\s*%)?", rep, text)

# ---------- 遗器套装效果 ----------
sets = fetch("ExcelOutput/RelicSetConfig.json")
skills = fetch("ExcelOutput/RelicSetSkillConfig.json")
names = {s["SetID"]: clean(by_hash(s["SetName"]["Hash"])) for s in sets}
bonus = {}
for r in skills:
    raw = by_key(r["SkillDesc"])
    if not raw: continue
    params = [p.get("Value") for p in r.get("AbilityParamList", []) if "Value" in p]
    if not params:
        params = [p.get("MNDFOPKBHKP", {}).get("Value") for p in r.get("PropertyList", []) if isinstance(p.get("MNDFOPKBHKP"), dict)]
    txt = clean(fmt_params(raw, params))
    bonus.setdefault(r["SetID"], []).append([r["RequireNum"], txt])
out = {}
for sid, items in bonus.items():
    out[str(sid)] = {"n": names.get(sid, ""), "b": sorted(items)}
json.dump(out, open("src/data/relicsets.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("relicsets", len(out), "size", len(open("src/data/relicsets.json", encoding="utf-8").read()))

# ---------- 物品描述 ----------
desc = {}
for f in ["ItemConfig.json", "ItemConfigBook.json", "ItemConfigEquipment.json", "ItemConfigAvatarRank.json", "ItemConfigAvatarRankLD.json"]:
    for it in fetch(f"ExcelOutput/{f}"):
        d = it.get("ItemDesc")
        if not d: continue
        t = clean(by_hash(d["Hash"]))
        if t: desc[str(it["ID"])] = t
json.dump(desc, open("src/data/itemdesc.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("itemdesc", len(desc), "size", len(open("src/data/itemdesc.json", encoding="utf-8").read()))


# ---------- 角色相关物品（星魂 / 奇缘星魂） ----------
out = {}
for f in ["ItemConfigAvatarRank.json", "ItemConfigAvatarRankLD.json"]:
    for it in fetch(f"ExcelOutput/{f}"):
        out.setdefault(str(it["ID"] - 10000), {})["r"] = it["ID"]
for it in fetch("ExcelOutput/ItemConfig.json"):
    if it.get("ItemSubType") == "AvatarExRankMaterial":
        out.setdefault(str(it["ID"] - 130000), {})["x"] = it["ID"]
json.dump(out, open("src/data/charrx.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("charrx", len(out), sum(1 for v in out.values() if "x" in v), "with exrank")


# ---------- 遗器故事（按 套装ID_部位 存，一件套装的同部位字号共用一段故事） ----------
rdi = fetch("ExcelOutput/RelicDataInfo.json")
out = {}
for x in rdi:
    name = by_key(x.get("RelicName") or "") or ""
    bg = clean(by_key(x.get("ItemBGDesc") or "") or "")
    title = clean(by_key(x.get("BGStoryTitle") or "") or "")
    story = by_key(x.get("BGStoryContent") or "") or ""
    story = re.sub(r"<[^>]+>", "", story).replace("\\n", "\n").strip()
    if not (name or story): continue
    out[f"{x['SetID']}_{x['Type']}"] = [clean(name), bg, title, story]
json.dump(out, open("src/data/relicstory.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("relicstory", len(out), "size", len(open("src/data/relicstory.json", encoding="utf-8").read()))
