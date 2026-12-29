import json,io
R=json.load(open("osrm/routes.json"))
T={"sunset":("Закаты юга","От рыбного рынка до трёх пляжей. Лучше выехать за час до заката"),"west":("Западный берег","Все пляжи от Патонга до Бангтао, кофе в конце"),"food":("Большая еда","Шашлык, ночной рынок, старый город и рыба"),"town":("Вечер в Пхукет-тауне","Цветные улицы, вид на город и Чиллва"),"falls":("Вода и храм","Водохранилище, храм и ужин на пирсе"),"north":("До края острова","Тихий север, черепаший пляж и мост Сарасин")}
out=[{"id":k,"title":T[k][0],"sub":T[k][1],"p":R[k]["p"],"km":R[k]["km"],"g":R[k]["g"]} for k in T]
s=io.open("soc2.src.js",encoding="utf-8").read(); assert s.count("/*ROUTES*/[]")==1
io.open("soc2.js","w",encoding="utf-8",newline="\n").write(s.replace("/*ROUTES*/[]",json.dumps(out,ensure_ascii=False,separators=(",",":"))))
