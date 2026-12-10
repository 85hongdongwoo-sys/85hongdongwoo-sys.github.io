import sys, json, math, numpy as np
sys.path.insert(0,'/home/claude/sh'); from comp import *
from PIL import Image
segs=json.load(open('narr_ef.json')); durs=json.load(open('ef_durs.json'))
G=0.35; starts=[]; t=0.3
for k,_ in segs: starts.append(t); t+=durs[k]+G
TOT=t+0.8; print('total',TOT)
json.dump({'starts':starts,'total':TOT},open('ef_tl.json','w'))
words=word_times(segs,durs,starts)
tilt=Clip('in/r_ef_tilt.webm'); build=Clip('in/r_ef_build.webm'); paint=Clip('in/r_ef_paint.webm')
diag=Image.open('in/ef_diag.jpg').convert('RGB')
S=dict(zip([k for k,_ in segs],starts)); E={k:S[k]+durs[k]+G for k in S}
def seg(t):
    for k in reversed(list(S)):
        if t>=S[k]-0.15: return k
    return 's1'
def ezz(x): return 0.5-0.5*math.cos(math.pi*max(0,min(1,x)))
def diag_frame(t, scale=1.0, rot=0.0, zoom=1.0):
    im=diag
    if scale!=1.0 or rot!=0.0:
        w,h=im.size; bg=Image.new('RGB',(w,h),im.getpixel((5,5)))
        s=im.resize((w,int(h*scale)),Image.LANCZOS); s=s.crop((0,int(h*scale)-h,w,int(h*scale))) if scale>1 else s
        bg.paste(s,(0,h-s.height)); im=bg.rotate(rot,resample=Image.BICUBIC,center=(w*0.62,h*0.95),fillcolor=im.getpixel((5,5)))
    return cover(im, zoom*1.04, 0.5, 0.4)
def frame(t):
    k=seg(t); lt=t-S[k]
    if k=='s1': img=cover(tilt.at(4.0+lt*0.95),1.06,0.5,0.3)
    elif k=='s2':
        g=ezz((lt-0.8)/2.5); img=diag_frame(t,scale=1+0.035*g,zoom=1.0+0.01*lt)
        img=label(img,'+15 cm',760,330,a=ezz(lt-0.6),size=96,arrow=(600,250-60*g))
        img=label(img,'HOT SUMMER DAY',540,1250,a=ezz(lt-1.5),size=60,color=(255,140,60))
    elif k=='s3': img=cover(paint.at(0.3+lt),1.07,0.5,0.4); img=label(img,'7,300 TONNES OF IRON',540,260,a=ezz((lt-0.5)*2),size=72)
    elif k=='s4':
        ph=lt/durs['s4']; hot=ph<0.5; p=math.sin(min(1,ph*2 if hot else (ph-0.5)*2)*math.pi)
        img=diag_frame(t,scale=1+(0.03 if hot else -0.02)*p,zoom=1.02)
        img=label(img,'HOT: IT EXPANDS' if hot else 'COLD: IT SHRINKS',540,250,a=1,size=78,color=(255,140,60) if hot else (120,190,255))
    elif k=='s5':
        ph=lt/durs['s5']; r=-1.6*math.sin(min(1,ph)*math.pi)
        img=diag_frame(t,rot=r,zoom=1.03)
        img=label(img,'SUN-WARMED SIDE',330,560,a=ezz(lt-0.4),size=60,color=(255,150,60),arrow=(470,820))
        img=label(img,'TOP LEANS AWAY',800,300,a=ezz(lt-2.5),size=60,arrow=(640,380))
    elif k=='s6': img=cover(build.at(min(lt*1.05,8.2)),1.06,0.5,0.4); img=label(img,'1889',540,240,a=ezz(lt*2),size=120); img=label(img,'MEANT TO LAST 20 YEARS',540,380,a=ezz(lt-2.5),size=62)
    elif k=='s7': img=cover(paint.at(max(0.1,7.9-lt*0.95)),1.12,0.45,0.35); img=label(img,'~60 TONNES OF PAINT',540,250,a=ezz(lt-0.8),size=72); img=label(img,'EVERY ~7 YEARS',540,370,a=ezz(lt-3.2),size=62)
    else: img=cover(tilt.at(max(4.0,7.9-lt*0.7)),1.06,0.5,0.3); img=label(img,'TALLER IN SUMMER',540,260,a=ezz(lt-0.5),size=80)
    # crossfade between segments
    if t<2.8:
        d=ImageDraw.Draw(img); f=font('Inter-Bold.ttf',70)
        for i,l in enumerate(['WHY IS THE EIFFEL','TOWER TALLER','IN SUMMER?']): shadow_text(d,(540,520+i*92),l,f,(255,255,255),sw=7)
    img=captions(img,words,t)
    return img
write('ef_noaudio.mp4',int(TOT*FPS),frame)
print('done')
