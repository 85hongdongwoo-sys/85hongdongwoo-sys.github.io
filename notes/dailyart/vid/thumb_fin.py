import sys
from PIL import Image, ImageDraw, ImageFont
from common import BOLD, fit_text
TW,TH=1280,720
src,box,name,kr,out=sys.argv[1],tuple(map(int,sys.argv[2].split(','))),sys.argv[3],sys.argv[4],sys.argv[5]
KR=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', s, index=1)
f=Image.open(src).convert('RGB').crop(box)
s=max(TW/f.width,TH/f.height); f=f.resize((round(f.width*s),round(f.height*s)),Image.LANCZOS)
x0=(f.width-TW)//2; y0=(f.height-TH)//2; im=f.crop((x0,y0,x0+TW,y0+TH))
# dark band at bottom-left for text
g=Image.new('L',(TW,TH),0); gd=ImageDraw.Draw(g)
for y in range(TH):
    a=max(0,min(1,(y-330)/260)); gd.line([(0,y),(TW,y)],fill=int(215*a))
im.paste(Image.new('RGB',(TW,TH),(14,14,16)),(0,0),g)
d=ImageDraw.Draw(im)
d.text((52,470),'ACRYLIC PAINTING',font=BOLD(40),fill=(240,196,92))
fz=fit_text(d,name,BOLD,108,TW-260,56); d.text((48,515),name,font=fz,fill=(255,255,255))
d.text((52,640),kr,font=KR(38),fill=(235,235,235))
av=Image.open('avatar.jpg').convert('RGB').resize((96,96)); m=Image.new('L',(96,96),0); ImageDraw.Draw(m).ellipse((0,0,95,95),fill=255)
d.ellipse((TW-136,TH-136,TW-28,TH-28),fill=(255,255,255)); im.paste(av,(TW-130,TH-130),m)
im.save(out,quality=92)
