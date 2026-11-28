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
    "p01": ("doc.png", "doc"), "p02": ("don.png", "don"), "p03": ("kom.png", "kom"), "p04": ("kom-3.png", "kom"),
    "p05": ("kur-2.png", "kur"), "p06": ("maf-2.png", "maf"), "p08": ("maf-4.png", "maf"), "p09": ("maf.png", "maf"),
    "p10": ("man.png", "man"), "p11": ("man-2.png", "man"), "p12": ("mir-1.png", "mir"), "p13": ("mir-2.png", "mir"),
    "p14": ("mir-3.png", "mir"), "p15": ("mir-4.png", "mir"), "p16": ("pat.png", "pat"), "p17": ("pri.png", "pri"),
}
# 27.11: у кого на карточке лица не видно (p11 — маньяк в гриме) — лицо берём с настоящего фото
# 27.11 (вечер): по просьбе владельца — Матвей и Денис по новым фото; Диана и Сабрина — лицо со своей карточки (с одного шага выходили непохожими)
FACE = {"p11": ("p11-photo.png", "Матвей: густые тёмные почти чёрные волосы, зачёсаны вверх и назад, широкое лицо, густые брови, светлая кожа с лёгким загаром, молодой; "
                "на фото он без рубашки, мокрый после моря и щурится от солнца — на карточке, разумеется, одет, волосы уложены, оба глаза открыты"),
        "p12": ("p12-photo.png", "Денис: два снимка одного парня — пышные тёмно-каштановые кудрявые волосы до ушей, мягкие черты, светлая кожа, молодой; на карточке оба глаза открыты"),
        "p05": ("kur-2.png", "Диана: справа её настоящая карточка — длинные светлые волнистые волосы, пухлые губы, светлые глаза"),
        "p06": ("maf-2.png", "Сабрина: справа её настоящая карточка — длинные тёмные кудрявые волосы, смуглая кожа, тёмные глаза")}
# свою роль тоже перерисовать (старая карточка с непохожим лицом уходит из колоды, её место занимает v3)
OWN_REDO = {"p12"}
# 27.11: роль в образе с настоящего фото (владелец прислал): склейка «карточка человека + фото образа» — картинка 1
LOOK_IRINA = ("бордовое бархатное платье на тонких бретелях, на плечах белая пушистая меховая накидка-палантин, длинные красные бархатные перчатки выше локтя, "
              "жемчужное ожерелье, жемчужный браслет поверх перчатки, жемчужные серьги-гвоздики, волосы убраны в гладкую ретро-укладку с волной, ярко-красная помада — голливудский шик 50-х")
LOOK = {"p13": ("p13-look-2.png", {
    "maf": LOOK_IRINA + "; голова прямо, лицо ровное и симметричное, как на её карточке, спокойная лёгкая улыбка без перекоса, взгляд в камеру",
    "don": LOOK_IRINA + ", на пальце поверх перчатки массивный золотой перстень; холодный властный взгляд сверху вниз, подбородок чуть приподнят — она тут главная"})}
LOOK_PROMPT = """Картинка 1 — две части: СЛЕВА игровая карточка с реальным человеком (это её лицо), СПРАВА фото этой же девушки в вечернем образе. Картинка 2 — образец карточки роли «{name}».
Сделай НОВУЮ карточку строго в стиле картинки 2: та же белая рамка со скруглёнными углами, {bg} точно того же цвета и рисунка, та же нижняя плашка с надписью «{label}» тем же шрифтом и цветами, та же композиция (портрет по пояс, анфас, по центру), тот же фотореализм, свет и качество.
Человек — с картинки 1: то же лицо, черты, цвет волос, возраст, чтобы её сразу узнали. Образ — как на фото справа: {costume}.
Никакого другого текста, логотипов и людей. Цвет крупного названия роли на плашке — {ink}, как на картинке 2.
Фото справа в результат не включай. Вертикальный формат 2:3, вокруг карточки прозрачный фон."""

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
    "don": ("don.png", "Дон мафии", "DON ДОН МАФИИ, сбоку MAFIA", "красный фон с ромбами",
            "дорогой тёмный костюм-тройка, белая рубашка, чёрный галстук, платок в кармане — глава мафии, властный взгляд"),
    # 27.11: ещё три роли города — у каждого человека тоже
    "pat": ("pat.png", "Патрульный", "PTR ПАТРУЛЬНЫЙ, сбоку PATROL", "бирюзовый фон с ромбами",
            "тёмно-синяя полицейская форма патрульного с рацией на плече и металлическим жетоном на груди, собранный внимательный вид"),
    "pri": ("pri.png", "Священник", "PRS СВЯЩЕННИК, сбоку PRIEST", "серый фон с ромбами",
            "чёрная сутана священника с белым колоратком и простым крестом на цепочке, спокойный добрый взгляд"),
    "kur": ("kur-2.png", "Куртизанка", "CRT КУРТИЗАНКА, сбоку COURTESAN", "оранжевый фон с ромбами",
            ("раскрепощённый дерзкий образ соблазнителя, НЕ строгий пиджак как на картинке 2. "
             "Девушка: атласное или бархатное вечернее платье на тонких бретелях с открытыми плечами, боа из перьев или меховой палантин сползает с плеча, яркая помада, "
             "игривая поза — рука в волосах или пальцы у губ, голова чуть наклонена, хитрая улыбка или подмигивание. "
             "Парень: шёлковая рубашка расстёгнута почти до середины груди, пиджак небрежно накинут на одно плечо, на шее цепочка, "
             "самоуверенная ухмылка, приподнятая бровь, расслабленная поза. Стильно и смело, без белья и обнажёнки")),
}

PROMPT = """Картинка 1 — игровая карточка с реальным человеком. Картинка 2 — образец карточки роли «{name}».
Сделай НОВУЮ карточку строго в стиле картинки 2: та же белая рамка со скруглёнными углами, {bg} точно того же цвета и рисунка, та же нижняя плашка с надписью «{label}» тем же шрифтом и цветами, та же композиция (портрет по пояс, анфас, по центру), тот же фотореализм, свет и качество.
Но человек на карточке — с картинки 1: то же самое лицо, черты, причёска, цвет волос, телосложение, пол и возраст, чтобы его сразу узнали. Меняется только одежда под роль: {costume}.
Цвет крупного названия роли на плашке — {ink}, как на картинке 2; цвет надписи с картинки 1 НЕ переносить.
Никакого другого текста, логотипов и людей. Вертикальный формат 2:3, вокруг карточки прозрачный фон."""


SWAP = """На прикреплённой картинке две части: СЛЕВА — готовая игровая карточка, СПРАВА — настоящее фото человека ({who}).
Сделай одну карточку: возьми карточку слева и замени на ней лицо, причёску и голову на лицо человека с фото справа — его черты, форма лица, нос, брови, волосы, возраст, чтобы его сразу узнали. Выражение лица — уверенное, спокойное, оба глаза открыты.
Всё остальное оставь в точности как на карточке слева: рамка, фон с ромбами, плашка «{label}», одежда, поза, свет. Фото справа в результат не включай. Никакого нового текста. Вертикальный формат 2:3, вокруг карточки прозрачный фон."""


# цвет названия роли на плашке: без подсказки ChatGPT брал цвет со старой карточки человека (синий/красный священник)
INK = {"maf": "тёмно-красный", "don": "тёмно-красный", "doc": "синий", "man": "фиолетовый", "kom": "зелёный", "mir": "золотисто-оливковый",
       "pat": "бирюзово-зелёный", "pri": "тёмно-серый", "kur": "оранжевый"}


def _gen(out, prompt_file, refs, chat):
    if os.path.isfile(chat): os.remove(chat)                  # новый чат на каждую карточку
    return subprocess.run([sys.executable, "-X", "utf8", GEN, "--out", out, "--prompt-file", prompt_file,
                           *[x for f in refs for x in ("--ref", f)], "--chat-file", chat],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def _pair(card, photo, out):
    from PIL import Image
    a = Image.open(card).convert("RGBA"); b = Image.open(photo).convert("RGBA"); H = 1024
    a = a.resize((round(a.width * H / a.height), H)); b = b.resize((round(b.width * H / b.height), H), Image.LANCZOS)
    c = Image.new("RGB", (a.width + b.width + 40, H), "white"); c.paste(a, (0, 0), a); c.paste(b, (a.width + 40, 0), b); c.save(out)


def jobs():
    for pid, (card, own) in PEOPLE.items():
        for rid in ROLES:
            if rid != own or pid in OWN_REDO:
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
        ref1 = os.path.join(SRC, PEOPLE[pid][0])
        if pid in LOOK and rid in LOOK[pid][1]:
            costume = LOOK[pid][1][rid]
            text = LOOK_PROMPT.format(name=name, label=label, bg=bg, costume=costume, ink=INK[rid])
            from PIL import Image
            ph = Image.open(os.path.join(SRC, LOOK[pid][0])); ph = ph.crop((0, 0, ph.width, round(ph.height * .94)))  # снизу подпись со скриншота
            lp = os.path.join(work, key + "-look.png"); ph.save(lp)
            ref1 = os.path.join(work, key + "-lookpair.png"); _pair(os.path.join(SRC, PEOPLE[pid][0]), lp, ref1)
        else:
            text = PROMPT.format(name=name, label=label, bg=bg, costume=costume, ink=INK[rid])
        open(pf, "w", encoding="utf-8").write(text + f"\n(Служебный номер задания {key} — на карточке его не писать.)")
        t0 = time.time()
        # лицо скрыто гримом (FACE): шаг 1 — карточка в стиле колоды, шаг 2 — лицо с настоящего фото.
        # Карточка и фото идут ОДНОЙ склейкой: второе вложение ChatGPT теряет (маленькое фото не доезжало)
        base = os.path.join(work, key + "-base.png") if pid in FACE else out
        r = _gen(base, pf, [ref1, os.path.join(SRC, tpl)],os.path.join(work, key + ".chat.txt"))
        if pid in FACE and os.path.isfile(base):
            pair = os.path.join(work, key + "-pair.png"); _pair(base, os.path.join(SRC, FACE[pid][0]), pair)
            sf = os.path.join(work, key + "-swap.txt")
            open(sf, "w", encoding="utf-8").write(SWAP.format(who=FACE[pid][1], label=label) + f"\n(Служебный номер задания {key}-swap.)")
            r = _gen(out, sf, [pair], os.path.join(work, key + "-swap.chat.txt"))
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
        pid, rid = f[:-4].split("-")
        made.setdefault(rid, []).append(f"cards/v3/{f[:-4]}.webp")
        w = os.path.join(dst, f[:-4] + ".webp")                # уже собрана и не новее исходника — не пережимаем (method=6 медленный)
        if os.path.isfile(w) and os.path.getmtime(w) >= os.path.getmtime(os.path.join(OUT, f)): continue
        im = Image.open(os.path.join(OUT, f)).convert("RGBA")
        bb = im.split()[3].point(lambda a: 255 if a > 40 else 0).getbbox()
        if bb: im = im.crop(bb)
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        im.save(os.path.join(dst, f[:-4] + ".webp"), "WEBP", quality=84, method=6)
    # метка версии в адресе: картинки кешируются на сутки+, перерисованная карточка без неё показывалась старой
    import hashlib
    for rid, l in made.items():
        made[rid] = [f"{u}?v={hashlib.md5(open(os.path.join(ROOT, u), 'rb').read()).hexdigest()[:8]}" for u in l]
    json.dump(made, open(os.path.join(dst, "list.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in made.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build": build()
    else:
        only = a[a.index("--only") + 1] if "--only" in a else None
        lim = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
        gen(only, lim)
