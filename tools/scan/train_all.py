# Сканер бумажных карт: переобучить под новую печатную колоду.  python -X utf8 tools/scan/train_all.py   (~4 минуты)
# Берёт «DACHA печать/колода.json» и «карты по одной (PNG)», пишет scan/head.bin, cards.json, картинки. После — поднять V в scan/scan.js и PC_V в index.html.
# Классов 32: рубашка + до 30 карт + «не карта»; больше карт — поднять K в scan.js и числа 31/32 в feat.py, train.py.
import os, subprocess, sys, shutil, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs("bg", exist_ok=True)
for i in range(1, 161):                                   # случайные фоны для искусственных снимков
    p = f"bg/d{i}.jpg"
    if not os.path.exists(p):
        r = urllib.request.Request(f"https://picsum.photos/seed/d{i}/420/630", headers={"User-Agent": "Mozilla/5.0"}); open(p, "wb").write(urllib.request.urlopen(r, timeout=60).read())
env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "PYTHONUTF8": "1"}
P = [subprocess.Popen([sys.executable, "feat.py", str(k)], env=env) for k in (-1, 0, 1, 2, 3)]
assert not any([p.wait() for p in P])
for s in ("train.py", "export.py"): subprocess.run([sys.executable, s], env=env, check=True)
shutil.copy("net.onnx", "../../scan/net.onnx")
