import yaml, copy, os

src = "config_main.yaml" if os.path.exists("config_main.yaml") else "config.yaml"
base = yaml.safe_load(open(src))
print("base:", src)

# 결과 폴더를 지정하는 키 찾기 (값이 results/... 인 키)
out_key = next((k for k, v in base.items()
                if isinstance(v, str) and v.startswith("results")), None)
print("out key:", out_key)

def make(name, out_dir, features=None, gap=None):
    c = copy.deepcopy(base)
    c.pop("features", None)
    if features:
        c["features"] = features
    if gap:
        c["constraints"]["band_gap"] = {"min": gap[0], "max": gap[1]}
    if out_key:
        c[out_key] = out_dir
    yaml.safe_dump(c, open(f"configs/{name}.yaml", "w"), sort_keys=False)
    print("wrote configs/%s.yaml" % name)

make("stage1",  "results/stage1_50")
make("stage2",  "results/stage2",
     features=["B_X", "X_X", "A_radius", "B_radius", "X_radius", "tolerance"])
make("control", "results/control_no_gap", gap=[-1.0, 100.0])
