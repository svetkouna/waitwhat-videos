import sys
from PIL import Image, ImageDraw
out=sys.argv[1]; ims=[]
for f in sys.argv[2:]:
    im=Image.open(f).convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for r in [(0,0,1080,250),(0,1480,1080,1920),(890,1060,1080,1920),(0,0,60,1920),(1020,0,1080,1920)]: d.rectangle(r,fill=(255,0,0,90))
    ims.append(Image.alpha_composite(im,ov).convert('RGB').resize((270,480)))
W=Image.new('RGB',(270*len(ims),480))
for i,im in enumerate(ims): W.paste(im,(270*i,0))
W.save(out)
