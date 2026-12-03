import sys, onnx, onnxruntime as ort, numpy as np, cv2, json, random, time, os
from onnx.utils import Extractor
from gen import *
m=onnx.load("mobilenetv2-12-int8.onnx"); m.graph.value_info.append(onnx.helper.make_tensor_value_info("627",1,[None,1280,7,7])); e=Extractor(m).extract_model(["input"],["627"]); (os.path.exists("net.onnx") or onnx.save(e,"net.onnx")); print("net",os.path.getsize("net.onnx")//1024,"KB")
so=ort.SessionOptions(); so.intra_op_num_threads=1; so.enable_cpu_mem_arena=False
S=ort.InferenceSession("net.onnx",so); MU=np.float32([.485,.456,.406]);SD=np.float32([.229,.224,.225])
def pre(im): x=cv2.resize(im,(224,224),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; return ((x-MU)/SD).transpose(2,0,1)
def feats(ims):
    F=S.run(None,{"input":np.stack([pre(i) for i in ims])})[0]; return np.concatenate([F[:,:,0:3].mean((2,3)),F[:,:,2:5].mean((2,3)),F[:,:,4:7].mean((2,3))],1).astype(np.float16)
V2={"doc":"p01-doc","don":"p02-don","kom":"p03-kom","kom-3":"p04-kom","kur-2":"p05-kur","maf-2":"p06-maf","maf-4":"p08-maf","maf":"p09-maf","man":"p10-man","man-2":"p11-man","mir-1":"p12-mir","mir-2":"p13-mir","mir-3":"p14-mir","mir-4":"p15-mir","pat":"p16-pat","pri":"p17-pri"}
if __name__=="__main__":
    src=json.load(open(DECK+r"\колода.json",encoding="utf8")); D=deck()
    used={os.path.basename(c["src"])[:-4] for c in src}; used={V2.get(u,u) for u in used}
    O=[(os.path.basename(p)[:-5],rounded(cv2.resize(rd(p),(CW,CH),interpolation=cv2.INTER_AREA))) for p in sorted(glob.glob(APP+r"\cards\v3\*.webp"))]; O=[x for x in O if x[0] not in used]; print("чужих карт",len(O))
    def make(seed,nc,no,nn,hard=1.0):
        R=random.Random(seed); np.random.seed(seed); J=[(int(k),c) for k,c in D for _ in range(nc)]+[(31,c) for _,c in O for _ in range(no)]+[(31,None)]*nn; R.shuffle(J); X=[];Y=[];B=[]
        for y,c in J:
            B.append(shot(c,R,hard) if c is not None else neg(R)); Y.append(y)
            if len(B)==16: X.append(feats(B)); B=[]
        if B: X.append(feats(B))
        return np.concatenate(X),np.array(Y)
    k=int(sys.argv[1]); X,Y=make(*( (99,30,3,300) if k<0 else (100+k,40,4,330))); np.savez(f"f{k}.npz",X=X,Y=Y); print(k,X.shape)
