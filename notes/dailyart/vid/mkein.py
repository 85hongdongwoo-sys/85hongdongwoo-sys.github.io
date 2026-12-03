import sys,json,numpy as np
import os
SRC=os.environ['SRC']; PV=os.environ['PV']; TT=os.environ['TT']
sys.path.insert(0,'/home/claude/pbnm2'); sys.path.insert(0,'/home/claude/pbn'); import gen, pbn
def greys():
    c=[{'parts':[(22,1),(0,w)]} for w in (16,8,6,4,3,2)]+[{'parts':[(22,2),(0,3)]},{'parts':[(22,1),(0,1)]},{'parts':[(22,2),(0,1)]},{'parts':[(22,3),(0,1)]},{'parts':[(22,1)]}]
    for x in c: x['rgb']=pbn.mix(x['parts'])
    return c
gen.candidates=greys
def nm(p):
    pp=dict((a,b) for a,b in p['parts'])
    if 0 not in pp: return 'Mars Black'
    return f'White {pp[0]} : Black {pp[22]}'
def names(paints): return [[nm(p)]*4 for p in paints]
im,lbl,paints=gen.process(SRC,ncol=18, min_frac=0.00012); d=gen.pack(lbl,paints)
out={'w':d['w'],'h':d['h'],'paints':d['paints'],'marks':d['marks'],'names':names(d['paints']),'title':TT,'desc':''}
json.dump(out,open(PV+'.json','w')); np.save(PV+'_lbl.npy',lbl); print(d['w'],d['h'],len(d['paints']),len(d['marks'])); print(out['names'])
