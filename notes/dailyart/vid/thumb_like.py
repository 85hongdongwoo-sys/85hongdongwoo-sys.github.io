import sys
from PIL import Image, ImageDraw
from common import BOLD, fit_text
TW,TH=1280,720
src,box,name,sub,out=sys.argv[1],tuple(map(int,sys.argv[2].split(','))),sys.argv[3],sys.argv[4],sys.argv[5]
f=Image.open(src).convert('RGB').crop(box)
s=TH/f.height; f=f.resize((int(f.width*s),TH),Image.LANCZOS)
if f.width>820: f=f.crop((f.width-820,0,f.width,TH))
im=Image.new('RGB',(TW,TH),(22,22,24)); im.paste(f,(TW-f.width,0))
g=Image.new('L',(TW,TH),0); gd=ImageDraw.Draw(g); x0=TW-f.width
for x in range(0,160): gd.line([(x0+x,0),(x0+x,TH)],fill=int(255*(1-x/160)))
im.paste(Image.new('RGB',(TW,TH),(22,22,24)),(0,0),g)
d=ImageDraw.Draw(im)
d.text((56,170),'Paint by numbers',font=BOLD(58),fill=(255,255,255))
fz=fit_text(d,name,BOLD,130,x0+60,60); d.text((52,245),name,font=fz,fill=(255,255,255))
d.text((58,420),sub,font=fit_text(d,sub,BOLD,44,x0+40,28),fill=(240,196,92))
av=Image.open('avatar.jpg').convert('RGB').resize((96,96)); m=Image.new('L',(96,96),0); ImageDraw.Draw(m).ellipse((0,0,95,95),fill=255)
d.ellipse((TW-136,TH-136,TW-28,TH-28),fill=(255,255,255)); im.paste(av,(TW-130,TH-130),m)
im.save(out,quality=92)
