import sys
from PIL import Image, ImageDraw, ImageFont
from common import BOLD, fit_text
TW,TH=1280,720
src,box,name,kr,out=sys.argv[1],tuple(map(int,sys.argv[2].split(','))),sys.argv[3],sys.argv[4],sys.argv[5]
KR=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', s, index=1)
from PIL import ImageFilter
PAINT=None
f=Image.open(src).convert('RGB').crop(box)
if f.width/f.height>=1.25:
    s=max(TW/f.width,TH/f.height); f=f.resize((round(f.width*s),round(f.height*s)),Image.LANCZOS)
    x0=(f.width-TW)//2; y0=(f.height-TH)//2; im=f.crop((x0,y0,x0+TW,y0+TH))
else:
    # whole finished painting on the right, blurred copy behind
    s=max(TW/f.width,TH/f.height); bg=f.resize((round(f.width*s),round(f.height*s))); bx=(bg.width-TW)//2; by=(bg.height-TH)//2
    im=bg.crop((bx,by,bx+TW,by+TH)).filter(ImageFilter.GaussianBlur(28)); im=Image.blend(im,Image.new('RGB',(TW,TH),(14,14,16)),0.45)
    s=TH/f.height; p=f.resize((round(f.width*s),TH),Image.LANCZOS); PX=TW-p.width-20 if p.width<TW-420 else TW-p.width; im.paste(p,(PX,0)); PAINT=(p,PX)
# dark band at bottom-left for text
g=Image.new('L',(TW,TH),0); gd=ImageDraw.Draw(g)
for y in range(TH):
    a=max(0,min(1,(y-330)/260)); gd.line([(0,y),(TW,y)],fill=int(215*a))
im.paste(Image.new('RGB',(TW,TH),(14,14,16)),(0,0),g)
if PAINT: im.paste(PAINT[0],(PAINT[1],0)); g2=Image.new('L',(TW,TH),0); gd2=ImageDraw.Draw(g2); [gd2.line([(x,0),(x,TH)],fill=int(255*max(0,1-(x-PAINT[1]+40)/120))) for x in range(PAINT[1]-40,PAINT[1]+80)]
d=ImageDraw.Draw(im)
LW=(PAINT[1]-60) if PAINT else TW-260
d.text((52,470),'ACRYLIC PAINTING',font=BOLD(40),fill=(240,196,92))
fz=fit_text(d,name,BOLD,108,LW,48); d.text((48,515),name,font=fz,fill=(255,255,255))
ks=38
while ks>24 and d.textlength(kr,font=KR(ks))>LW: ks-=2
d.text((52,640),kr,font=KR(ks),fill=(235,235,235))
av=Image.open('avatar.jpg').convert('RGB').resize((96,96)); m=Image.new('L',(96,96),0); ImageDraw.Draw(m).ellipse((0,0,95,95),fill=255)
d.ellipse((TW-136,TH-136,TW-28,TH-28),fill=(255,255,255)); im.paste(av,(TW-130,TH-130),m)
im.save(out,quality=92)
