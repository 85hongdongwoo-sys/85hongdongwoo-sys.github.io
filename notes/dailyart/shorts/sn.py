import sys, math
sys.path.insert(0,'/home/claude/sh'); from comp import *
from PIL import Image
a=Clip('in/r_sn_a.webm'); b=Clip('in/r_sn_b.webm')
TOT=16.2
def ezz(x): return 0.5-0.5*math.cos(math.pi*max(0,min(1,x)))
def fa(t,t0,t1,f=0.5): return min(ezz((t-t0)/f), ezz((t1-t)/f))
def base(t):
    u=t
    im=cover(a.at(u) if u<7.9 else a.at(max(0,7.9-(u-7.9))),1.12,0.5,0.45)
    return im
def frame(t):
    img=base(t)
    img=label(img,'The Swirling Sky',540,980,a=fa(t,0.6,4.2),size=84)
    img=label(img,'The Crescent Moon',540,760,a=fa(t,4.6,8.2),size=84)
    img=label(img,'The Sleeping Village',540,1500,a=fa(t,8.6,11.8),size=80)
    if t>12.0:
        al=fa(t,12.1,TOT+1)
        img=label(img,'The Starry Night',540,820,a=al,size=104,color=(255,255,255))
        img=label(img,'Vincent van Gogh · 1889',540,950,a=al,size=60)
    if t<2.8:
        d=ImageDraw.Draw(img); f=font('Inter-Bold.ttf',64)
        shadow_text(d,(540,300),'STARRY NIGHT',f,(255,255,255),sw=7); shadow_text(d,(540,390),'COMES ALIVE',f,(240,196,92),sw=7)
    if t>TOT-0.6: img=Image.blend(img,Image.new('RGB',img.size,(0,0,0)),ezz((t-(TOT-0.6))/0.6))
    return img
write('sn_noaudio.mp4',int(TOT*FPS),frame); print('done')
