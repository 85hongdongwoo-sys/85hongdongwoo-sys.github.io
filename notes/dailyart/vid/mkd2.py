import sys,json,numpy as np
sys.path.insert(0,'/home/claude/pbnm2'); import gen
def names(paints): return [[k[3],k[4],k[0],k[1]] for k in gen.key(paints)]
im,lbl,paints=gen.process('src3/dollar2.jpg',ncol=16,min_frac=0.00012); d=gen.pack(lbl,paints)
out={'w':d['w'],'h':d['h'],'paints':d['paints'],'marks':d['marks'],'names':names(d['paints']),'title':'The Lucky Two-Dollar Bill','desc':''}
json.dump(out,open('pvd.json','w')); np.save('pvd_lbl.npy',lbl); print(d['w'],d['h'],len(d['paints']),len(d['marks']))
