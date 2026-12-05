"""Build catalogue.json from the Aqara LANLink data.json files (absent42, MIT).

Usage: build_catalogue.py <models dir> <output json> <source commit>"""
import json, sys, pathlib, collections
src = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); commit = sys.argv[3]
models = {}; by_res = collections.defaultdict(collections.Counter); keys=collections.Counter()
KEEP = ("name","trait_code","function_code","data_type","unit","min_value","max_value","step","enum_values","writable","readable","on_value","off_value","resource_code")
for f in sorted(src.glob("*/data.json")):
    d = json.loads(f.read_text())
    tr = {}
    for path, t in (d.get("traits") or {}).items():
        keys.update(t.keys())
        e = {k: t[k] for k in KEEP if k in t and t[k] not in (None, "", {})}
        e["kind"] = "trait"; tr[path] = e
        parts = path.split(".")
        if len(parts) == 3 and t.get("trait_code"):
            by_res[parts[1]+"."+parts[2]][(t["trait_code"], t.get("name",""))] += 1
    for rid, s in (d.get("settings") or {}).items():
        e = {k: s[k] for k in KEEP if k in s and s[k] not in (None, "", {})}
        e["kind"] = "setting"; e["writable"] = True; tr[rid] = e
    entry = {"display_name": d.get("display_name",""), "device_types": d.get("device_types",[]), "traits": tr}
    for m in d.get("models") or [d.get("model")]:
        if m: models[m] = entry
generic = {r: {"trait_code": c.most_common(1)[0][0][0], "name": c.most_common(1)[0][0][1]} for r, c in by_res.items()}
out.write_text(json.dumps({
    "_source": f"Generated from custom_components/aqara_lanlink/device/models/*/data.json, Aqara LANLink par Dan Gibson (absent42), MIT license, commit {commit}",
    "models": models, "generic_by_group_resource": generic}, ensure_ascii=False, separators=(",", ":")))
print(len(models), "models,", len(generic), "generic resources, keys seen:", keys.most_common(25))
