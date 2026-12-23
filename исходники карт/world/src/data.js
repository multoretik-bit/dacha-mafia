// Вещи, рецепты, стройка, транспорт, зомби, задания. Жемчуг — игровая валюта для дома и лавок, Dacha Coins — общие с приложением
export const RES = {
  wood: ["Дерево", "Падает с деревьев и пальм"], leaf: ["Пальмовый лист", "Падает с пальм"], bamboo: ["Бамбук", "Растёт рощами у дорог"], stone: ["Камень", "Бей по валунам"], shell: ["Ракушка", "Лежат на пляжах"],
  cloth: ["Тряпка", "Падает с зомби"], scrap: ["Железка", "Кучи хлама и зомби в городах"], slime: ["Зелёнка", "Капает с зомби"], badge: ["Значок босса", "Только с боссов"],
  plank: ["Доска", "Собирается из дерева"], rope: ["Верёвка", "Плетётся из листьев"], gear: ["Шестерёнка", "Собирается из железок"], seed: ["Семена", "В траве, гнёздах и у Тётушки Нок"], rod: ["Удочка", "Рыбачь у любой воды"], wheel: ["Колесо", "Нужно для любого транспорта"], engine: ["Мотор", "Сердце байка, машины и пулемёта"],
};
// еда: [название, подпись, здоровье, сытость]; напитки тоже насыщают
export const FOOD = { water: ["Вода", "Освежает в жару", 0, 18], coconut: ["Кокос", "И попить, и поесть", 10, 26], mango: ["Манго", "Сладкий перекус", 12, 22], egg: ["Яйцо", "Берут у куриц", 8, 14], fish: ["Сырая рыба", "Лучше пожарить на костре", 2, 8], toastie: ["Тост из 7-Дачи", "Горячий, с сыром", 14, 38], icetea: ["Тайский чай", "Сладкий, со льдом", 8, 28], kebab: ["Шашлычок Алишки", "С огня, по рецепту Али", 60, 55], meatcan: ["Тушёнка", "Из старых запасов", 20, 42], fish2: ["Жареная рыба", "Сытный ужин с моря", 45, 50], padthai: ["Пад тай", "Еда на полдня", 90, 70], shash: ["Шашлык", "Главное блюдо Дачи", 160, 90], tom: ["Том ям", "Полное здоровье", 9999, 90] };
// dmg урон, cd пауза между ударами, r дальность; shot — кидает
export const WEAP = {
  fist: { n: "Кулаки", d: "Всегда с собой", dmg: 6, cd: 0.42, r: 2.1 },
  slap: { n: "Сланец", d: "Быстрый и обидный", dmg: 9, cd: 0.34, r: 2.3, coin: 20 },
  broom: { n: "Веник", d: "Бьёт широко, задевает толпу", dmg: 11, cd: 0.5, r: 2.8, wide: 1, coin: 30 },
  shovel: { n: "Дачная лопата", d: "Классика любой дачи", dmg: 17, cd: 0.56, r: 2.7, coin: 50 },
  rock: { n: "Камень", d: "Подбери под ногами и кинь. Сбивает дачников с ног", dmg: 10, cd: 0.5, shot: 16, ammo: "stone", g: "stone", s: 0.55, stun: 1 },
  pan: { n: "Сковородка", d: "Звонкая, отбрасывает", dmg: 14, cd: 0.5, r: 2.5, push: 1.7, coin: 50 },
  volley: { n: "Волейбольный мяч", d: "Подача издалека", dmg: 14, cd: 0.62, shot: 15, g: "volley", coin: 80 },
  sling: { n: "Рогатка", d: "Стреляет камнями далеко и быстро", dmg: 17, cd: 0.36, shot: 21, sp: 26, ammo: "stone", g: "stone", s: 0.42, stun: 1, coin: 70 },
  blast: { n: "Водяной бластер", d: "Поливает очередью", dmg: 8, cd: 0.16, shot: 14, sp: 24, g: "drop", s: 0.5, coin: 400 },
  swordf: { n: "Рыба-меч", d: "Свежая, острая, немного удивлена", dmg: 26, cd: 0.4, r: 3.2, coin: 250 },
  club: { n: "Дубинка", d: "Первое, что собирает дачник", dmg: 10, cd: 0.5, r: 2.4, coin: 15 },
  rake: { n: "Грабли", d: "Собирают зомби в кучу. Иногда по лбу", dmg: 15, cd: 0.54, r: 2.9, wide: 1, coin: 60 },
  gloves: { n: "Перчатки муай-тай", d: "Самые частые удары", dmg: 11, cd: 0.22, r: 2.2, coin: 80 },
  brolly: { n: "Пляжный зонт", d: "Отпихивает всех, кто лезет в тень", dmg: 17, cd: 0.55, r: 3, wide: 1, push: 1.8, coin: 90 },
  bat: { n: "Бита с гвоздями", d: "Далеко отбрасывает", dmg: 25, cd: 0.52, r: 2.7, push: 1.9, coin: 110 },
  mic: { n: "Микрофонная стойка", d: "Ведущий вечера не любит, когда перебивают", dmg: 30, cd: 0.56, r: 3.1, wide: 1, coin: 180 },
  hammer: { n: "Кувалда", d: "Медленная и тяжёлая. Валуны крошит вчетверо быстрее", dmg: 54, cd: 0.95, r: 2.8, push: 2.2, rock: 4, coin: 260 },
  fan: { n: "Вентилятор", d: "Сдувает толпу, а в жару ещё и освежает", dmg: 24, cd: 0.5, r: 3.2, wide: 1, push: 3.4, coin: 300 },
  trident: { n: "Трезубец", d: "Достаёт дальше всех", dmg: 48, cd: 0.56, r: 4.2, coin: 400 },
  katana: { n: "Катана", d: "Быстрая и острая", dmg: 46, cd: 0.34, r: 3.1, coin: 500 },
  saw: { n: "Бензопила", d: "Пилит без остановки. Дерево падает сразу", dmg: 17, cd: 0.14, r: 2.6, tree: 5, coin: 600 },
  neon: { n: "Неоновая лампа", d: "С вывески на Бангле. Светится и бьёт", dmg: 58, cd: 0.38, r: 3.1, wide: 1, coin: 800 },
  anchor: { n: "Якорь", d: "Самый тяжёлый удар на острове", dmg: 92, cd: 1.05, r: 3.3, wide: 1, push: 2.8, coin: 900 },
  disc: { n: "Фрисби", d: "Лёгкий бросок для начала", dmg: 12, cd: 0.46, shot: 16, sp: 22, g: "disc", s: 0.8, coin: 60 },
  pine: { n: "Ананасовая граната", d: "Коктейль со взрывом", dmg: 26, cd: 0.85, shot: 14, boom: 2.8, g: "pine", s: 0.7, coin: 120 },
  chili: { n: "Соус чили", d: "Плюётся перцем. Очень остро", dmg: 16, cd: 0.28, shot: 13, sp: 22, g: "chilib", s: 0.6, coin: 150 },
  snow: { n: "Снежкомёт", d: "Единственный снег на Пхукете", dmg: 20, cd: 0.3, shot: 18, sp: 25, g: "snowb", s: 0.62, stun: 1, coin: 250 },
  ext: { n: "Огнетушитель", d: "Облако пены в упор", dmg: 12, cd: 0.15, shot: 8, sp: 17, g: "puff", s: 0.75, coin: 280 },
  bow: { n: "Арбалет", d: "Редко, зато метко и далеко", dmg: 56, cd: 0.95, shot: 28, sp: 36, g: "arrow", s: 0.8, coin: 380 },
  rocket: { n: "Салютомёт", d: "Праздничная ракета. Накрывает площадь", dmg: 52, cd: 0.95, shot: 24, sp: 24, boom: 4.4, g: "rockb", s: 0.8, coin: 900 },
  mini: { n: "Кокосовый пулемёт", d: "Град из кокосов", dmg: 21, cd: 0.12, shot: 18, sp: 28, g: "coconut", s: 0.42, coin: 1500 },
  axe: { n: "Топор", d: "Дерево добывает втрое быстрее", dmg: 21, cd: 0.6, r: 2.5, tree: 3, coin: 90 },
  pick: { n: "Кирка", d: "Камень и хлам втрое быстрее", dmg: 21, cd: 0.62, r: 2.5, rock: 3, coin: 90 },
  oar: { n: "Весло", d: "Далеко достаёт", dmg: 28, cd: 0.6, r: 3.4, wide: 1, coin: 130 },
  spear: { n: "Бамбуковое копьё", d: "Самый длинный удар", dmg: 34, cd: 0.52, r: 3.9, coin: 200 },
  coco: { n: "Кокосомёт", d: "Кидает кокосы, попадает по площади", dmg: 38, cd: 0.7, shot: 17, boom: 2.6, g: "coconut", coin: 350 },
  durian: { n: "Дуриан", d: "Взрывается колючками и запахом", dmg: 30, cd: 0.9, shot: 14, boom: 3.2, g: "durian", s: 0.8, coin: 160 },
  guitar: { n: "Электрогитара", d: "Один аккорд сносит всю толпу", dmg: 46, cd: 0.7, r: 3.2, wide: 1, push: 2.4, coin: 700 },
  melon: { n: "Арбузная базука", d: "Арбуз прилетает и взрывается", dmg: 58, cd: 1, shot: 20, sp: 22, boom: 4, g: "wmelon", s: 0.8, coin: 1200 },
  board: { n: "Доска для сёрфа", d: "Тяжёлая, отбрасывает далеко", dmg: 62, cd: 0.85, r: 3.3, wide: 1, push: 2, coin: 700 },
  gold: { n: "Золотой сланец", d: "Легенда Пхукета", dmg: 78, cd: 0.32, r: 2.7, coin: 2000 },
};
// для дома: [название, уют, откуда]
export const DECO = {
  chair: ["Шезлонг", 4], table: ["Дачный стол", 5], lamp: ["Фонарик", 4], hammock: ["Гамак", 8], pot: ["Пальма в горшке", 4], bbq: ["Мангал", 9], sofa: ["Диван", 10], flag: ["Флаг Дачи", 7], net: ["Волейбольная сетка", 12], tree: ["Новогодняя ёлка", 20], pool: ["Бассейн", 30], mafia: ["Стол для мафии", 26], fence: ["Заборчик", 2], dj: ["Диджейский пульт", 26],
  // находки: валяются по острову
  cone: ["Дорожный конус", 5, 1], trolley: ["Тележка из магазина", 6, 1], tire: ["Колесо от тук-тука", 5, 1], duck: ["Надувной фламинго", 9, 2], gnome: ["Садовый гном", 9, 2], tv: ["Телевизор без сигнала", 8, 2], sign: ["Знак «Осторожно, слоны»", 10, 2], vinyl: ["Пластинка DACHA FM", 11, 2], globe: ["Глобус Дачи", 18, 3], ticket: ["Гигантский талон HKT", 18, 3], cardb: ["Карта «Мирный житель»", 16, 3],
  // трофеи боссов
  t_crab: ["Клешня Риелтора", 25, 9], t_don: ["Шляпа Дона", 32, 9], t_dj: ["Наушники Диджея", 38, 9], t_king: ["Кокосовая корона", 48, 9],
};
export const FINDS = Object.keys(DECO).filter((k) => DECO[k][2] && DECO[k][2] < 9);
export const RECIPES = [
  { id: "plank", lv: 1, need: { wood: 2 } }, { id: "rope", lv: 1, need: { leaf: 3 } }, { id: "gear", lv: 3, need: { scrap: 4 } }, { id: "rod", lv: 1, need: { bamboo: 3, rope: 1 } },
  { id: "wheel", lv: 1, need: { scrap: 2, rope: 1 } }, { id: "engine", lv: 1, need: { scrap: 6, gear: 1 } },
  { id: "club", lv: 1, need: { wood: 3, stone: 2 } }, { id: "disc", lv: 2, need: { shell: 3, slime: 2 } }, { id: "rake", lv: 2, need: { wood: 5, scrap: 3 } }, { id: "gloves", lv: 3, need: { cloth: 8, rope: 2 } }, { id: "brolly", lv: 3, need: { bamboo: 5, cloth: 6 } }, { id: "bat", lv: 4, need: { wood: 8, scrap: 5 } }, { id: "pine", lv: 4, need: { mango: 4, slime: 4, scrap: 3 } }, { id: "chili", lv: 5, need: { mango: 3, seed: 3, slime: 5 } }, { id: "swordf", lv: 5, need: { fish: 5, shell: 6, rope: 2 } }, { id: "snow", lv: 5, need: { water: 6, scrap: 8, bamboo: 4 } }, { id: "mic", lv: 6, need: { scrap: 10, stone: 6 } }, { id: "ext", lv: 6, need: { scrap: 8, slime: 10 } },
  { id: "bow", lv: 7, need: { bamboo: 10, rope: 5, scrap: 6 } }, { id: "hammer", lv: 8, need: { wood: 8, stone: 24 } }, { id: "fan", lv: 8, need: { engine: 1, scrap: 8, cloth: 4 } }, { id: "blast", lv: 8, need: { water: 10, scrap: 12, gear: 2 } }, { id: "trident", lv: 10, need: { bamboo: 12, scrap: 16, shell: 10 } }, { id: "saw", lv: 10, need: { engine: 2, scrap: 14, gear: 3 } }, { id: "katana", lv: 11, need: { scrap: 24, stone: 16, cloth: 6 } }, { id: "guitar", lv: 11, need: { plank: 12, scrap: 14, rope: 6 } }, { id: "rocket", lv: 12, need: { bamboo: 16, scrap: 16, cloth: 8, badge: 1 } }, { id: "neon", lv: 13, need: { scrap: 22, slime: 24, badge: 1 } }, { id: "anchor", lv: 14, need: { scrap: 40, rope: 8, stone: 30 } }, { id: "mini", lv: 15, need: { engine: 2, gear: 6, coconut: 20, badge: 2 } }, { id: "melon", lv: 15, need: { mango: 12, scrap: 24, gear: 4, badge: 2 } },
  { id: "slap", lv: 1, need: { cloth: 2, leaf: 2 } }, { id: "broom", lv: 1, need: { bamboo: 3, leaf: 4 } }, { id: "shovel", lv: 2, need: { wood: 6, stone: 4 } }, { id: "pan", lv: 2, need: { scrap: 4, wood: 2 } }, { id: "sling", lv: 3, need: { wood: 4, rope: 2, cloth: 2 } }, { id: "durian", lv: 6, need: { coconut: 6, scrap: 6, slime: 6 } }, { id: "axe", lv: 3, need: { wood: 6, stone: 6, cloth: 2 } }, { id: "pick", lv: 3, need: { bamboo: 4, stone: 8, scrap: 2 } }, { id: "volley", lv: 4, need: { cloth: 8, slime: 4 } },
  { id: "oar", lv: 5, need: { wood: 14, shell: 6 } }, { id: "spear", lv: 7, need: { bamboo: 14, scrap: 6, cloth: 4 } }, { id: "coco", lv: 9, need: { scrap: 16, coconut: 8, badge: 1 } }, { id: "board", lv: 12, need: { wood: 30, cloth: 12, slime: 12, badge: 2 } }, { id: "gold", lv: 16, need: { scrap: 40, shell: 30, badge: 6 } },
  { id: "toastie", lv: 1, need: { egg: 1, seed: 1 } }, { id: "icetea", lv: 1, need: { water: 1, leaf: 2 } }, { id: "kebab", lv: 3, need: { meatcan: 1, bamboo: 1 } }, { id: "fish2", lv: 1, need: { fish: 1 } }, { id: "padthai", lv: 1, need: { egg: 1, mango: 1, fish: 1 } }, { id: "shash", lv: 5, need: { meatcan: 2, bamboo: 2, mango: 1 } }, { id: "tom", lv: 9, need: { fish: 2, coconut: 2, shell: 2 } },
  { id: "chair", lv: 1, need: { wood: 4, cloth: 2 } }, { id: "table", lv: 1, need: { wood: 6 } }, { id: "fence", lv: 1, need: { bamboo: 3 } }, { id: "lamp", lv: 2, need: { bamboo: 2, slime: 2 } }, { id: "pot", lv: 2, need: { leaf: 4, stone: 3 } }, { id: "hammock", lv: 3, need: { cloth: 6, bamboo: 4 } }, { id: "flag", lv: 3, need: { cloth: 6, wood: 3 } }, { id: "bbq", lv: 4, need: { stone: 10, scrap: 4 } }, { id: "tree", lv: 4, need: { leaf: 20, shell: 8, slime: 4 } }, { id: "sofa", lv: 6, need: { wood: 10, cloth: 12 } }, { id: "net", lv: 6, need: { bamboo: 8, cloth: 10 } }, { id: "mafia", lv: 9, need: { wood: 24, cloth: 10, badge: 1 } }, { id: "dj", lv: 12, need: { scrap: 24, slime: 14, badge: 1 } }, { id: "pool", lv: 10, need: { stone: 40, scrap: 10, shell: 12 } },
  { id: "cone", lv: 1, need: { slime: 3, cloth: 1 } }, { id: "trolley", lv: 2, need: { scrap: 6, wheel: 1 } }, { id: "tire", lv: 1, need: { wheel: 1 } }, { id: "duck", lv: 3, need: { cloth: 5, slime: 6 } }, { id: "gnome", lv: 3, need: { stone: 10, cloth: 3 } }, { id: "tv", lv: 4, need: { scrap: 10, plank: 3 } }, { id: "sign", lv: 3, need: { plank: 4, scrap: 3 } }, { id: "vinyl", lv: 4, need: { slime: 8, scrap: 4 } }, { id: "globe", lv: 8, need: { stone: 14, shell: 12, gear: 2 } }, { id: "ticket", lv: 8, need: { leaf: 20, cloth: 10, plank: 4 } }, { id: "cardb", lv: 7, need: { leaf: 16, cloth: 8 } },
  // транспорт: собирается из колёс, мотора и того, что валяется
  { id: "v_bike", lv: 1, need: { wheel: 2, scrap: 4 } }, { id: "v_trol", lv: 2, need: { wheel: 2, scrap: 12, bamboo: 4 } }, { id: "v_monkey", lv: 2, need: { wheel: 2, engine: 1, scrap: 4 } }, { id: "v_cub", lv: 2, need: { wheel: 2, engine: 1, plank: 4 } }, { id: "v_click", lv: 3, need: { wheel: 2, engine: 1, scrap: 8 } }, { id: "v_scooter", lv: 3, need: { wheel: 2, engine: 1, scrap: 8, cloth: 3 } }, { id: "v_grab", lv: 3, need: { wheel: 2, engine: 1, scrap: 8, leaf: 12 } }, { id: "v_osa", lv: 4, need: { wheel: 3, engine: 1, scrap: 10, cloth: 6 } }, { id: "v_saleng", lv: 4, need: { wheel: 3, engine: 1, plank: 8 } },
  { id: "v_wc", lv: 4, need: { wheel: 4, engine: 1, stone: 20 } }, { id: "v_swan", lv: 4, need: { plank: 10, cloth: 8, shell: 10 } }, { id: "v_tub", lv: 5, need: { wheel: 4, engine: 1, stone: 16, water: 6 } }, { id: "v_sofa", lv: 5, need: { wheel: 4, engine: 1, cloth: 16, plank: 6 } }, { id: "v_pcx", lv: 5, need: { wheel: 2, engine: 2, scrap: 14, cloth: 6 } }, { id: "v_tuktuk", lv: 5, need: { wheel: 3, engine: 2, bamboo: 14, cloth: 8 } }, { id: "v_jetski", lv: 6, need: { engine: 2, scrap: 16, shell: 16 } }, { id: "v_cross", lv: 6, need: { wheel: 2, engine: 2, gear: 4, bamboo: 8 } }, { id: "v_banana", lv: 6, need: { cloth: 24, slime: 14, rope: 6 } }, { id: "v_golf", lv: 6, need: { wheel: 4, engine: 1, plank: 10, scrap: 10 } }, { id: "v_bigbike", lv: 7, need: { wheel: 2, engine: 2, scrap: 24 } }, { id: "v_quad", lv: 7, need: { wheel: 4, engine: 2, scrap: 16 } }, { id: "v_flam", lv: 7, need: { cloth: 24, slime: 20, engine: 1 } }, { id: "v_cafe", lv: 8, need: { wheel: 2, engine: 2, gear: 5, cloth: 10 } }, { id: "v_buggy", lv: 8, need: { wheel: 4, engine: 2, bamboo: 20, scrap: 16 } }, { id: "v_chop", lv: 9, need: { wheel: 2, engine: 3, scrap: 30 } }, { id: "v_boat", lv: 9, need: { plank: 34, rope: 10, engine: 2 } }, { id: "v_jeep", lv: 9, need: { wheel: 5, engine: 2, scrap: 30 } }, { id: "v_pickup", lv: 10, need: { wheel: 4, engine: 3, scrap: 34, plank: 10 } }, { id: "v_songthaew", lv: 10, need: { wheel: 4, engine: 3, scrap: 30, plank: 20 } }, { id: "v_van", lv: 11, need: { wheel: 4, engine: 3, scrap: 44, cloth: 12 } },
  { id: "v_samurai", lv: 12, need: { wheel: 2, engine: 4, gear: 10, badge: 1 } }, { id: "v_sport", lv: 13, need: { wheel: 4, engine: 5, gear: 12, badge: 1 } }, { id: "v_cyber", lv: 14, need: { wheel: 2, engine: 5, gear: 14, slime: 30, badge: 2 } }, { id: "v_bus", lv: 14, need: { wheel: 6, engine: 5, scrap: 70, cloth: 30 } }, { id: "v_tank", lv: 15, need: { engine: 6, gear: 14, scrap: 80, coconut: 30, badge: 3 } }, { id: "v_plane", lv: 16, need: { engine: 6, plank: 50, cloth: 50, gear: 12, badge: 3 } }, { id: "v_limo", lv: 17, need: { wheel: 6, engine: 6, scrap: 90, cloth: 40, badge: 3 } }, { id: "v_ufo", lv: 20, need: { engine: 10, gear: 30, slime: 90, badge: 8 } },
];
export const SHOP = { water: 5, coconut: 9, mango: 10, egg: 7, fish: 12, meatcan: 18, toastie: 24, icetea: 15, fish2: 26, kebab: 34, padthai: 34, shash: 70, tom: 130, seed: 8, wood: 6, leaf: 4, bamboo: 7, stone: 7, shell: 9, cloth: 10, scrap: 16, slime: 9, plank: 13, rope: 13, gear: 45, wheel: 38, engine: 125, rod: 30, badge: 400,
  chair: 45, table: 45, fence: 24, lamp: 40, pot: 45, hammock: 95, flag: 90, bbq: 140, sofa: 190, net: 170, tree: 260, mafia: 700, dj: 900, pool: 620, cone: 45, trolley: 130, tire: 50, duck: 180, gnome: 200, tv: 220, sign: 260, vinyl: 240, globe: 520, ticket: 560, cardb: 420 };
// что где продают, цена в жемчуге; order — доставка
export const MENU = { seven: { water: 5, icetea: 9, toastie: 15, egg: 6, meatcan: 17, mango: 9 }, ali: { kebab: 26, shash: 62, water: 5, icetea: 9 }, food: { padthai: 32, fish2: 22, egg: 6, water: 5 }, shake: { icetea: 8, coconut: 9, mango: 8 }, order: { water: 8, toastie: 21, mango: 13, padthai: 40, kebab: 34, icetea: 14, tom: 120 } };
export const SELL = { wood: 1, leaf: 1, bamboo: 1, stone: 1, shell: 3, cloth: 2, scrap: 4, slime: 3, coconut: 2, mango: 3, fish: 6, egg: 3, badge: 60 };
// дом растёт на выбранном месте: палатка → особняк
export const HOUSE = [null, { n: "Палатка", cozy: 5, need: { wood: 8, leaf: 6 }, pearl: 0, lv: 1 }, { n: "Шалаш", cozy: 15, need: { wood: 25, leaf: 25, bamboo: 10 }, pearl: 60, lv: 2 }, { n: "Бунгало", cozy: 35, need: { plank: 25, rope: 10, stone: 20 }, pearl: 250, lv: 5 }, { n: "Дом с террасой", cozy: 70, need: { plank: 60, stone: 60, cloth: 25 }, pearl: 900, lv: 9 }, { n: "Вилла", cozy: 140, need: { plank: 120, stone: 150, gear: 12, badge: 3 }, pearl: 2800, lv: 14 }, { n: "Особняк", cozy: 260, need: { plank: 260, stone: 320, gear: 30, badge: 10 }, pearl: 8000, lv: 22 }];
// постройки на участке: [название, зачем, уровень, цена, прочность]
export const BUILD = {
  b_fire: ["Костёр", "Готовит еду, рядом быстрее лечишься", 1, { wood: 5, stone: 4 }, 60], b_fence: ["Забор", "Держит зомби снаружи", 1, { wood: 3 }, 90], b_gate: ["Калитка", "Тебя пускает, зомби нет", 1, { wood: 4, rope: 1 }, 90],
  b_bench: ["Верстак", "Открывает сильное оружие", 2, { wood: 10, stone: 6 }, 80], b_garden0: ["Грядка", "Посади семена и собери урожай", 2, { wood: 6, seed: 1 }, 40], b_lamp: ["Фонарь", "Светит во дворе ночью", 2, { bamboo: 3, slime: 2 }, 40], b_spikes: ["Шипы", "Ранят зомби, которые наступят", 3, { bamboo: 6, rope: 1 }, 70],
  b_well: ["Колодец", "Попьёшь и станешь сытее, без ограничений", 4, { stone: 24, rope: 4 }, 200], b_chest: ["Сундук", "Раз в день в нём припасы и монеты", 4, { plank: 8, scrap: 4 }, 120], b_tower: ["Кокосовая башня", "Сама стреляет по зомби", 6, { plank: 14, rope: 6, coconut: 8, gear: 2 }, 180], b_garage: ["Гараж", "Твой транспорт стоит дома", 7, { plank: 24, stone: 20, gear: 4 }, 260],
};
// транспорт: price — Dacha Coins, top — скорость, off — скорость вне дороги, dmg — удар по зомби
export const VEH = {
  bike: { n: "Велосипед", d: "Подарок тренера, тихий и лёгкий", price: 60, top: 11, acc: 9, turn: 2.9, off: 0.85, rad: 0.7, dmg: 0.5 }, scooter: { n: "Скутер", d: "Главный транспорт острова", price: 200, top: 17, acc: 12, turn: 2.6, off: 0.7, rad: 0.75, dmg: 0.8 },
  tuktuk: { n: "Тук-тук", d: "Неспешный, зато с характером", price: 450, top: 17, acc: 10, turn: 2.1, off: 0.7, rad: 1.35, dmg: 1.3, box: 1 }, buggy: { n: "Багги", d: "Едет по песку и холмам как по шоссе", price: 700, top: 23, acc: 15, turn: 2.2, off: 0.97, rad: 1.4, dmg: 1.6, box: 1 },
  boat: { n: "Длиннохвостая лодка", d: "Ходит по морю вокруг острова", price: 800, top: 21, acc: 8, turn: 1.6, off: 1, rad: 1.6, dmg: 1, sea: 1, box: 1 }, pickup: { n: "Пикап", d: "Сносит зомби толпами", price: 900, top: 22, acc: 11, turn: 1.9, off: 0.88, rad: 1.6, dmg: 2.4, box: 1 }, sport: { n: "Спорткар", d: "Самый быстрый на острове", price: 1800, top: 34, acc: 19, turn: 1.9, off: 0.55, rad: 1.5, dmg: 1.8, box: 1 },
  trol: { n: "Тележка с ракетой", d: "Кнопка удара включает ракету", price: 150, top: 19, acc: 13, turn: 2.6, off: 0.6, rad: 0.95, dmg: 1, box: 1, gun: { k: "boost", cd: 2.2 } }, tub: { n: "Ванна на колёсах", d: "Стреляет надувными фламинго", price: 350, top: 16, acc: 11, turn: 2.4, off: 0.7, rad: 1.2, dmg: 1.1, box: 1, gun: { k: "shell", g: "duck", dmg: 16, cd: 0.42, r: 18, y: 1.5, s: 0.4 } },
  flam: { n: "Огромный фламинго", d: "Скачет по суше и плывёт по морю", price: 600, top: 17, acc: 10, turn: 2.2, off: 0.9, rad: 1.6, dmg: 1.2, box: 1, amph: 1 }, tank: { n: "Кокосовый танк", d: "Стреляет кокосами, его не перевернуть", price: 2500, top: 13, acc: 9, turn: 1.8, off: 0.95, rad: 1.8, dmg: 4, box: 1, gun: { k: "shell", g: "coconut", dmg: 70, boom: 4, cd: 1.3, r: 26, y: 1.75, s: 1 } },
  plane: { n: "Кукурузник", d: "Взлетает с разгона, кнопка удара сбрасывает арбузы", price: 3000, top: 34, acc: 12, turn: 1.5, off: 1, rad: 1.7, dmg: 1.5, box: 1, air: 1, gun: { k: "drop", g: "wmelon", dmg: 60, boom: 4.5, cd: 0.5, s: 1.1 } }, ufo: { n: "Летающая тарелка", d: "Летит над всем, луч бьёт вниз", price: 5000, top: 26, acc: 18, turn: 3, off: 1, rad: 1.8, dmg: 1.4, box: 1, air: 2, gun: { k: "beam", dmg: 34, boom: 3.4, cd: 0.8 } },
  jeep: { n: "Пляжный джип", d: "Без крыши, вся компания на виду", price: 800, top: 22, acc: 13, turn: 2, off: 0.95, rad: 1.6, dmg: 1.8, box: 1 }, van: { n: "Минивэн", d: "Увозит с вечеринки сразу всех", price: 1100, top: 20, acc: 9, turn: 1.7, off: 0.75, rad: 1.7, dmg: 2, box: 1 },
  bus: { n: "Автобус Дачи", d: "Самый большой: открытый верх и гирлянды", price: 2200, top: 17, acc: 6, turn: 1.3, off: 0.7, rad: 2, dmg: 3, box: 1 }, limo: { n: "Лимузин мафии", d: "Длинный, как партия без ведущего", price: 3500, top: 27, acc: 11, turn: 1.4, off: 0.6, rad: 1.7, dmg: 1.6, box: 1 },
  banana: { n: "Надувной банан", d: "Катает компанию по морю", price: 500, top: 18, acc: 9, turn: 1.9, off: 1, rad: 1.4, dmg: 0.8, sea: 1, box: 1 },
  // байки на любой вкус
  monkey: { n: "Обезьянка", d: "Крошечный байк с характером", price: 120, top: 15, acc: 13, turn: 3.1, off: 0.85, rad: 0.7, dmg: 0.6 }, cub: { n: "Дедушкин мопед", d: "Не ломается никогда. Сзади ящик для манго", price: 140, top: 15, acc: 10, turn: 2.7, off: 0.8, rad: 0.75, dmg: 0.7 }, click: { n: "Клик", d: "Юркий городской скутер", price: 220, top: 18.5, acc: 14, turn: 2.8, off: 0.68, rad: 0.75, dmg: 0.8 },
  osa: { n: "Оса", d: "Ретро для фото у моря", price: 280, top: 17.5, acc: 11, turn: 2.6, off: 0.72, rad: 0.75, dmg: 0.8 }, pcx: { n: "ПЦХ", d: "Мягкий макси-скутер, выбор всего Равая", price: 380, top: 22, acc: 13, turn: 2.5, off: 0.72, rad: 0.8, dmg: 1 }, cross: { n: "Кроссовый байк", d: "По песку и холмам как по дороге", price: 480, top: 22, acc: 17, turn: 2.7, off: 1, rad: 0.8, dmg: 1 },
  quad: { n: "Квадроцикл", d: "Четыре колеса и никаких дорог", price: 620, top: 20, acc: 14, turn: 2.3, off: 1, rad: 1.1, dmg: 1.7 }, cafe: { n: "Кафе-рейсер", d: "От кофейни до кофейни", price: 650, top: 27, acc: 16, turn: 2.2, off: 0.6, rad: 0.8, dmg: 1 }, chop: { n: "Чоппер", d: "Высокий руль и никакой спешки", price: 800, top: 25, acc: 12, turn: 1.8, off: 0.65, rad: 0.85, dmg: 1.6 },
  samurai: { n: "Самурай", d: "Спортбайк. Быстрее любой машины", price: 1600, top: 37, acc: 22, turn: 2, off: 0.5, rad: 0.8, dmg: 1.2 }, cyber: { n: "Кибербайк", d: "Электрический, срывается с места первым", price: 2000, top: 33, acc: 28, turn: 2.3, off: 0.7, rad: 0.8, dmg: 1.2 },
  jetski: { n: "Гидроцикл", d: "Режет волну вдоль берега", price: 450, top: 28, acc: 17, turn: 2.5, off: 1, rad: 0.95, dmg: 1.2, sea: 1 }, swan: { n: "Лебедь-катамаран", d: "Катамаран на двоих", price: 300, top: 13, acc: 7, turn: 2, off: 1, rad: 1.35, dmg: 1, sea: 1, box: 1 }, sofa: { n: "Диван на колёсах", d: "Не вставая с дивана", price: 420, top: 18, acc: 11, turn: 2.3, off: 0.75, rad: 1.35, dmg: 1.5, box: 1 }, wc: { n: "Унитаз с мотором", d: "Кнопка удара включает смыв", price: 330, top: 24, acc: 16, turn: 2.6, off: 0.65, rad: 0.95, dmg: 1.1, box: 1, gun: { k: "boost", cd: 2.6 } }, golf: { n: "Гольф-кар", d: "С поля на вечеринку", price: 380, top: 15, acc: 9, turn: 2.3, off: 0.97, rad: 1.35, dmg: 1.3, box: 1 },
  grab: { n: "Мопед курьера", d: "С зелёным коробом", price: 240, top: 17, acc: 12, turn: 2.6, off: 0.7, rad: 0.8, dmg: 0.8 }, bigbike: { n: "Мотоцикл", d: "Классика с бензобаком", price: 560, top: 26, acc: 17, turn: 2.1, off: 0.55, rad: 0.8, dmg: 1 }, saleng: { n: "Мопед с коляской", d: "Возит троих и урожай", price: 320, top: 13, acc: 9, turn: 2, off: 0.7, rad: 1.25, dmg: 1.1, box: 1 }, songthaew: { n: "Сонгтео", d: "Красный автобус на всю компанию", price: 950, top: 18, acc: 8, turn: 1.6, off: 0.75, rad: 1.65, dmg: 2.2, box: 1 },
};
export const PETS = { cat: "Кошка", dog: "Собака" };
export const BEAST = { chicken: "Курица", cat: "Кошка", dog: "Собака", monkey: "Обезьяна", buffalo: "Буйвол", elephant: "Слон", monitor: "Варан", crab: "Краб", seagull: "Чайка", turtle: "Черепаха", butterfly: "Бабочка" };
// задания дня: за каждое — Dacha Coins
export const TASKS = [["kill", null, 25, "Разгони зомби"], ["get", "wood", 40, "Собери дерево"], ["get", "stone", 25, "Собери камень"], ["fish", null, 3, "Поймай рыбу"], ["nest", null, 1, "Разрушь гнездо зомби"], ["wavec", null, 5, "Пройди волны во дворах"], ["night", null, 1, "Переживи ночь"], ["drive", null, 2500, "Проедь на транспорте, метров"], ["dig", null, 4, "Раскопай красные кресты"], ["feed", null, 3, "Покорми животных"], ["cook", null, 3, "Приготовь еду на костре"], ["boss", null, 1, "Победи любого босса"], ["ram", null, 12, "Сбей зомби транспортом"], ["job", null, 2, "Отвези заказы курьером"]];
// зомби: hp, dmg, скорость, жемчуг, вид
export const ZOMB = {
  dacha: { n: "Дачный зомби", hp: 26, dmg: 7, sp: 2.7, pearl: 3, xp: 6 },
  tour: { n: "Зомби-турист", hp: 22, dmg: 6, sp: 3.3, pearl: 4, xp: 6 },
  ring: { n: "Зомби с кругом", hp: 48, dmg: 9, sp: 2.1, pearl: 6, xp: 10 },
  party: { n: "Зомби-тусовщик", hp: 30, dmg: 9, sp: 4.4, pearl: 6, xp: 10 },
  mafia: { n: "Зомби-мафиози", hp: 40, dmg: 11, sp: 3.4, pearl: 7, xp: 12, shot: 1 },
  bike: { n: "Зомби-байкер", hp: 58, dmg: 14, sp: 3.7, pearl: 9, xp: 15, dash: 1 },
};
export const BOSS = {
  crab: { n: "Краб-Риелтор", at: "chalong", lv: 4, hp: 520, dmg: 16, sp: 3, pearl: 70, xp: 120, badge: 1, trophy: "t_crab", say: ["Залог не возвращается!", "Комиссия сто процентов!", "Пирс сдан!"] },
  don: { n: "Дон Гниляк", at: "cafe", lv: 9, hp: 1100, dmg: 22, sp: 2.9, pearl: 140, xp: 260, badge: 1, trophy: "t_don", add: "mafia", say: ["Город засыпает…", "Проверка: красный!", "Ты сегодня мирный?"] },
  dj: { n: "Диджей Тухляк", at: "patong", lv: 13, hp: 1900, dmg: 28, sp: 3.2, pearl: 220, xp: 420, badge: 2, trophy: "t_dj", add: "party", say: ["Руки вверх! Обе!", "Ещё один трек!", "Афтепати навсегда!"] },
  king: { n: "Кокосовый король", at: "jungle", lv: 19, hp: 3400, dmg: 36, sp: 3, pearl: 400, xp: 800, badge: 3, trophy: "t_king", add: "ring", say: ["Кокосы мои!", "Лови!", "Джунгли против тебя!"] },
};
export const NPC = {
  coach: { n: "Тренер Мяч", at: "naiharn", dx: 5, dz: -7, look: { b: 2, f: 0, e: 0, sk: 2, h: 1, hc: 0, be: 3, g: 1, hat: 0, s: 6, sc: 4, p: 6, sh: 0, bag: 2 }, hi: ["Здорово, дачник! Волейбол на закате никто не отменял, даже зомби.", "Не умеешь играть? Ничего страшного, никто не умеет."] },
  cook: { n: "Шеф Мангал", at: "cafe", dx: -8, dz: 6, look: { b: 2, f: 2, e: 0, sk: 2, h: 3, hc: 0, be: 2, g: 0, hat: 6, s: 1, sc: 1, p: 0, sh: 1, bag: 0 }, shop: 1, hi: ["Садись, покормлю. Сбор в 19:30, начало в 20:00, а зомби — без расписания.", "За этим столом половина Дачи уже была мафией."] },
  nok: { n: "Тётушка Нок", at: "old", dx: 6, dz: 6, look: { b: 1, f: 3, e: 0, sk: 2, h: 6, hc: 0, be: 0, g: 2, hat: 3, s: 4, sc: 5, p: 2, sh: 3, bag: 1 }, shop: 1, hi: ["Всё есть! Даже гном есть. Недорого, по-дачному.", "Меняю хлам на жемчуг. Хлам потом сам себя продаст."] },
  cap: { n: "Капитан Сом", at: "chalong", dx: -13, dz: -9, look: { b: 1, f: 0, e: 1, sk: 3, h: 2, hc: 6, be: 3, g: 0, hat: 1, s: 5, sc: 4, p: 1, sh: 2, bag: 0 }, hi: ["Лодка есть, пирса нет: краб его в аренду сдал.", "Море кормит, краб обдирает."] },
  light: { n: "Смотрительница", at: "promthep", dx: 5, dz: 2, look: { b: 0, f: 4, e: 2, sk: 1, h: 5, hc: 5, be: 0, g: 0, hat: 3, s: 7, sc: 10, p: 1, sh: 0, bag: 0 }, hi: ["Отсюда лучший закат на острове. Проверено, каждый вечер.", "Маяк светит всем, кто далеко от дома."] },
  pilot: { n: "Командир борта", at: "airport", dx: 0, dz: -3, look: { b: 1, f: 1, e: 1, sk: 1, h: 2, hc: 3, be: 0, g: 1, hat: 1, s: 1, sc: 1, p: 0, sh: 1, bag: 0 }, shop: 1, hi: ["Добро пожаловать в Дачу. Обратный билет никто не берёт.", "Другие дачи на карте уже видно. Скоро полетим."] },
  sec: { n: "Охранник Кондо", at: "kondo", dx: 6, dz: 6, look: { b: 2, f: 0, e: 0, sk: 2, h: 0, hc: 0, be: 4, g: 1, hat: 1, s: 1, sc: 0, p: 0, sh: 1, bag: 0 }, hi: ["Опять в ворк-зоне в мафию играли. До утра.", "Гости после десяти только с тапками."] },
};
// сюжет: по шагам, чтобы новичок не потерялся
export const STORY = [
  { t: "Поговори с Тренером Мячом", k: "talk", v: "coach", rw: { pearl: 20, water: 2 } },
  { t: "Добудь дерево: бей по пальмам и деревьям", k: "get", v: "wood", n: 8, rw: { leaf: 8, cloth: 4, bamboo: 4 } },
  { t: "Выбери место и поставь палатку: «Магазин», раздел «Дом»", k: "plot", rw: { v_bike: 1, pearl: 30 } },
  { t: "Собери веник: «Магазин», раздел «Оружие»", k: "craft", v: "broom", rw: { pearl: 20 }, give: { leaf: 6, bamboo: 3 } },
  { t: "Разгони зомби вокруг", k: "kill", n: 6, rw: { pearl: 40, fish: 2, stone: 4 } },
  { t: "Поставь у дома костёр", k: "build", v: "b_fire", rw: { mango: 2, pearl: 20 }, give: { wood: 5, stone: 4 } },
  { t: "Пожарь рыбу у костра и поешь", k: "eat", v: "fish2", rw: { wood: 12, pearl: 30 }, give: { fish: 1 } },
  { t: "Огороди дом: поставь 4 секции забора", k: "build", v: "b_fence", n: 4, rw: { rope: 3, pearl: 40 }, give: { wood: 12 } },
  { t: "Проедь на велосипеде 400 метров", k: "drive", n: 400, rw: { pearl: 40, seed: 3 } },
  { t: "Зачисти заражённый двор: продержись 3 волны", k: "wave", n: 3, rw: { pearl: 80, scrap: 6 } },
  { t: "Перестрой палатку в шалаш", k: "house", n: 2, rw: { hammock: 1, pearl: 100 } },
  { t: "Поговори с Капитаном Сомом на пирсе Чалонг", k: "talk", v: "cap", rw: { padthai: 3, rod: 1 } },
  { t: "Победи Краба-Риелтора на пирсе Чалонг", k: "boss", v: "crab", rw: { pearl: 150, badge: 1, gear: 2 } },
  { t: "Найди и разрушь гнездо зомби", k: "nest", rw: { pearl: 120, gear: 2 } },
  { t: "Построй бунгало", k: "house", n: 3, rw: { lamp: 2, pearl: 150 } },
  { t: "Найди Тётушку Нок в Старом городе", k: "talk", v: "nok", rw: { pearl: 100, seed: 5 } },
  { t: "Победи Дона Гниляка у Алишки в Кату", k: "boss", v: "don", rw: { mafia: 1, pearl: 250 } },
  { t: "Победи Диджея Тухляка в Патонге", k: "boss", v: "dj", rw: { pearl: 400, badge: 2 } },
  { t: "Доберись до Аэропорта HKT", k: "visit", v: "airport", rw: { ticket: 1, pearl: 200 } },
  { t: "Победи Кокосового короля в джунглях", k: "boss", v: "king", rw: { globe: 1, pearl: 800 } },
  { t: "Построй особняк", k: "house", n: 6, rw: { pearl: 2000, badge: 5 } },
];
export const nameOf = (k) => k === "pearl" ? "Жемчуг" : k === "coin" ? "Dacha Coins" : k.startsWith("v_") ? VEH[k.slice(2)]?.n || k : (RES[k] || FOOD[k] || DECO[k] || BUILD[k])?.[0] || WEAP[k]?.n || k;
// первая буква строчная, а имена внутри остаются: «автобус Дачи»
export const low1 = (s) => s[0].toLowerCase() + s.slice(1);
export const xpNeed = (l) => Math.round(40 * Math.pow(l, 1.45));
