# маршруты по дорогам один раз, хранятся в приложении; наружу уходят только координаты известных мест
import json,urllib.request,time,math
P={"naiharn":(7.7770,98.3050),"promthep":(7.7630,98.3054),"yanui":(7.7676,98.3062),"rawai":(7.7745,98.3282),"kview":(7.7973,98.3022),"chalong":(7.8215,98.3440),"bigb":(7.8277,98.3128),"wat":(7.8463,98.3371),"kata":(7.8194,98.2985),"karon":(7.8440,98.2945),"old":(7.8848,98.3885),"rang":(7.8926,98.3800),"chillva":(7.9073,98.3734),"cafe":(7.9110,98.3335),"kfall":(7.9344,98.3235),"dam":(7.8850,98.3380),"patong":(7.8940,98.2975),"kamala":(7.9520,98.2820),"surin":(7.9765,98.2795),"bangtao":(7.9990,98.2935),"porto":(7.9916,98.3058),"naithon":(8.0580,98.2785),"naiyang":(8.0902,98.2985),"maikhao":(8.1459,98.2975),"bridge":(8.1960,98.2985),"panwa":(7.8045,98.4070),"stadium":(7.8195,98.3309),"jungle":(8.0382,98.3904),"heroines":(7.9809,98.3637)}
R={"sunset":["rawai","promthep","yanui","naiharn","kview","kata"],"west":["patong","kamala","surin","bangtao","porto"],"town":["old","rang","chillva"],"falls":["cafe","dam","wat","chalong"],"north":["bangtao","naithon","naiyang","maikhao","bridge"],"food":["cafe","chillva","old","rawai"]}
def enc(pts):
    o="";a=b=0
    for y,x in pts:
        for v,p in ((round(y*1e5),a),(round(x*1e5),b)):
            d=v-p; d=~(d<<1) if d<0 else d<<1
            while d>=32: o+=chr((32|(d&31))+63); d>>=5
            o+=chr(d+63)
        a,b=round(y*1e5),round(x*1e5)
    return o
def rdp(p,e):
    if len(p)<3: return p
    (y1,x1),(y2,x2)=p[0],p[-1]; L=math.hypot(y2-y1,x2-x1) or 1e-9; m=0;k=0
    for i in range(1,len(p)-1):
        d=abs((x2-x1)*(y1-p[i][0])-(x1-p[i][1])*(y2-y1))/L
        if d>m: m,k=d,i
    return [p[0],p[-1]] if m<e else rdp(p[:k+1],e)[:-1]+rdp(p[k:],e)
out={}
for k,l in R.items():
    u="https://router.project-osrm.org/route/v1/driving/"+";".join(f"{P[i][1]},{P[i][0]}" for i in l)+"?overview=full&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=40))["routes"][0]
    g=rdp([(c[1],c[0]) for c in d["geometry"]["coordinates"]],0.00008)
    out[k]={"p":l,"km":round(d["distance"]/1000,1),"min":round(d["duration"]/60),"g":enc(g)}; print(k,out[k]["km"],out[k]["min"],len(g),len(out[k]["g"])); time.sleep(1.2)
json.dump(out,open("osrm/routes.json","w"))
