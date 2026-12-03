import sys,json,numpy as np
sys.path.insert(0,'/home/claude/pbnm2'); import gen
from PIL import Image
def names(paints): return [[k[3],k[4],k[0],k[1]] for k in gen.key(paints)]
im,lbl,paints=gen.process('src3/vangogh_face.jpg',ncol=22); d=gen.pack(lbl,paints)
out={'w':d['w'],'h':d['h'],'paints':d['paints'],'marks':d['marks'],'names':names(d['paints']),'title':'Self-Portrait, 1887 (detail)','desc':''}
json.dump(out,open('pvv.json','w')); np.save('pvv_lbl.npy',lbl); print(d['w'],d['h'],len(d['paints']),len(d['marks']))
