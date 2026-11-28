import re
NEW = 'open(sys.argv[sys.argv.index("--config") + 1] if "--config" in sys.argv else "config.yaml")'
for f in ["src/run_campaign.py", "src/diagnose.py"]:
    s = open(f).read()
    if "--config" in s:
        print(f, "already patched"); continue
    s = s.replace('open("config.yaml")', NEW, 1)
    s = "import sys\n" + s
    open(f, "w").write(s)
    print(f, "patched")
