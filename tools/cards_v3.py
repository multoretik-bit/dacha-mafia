# 27.11: каждый человек с карт — в каждой роли (мафия, доктор, маньяк, комиссар, мирный) через ChatGPT.
#   python cards_v3.py gen [--only p01-maf] [--limit N]   → «исходники карт/v3/<человек>-<роль>.png»
#   python cards_v3.py build                              → cards/v3/<человек>-<роль>.webp + cards/v3/list.json
# Картинка 1 — карточка человека, картинка 2 — образец карточки роли. Генерация — Дачники/tools/gen_img.py (своя вкладка, RETIKO не мешает).
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "исходники карт", "v2")
OUT = os.path.join(ROOT, "исходники карт", "v3")
GEN = r"C:\Users\ТИВИЩКА\Documents\RETIKO Студии\Прочее (не RETIKO)\Дачники\tools\gen_img.py"

# человек → его карточка (исходник v2) и роль, в которой он уже есть
PEOPLE = {
    "p01": ("doc.png", "doc"), "p02": ("don.png", None), "p03": ("kom.png", "kom"), "p04": ("kom-3.png", "kom"),
    "p05": ("kur-2.png", None), "p06": ("maf-2.png", "maf"), "p08": ("maf-4.png", "maf"), "p09": ("maf.png", "maf"),
    "p10": ("man.png", "man"), "p11": ("man-2.png", "man"), "p12": ("mir-1.png", "mir"), "p13": ("mir-2.png", "mir"),
    "p14": ("mir-3.png", "mir"), "p15": ("mir-4.png", "mir"), "p16": ("pat.png", None), "p17": ("pri.png", None),
}
ROLES = {
    "maf": ("maf.png", "Мафия", "MAF МАФИЯ, сбоку MAFIA", "красный фон с ромбами",
            "строгий чёрный пиджак, тёмная рубашка или водолазка — образ мафиози, уверенный холодный взгляд"),
    "doc": ("doc.png", "Доктор", "DOC ДОКТОР, сбоку DOCTOR", "синий фон с ромбами",
            "белый медицинский халат поверх тёмно-синей медицинской формы, стетоскоп на шее"),
    "man": ("man.png", "Маньяк", "MAN МАНЬЯК, сбоку MANIAC", "фиолетовый фон с ромбами",
            "тёмно-бордовый пиджак, чёрная рубашка, мрачный пугающий взгляд исподлобья (без грима клоуна)"),
    "kom": ("kom.png", "Комиссар", "COM КОМИССАР, сбоку POLICE", "зелёный фон с ромбами",
            "чёрный пиджак, рубашка, на груди металлический значок-звезда, серьёзный проницательный взгляд"),
    "mir": ("mir-1.png", "Мирный житель", "CIV МИРНЫЙ ЖИТЕЛЬ, сбоку CIVILIAN", "жёлтый фон с ромбами",
            "обычная повседневная одежда в его собственном стиле, расслабленный дружелюбный вид"),
}

PROMPT = """Картинка 1 — игровая карточка с реальным человеком. Картинка 2 — образец карточки роли «{name}».
Сделай НОВУЮ карточку строго в стиле картинки 2: та же белая рамка со скруглёнными углами, {bg} точно того же цвета и рисунка, та же нижняя плашка с надписью «{label}» тем же шрифтом и цветами, та же композиция (портрет по пояс, анфас, по центру), тот же фотореализм, свет и качество.
Но человек на карточке — с картинки 1: то же самое лицо, черты, причёска, цвет волос, телосложение, пол и возраст, чтобы его сразу узнали. Меняется только одежда под роль: {costume}.
Никакого другого текста, логотипов и людей. Вертикальный формат 2:3, вокруг карточки прозрачный фон."""


def jobs():
    for pid, (card, own) in PEOPLE.items():
        for rid in ROLES:
            if rid != own:
                yield pid, rid


def gen(only=None, limit=0):
    os.makedirs(OUT, exist_ok=True)
    work = os.path.join(OUT, "_work"); os.makedirs(work, exist_ok=True)
    done = 0
    for pid, rid in jobs():
        key = f"{pid}-{rid}"
        if only and key not in only.split(","):
            continue
        out = os.path.join(OUT, key + ".png")
        if os.path.isfile(out):
            continue
        tpl, name, label, bg, costume = ROLES[rid]
        pf = os.path.join(work, key + ".txt")
        # номер карточки в запросе: у ChatGPT Classic имя файла — по хэшу запроса, без него карточки одной роли затирали друг друга
        open(pf, "w", encoding="utf-8").write(PROMPT.format(name=name, label=label, bg=bg, costume=costume)
                                              + f"\n(Служебный номер задания {key} — на карточке его не писать.)")
        chat = os.path.join(work, key + ".chat.txt")          # новый чат на каждую карточку
        if os.path.isfile(chat): os.remove(chat)
        t0 = time.time()
        r = subprocess.run([sys.executable, "-X", "utf8", GEN, "--out", out, "--prompt-file", pf,
                            "--ref", os.path.join(SRC, PEOPLE[pid][0]), "--ref", os.path.join(SRC, tpl), "--chat-file", chat],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = os.path.isfile(out)
        print(f"{key}: {'ok' if ok else 'FAIL'} {time.time() - t0:.0f}s {'' if ok else (r.stderr or r.stdout)[-400:]}", flush=True)
        if not ok:
            if "limit" in (r.stderr + r.stdout).lower():
                print("лимит ChatGPT — стоп", flush=True); return
            time.sleep(60)
            continue
        done += 1
        if limit and done >= limit:
            return
        time.sleep(20)


def build():
    from PIL import Image
    dst = os.path.join(ROOT, "cards", "v3"); os.makedirs(dst, exist_ok=True)
    made = {}
    for f in sorted(os.listdir(OUT)):
        if not f.endswith(".png"): continue
        im = Image.open(os.path.join(OUT, f)).convert("RGBA")
        bb = im.split()[3].point(lambda a: 255 if a > 40 else 0).getbbox()
        if bb: im = im.crop(bb)
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        im.save(os.path.join(dst, f[:-4] + ".webp"), "WEBP", quality=84, method=6)
        pid, rid = f[:-4].split("-")
        made.setdefault(rid, []).append(f"cards/v3/{f[:-4]}.webp")
    json.dump(made, open(os.path.join(dst, "list.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in made.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build": build()
    else:
        only = a[a.index("--only") + 1] if "--only" in a else None
        lim = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
        gen(only, lim)
