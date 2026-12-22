import sys
from PIL import Image
W=int(sys.argv[1]); I=[Image.open(f).convert('RGB') for f in sys.argv[2:]]; I=[i.resize((W,int(i.height*W/i.width))) for i in I]
o=Image.new('RGB',(W,sum(i.height for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height
o.save('c.png'); print(o.size)
