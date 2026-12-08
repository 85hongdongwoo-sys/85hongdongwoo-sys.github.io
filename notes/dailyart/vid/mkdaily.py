import sys,json,numpy as np
sys.path.insert(0,'/home/claude/pbnm2'); import gen
def names(paints): return [[k[3],k[4],k[0],k[1]] for k in gen.key(paints)]
src,ncol,pv,title=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
im,lbl,paints=gen.process(src,ncol=ncol,long=1500); d=gen.pack(lbl,paints)
out={'w':d['w'],'h':d['h'],'paints':d['paints'],'marks':d['marks'],'names':names(d['paints']),'title':title,'desc':''}
json.dump(out,open(pv+'.json','w')); np.save(pv+'_lbl.npy',lbl); print(d['w'],d['h'],len(d['paints']),len(d['marks']))
