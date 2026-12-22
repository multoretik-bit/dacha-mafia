// Вещи, рецепты, зомби, задания. Валюта игры — жемчуг (Пхукет — жемчужина Андаманского моря), с Dacha Coins не связана
export const RES = {
  wood: ["Дерево", "Падает с деревьев и пальм"], leaf: ["Пальмовый лист", "Падает с пальм"], bamboo: ["Бамбук", "Растёт рощами у дорог"], stone: ["Камень", "Бей по валунам"], shell: ["Ракушка", "Лежат на пляжах"],
  cloth: ["Тряпка", "Падает с зомби"], scrap: ["Железка", "Кучи хлама и зомби в городах"], slime: ["Зелёнка", "Капает с зомби"], badge: ["Значок босса", "Только с боссов"],
};
export const FOOD = { coconut: ["Кокос", "+25 здоровья", 25], mango: ["Манго", "+35 здоровья", 35], padthai: ["Пад тай", "+90 здоровья", 90], shash: ["Шашлык", "+160 здоровья", 160], tom: ["Том ям", "Полное здоровье", 9999] };
// dmg урон, cd пауза между ударами, r дальность; shot — кидает
export const WEAP = {
  fist: { n: "Кулаки", d: "Всегда с собой", dmg: 6, cd: 0.42, r: 2.1 },
  slap: { n: "Сланец", d: "Быстрый и обидный", dmg: 9, cd: 0.34, r: 2.3 },
  broom: { n: "Веник", d: "Бьёт широко, задевает толпу", dmg: 11, cd: 0.5, r: 2.8, wide: 1 },
  shovel: { n: "Дачная лопата", d: "Классика любой дачи", dmg: 17, cd: 0.56, r: 2.7 },
  volley: { n: "Волейбольный мяч", d: "Подача издалека", dmg: 14, cd: 0.62, shot: 15 },
  axe: { n: "Топор", d: "Дерево добывает втрое быстрее", dmg: 21, cd: 0.6, r: 2.5, tree: 3 },
  pick: { n: "Кирка", d: "Камень и хлам втрое быстрее", dmg: 21, cd: 0.62, r: 2.5, rock: 3 },
  oar: { n: "Весло", d: "Далеко достаёт", dmg: 28, cd: 0.6, r: 3.4, wide: 1 },
  spear: { n: "Бамбуковое копьё", d: "Самый длинный удар", dmg: 34, cd: 0.52, r: 3.9 },
  coco: { n: "Кокосомёт", d: "Кидает кокосы, попадает по площади", dmg: 38, cd: 0.7, shot: 17, boom: 2.6 },
  board: { n: "Доска для сёрфа", d: "Тяжёлая, отбрасывает далеко", dmg: 62, cd: 0.85, r: 3.3, wide: 1, push: 2 },
  gold: { n: "Золотой сланец", d: "Легенда Пхукета", dmg: 78, cd: 0.32, r: 2.7 },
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
  { id: "slap", lv: 1, need: { cloth: 2, leaf: 2 } }, { id: "broom", lv: 1, need: { bamboo: 3, leaf: 4 } }, { id: "shovel", lv: 2, need: { wood: 6, stone: 4 } }, { id: "axe", lv: 3, need: { wood: 6, stone: 6, cloth: 2 } }, { id: "pick", lv: 3, need: { bamboo: 4, stone: 8, scrap: 2 } }, { id: "volley", lv: 4, need: { cloth: 8, slime: 4 } },
  { id: "oar", lv: 5, need: { wood: 14, shell: 6 } }, { id: "spear", lv: 7, need: { bamboo: 14, scrap: 6, cloth: 4 } }, { id: "coco", lv: 9, need: { scrap: 16, coconut: 8, badge: 1 } }, { id: "board", lv: 12, need: { wood: 30, cloth: 12, slime: 12, badge: 2 } }, { id: "gold", lv: 16, need: { scrap: 40, shell: 30, badge: 6 } },
  { id: "padthai", lv: 1, need: { coconut: 1, mango: 1, leaf: 1 } }, { id: "shash", lv: 5, need: { wood: 3, bamboo: 2, mango: 2 } }, { id: "tom", lv: 9, need: { coconut: 3, mango: 2, shell: 3 } },
  { id: "chair", lv: 1, need: { wood: 4, cloth: 2 } }, { id: "table", lv: 1, need: { wood: 6 } }, { id: "fence", lv: 1, need: { bamboo: 3 } }, { id: "lamp", lv: 2, need: { bamboo: 2, slime: 2 } }, { id: "pot", lv: 2, need: { leaf: 4, stone: 3 } }, { id: "hammock", lv: 3, need: { cloth: 6, bamboo: 4 } }, { id: "flag", lv: 3, need: { cloth: 6, wood: 3 } }, { id: "bbq", lv: 4, need: { stone: 10, scrap: 4 } }, { id: "tree", lv: 4, need: { leaf: 20, shell: 8, slime: 4 } }, { id: "sofa", lv: 6, need: { wood: 10, cloth: 12 } }, { id: "net", lv: 6, need: { bamboo: 8, cloth: 10 } }, { id: "mafia", lv: 9, need: { wood: 24, cloth: 10, badge: 1 } }, { id: "dj", lv: 12, need: { scrap: 24, slime: 14, badge: 1 } }, { id: "pool", lv: 10, need: { stone: 40, scrap: 10, shell: 12 } },
];
export const SHOP = { mango: 12, padthai: 30, wood: 6, bamboo: 7, stone: 7, cloth: 10, scrap: 16, broom: 90, volley: 240, duck: 180, gnome: 200, sign: 260, scooter: 600 };
export const SELL = { wood: 1, leaf: 1, bamboo: 1, stone: 1, shell: 3, cloth: 2, scrap: 4, slime: 3, coconut: 2, mango: 3, badge: 60 };
export const HOUSE = [null, { n: "Шалаш", cozy: 5 }, { n: "Бунгало", cozy: 25, need: { wood: 30, leaf: 30, bamboo: 15 }, pearl: 150, lv: 3 }, { n: "Дом с террасой", cozy: 60, need: { wood: 80, stone: 60, cloth: 25 }, pearl: 700, lv: 7 }, { n: "Вилла", cozy: 140, need: { wood: 180, stone: 180, scrap: 60, badge: 4 }, pearl: 2500, lv: 13 }];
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
  { t: "Поговори с Тренером Мячом на пляже Найхарн", k: "talk", v: "coach", rw: { pearl: 15 } },
  { t: "Добудь дерево: бей по пальмам и деревьям", k: "get", v: "wood", n: 6, rw: { cloth: 4, bamboo: 4 } },
  { t: "Собери веник в мастерской", k: "craft", v: "broom", rw: { pearl: 20 }, give: { leaf: 4 } },
  { t: "Разгони зомби на пляже", k: "kill", n: 6, rw: { pearl: 40, wood: 6 } },
  { t: "Собери шезлонг в мастерской", k: "craft", v: "chair", rw: { pearl: 20 } },
  { t: "Поставь шезлонг у себя на участке", k: "place", rw: { gnome: 1, pearl: 30 } },
  { t: "Зачисти двор: продержись 3 волны", k: "wave", n: 3, rw: { pearl: 80, scrap: 4 } },
  { t: "Поговори с Капитаном Сомом на пирсе Чалонг", k: "talk", v: "cap", rw: { padthai: 3 } },
  { t: "Победи Краба-Риелтора на пирсе Чалонг", k: "boss", v: "crab", rw: { pearl: 150, badge: 1 } },
  { t: "Построй бунгало вместо шалаша", k: "house", n: 2, rw: { hammock: 1, pearl: 100 } },
  { t: "Найди Тётушку Нок в Старом городе", k: "talk", v: "nok", rw: { pearl: 100 } },
  { t: "Победи Дона Гниляка у кафе в Кату", k: "boss", v: "don", rw: { mafia: 1, pearl: 250 } },
  { t: "Победи Диджея Тухляка в Патонге", k: "boss", v: "dj", rw: { pearl: 400, badge: 2 } },
  { t: "Доберись до Аэропорта HKT", k: "visit", v: "airport", rw: { ticket: 1, pearl: 200 } },
  { t: "Победи Кокосового короля в джунглях", k: "boss", v: "king", rw: { globe: 1, pearl: 800 } },
];
export const nameOf = (k) => k === "pearl" ? "Жемчуг" : k === "scooter" ? "Скутер" : (RES[k] || FOOD[k] || DECO[k])?.[0] || WEAP[k]?.n || k;
export const xpNeed = (l) => Math.round(40 * Math.pow(l, 1.45));
